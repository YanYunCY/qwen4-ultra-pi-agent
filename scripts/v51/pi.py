"""Pi-Agent v5.1 Windows CUDA launcher. Requires Python 3.11+."""
import argparse
from contextlib import contextmanager
import ctypes
import json
import mmap
import os
from pathlib import Path
import shutil
import socket
import struct
import subprocess as sp
import sys
import tempfile
import threading
import time

import weights
from weights import require, stamp


def arguments():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("doctor", "prepare", "test", "serve"))
    p.add_argument("--root", required=True, type=Path, help="Trusted local kit directory")
    for key in ("control", "engine", "vision", "gguf", "ple", "mmproj", "runtime", "mtp", "dflash"):
        p.add_argument("--" + key, type=Path, help=f"Override {key} path")
    p.add_argument("--draft", choices=("auto", "dflash2", "mtp", "none"), default="auto")
    p.add_argument("--port", type=int, default=11459)
    p.add_argument("--context", type=int, default=98304)
    p.add_argument("--kv-resident", type=int, help="On-GPU KV window in tokens (0=all on GPU; default 24576 on <=12 GiB GPUs, else 0)")
    p.add_argument("--affinity", choices=("p-cores", "all", "measure"), default="p-cores")
    p.add_argument("--host-core", choices=("sibling", "first", "last"), default="sibling",
                   help="Pin host thread (default: sibling to avoid GPU interrupts on CPU 0)")
    p.add_argument("--aux-cpus", default="auto",
                   help="Pin background/CUDA helper threads (default: auto; 'off' disables)")
    p.add_argument("--ram-target", type=float, help="Override automatic 4-7 GiB available RAM goal")
    p.add_argument("--vram-reserve", type=int, help="Override automatic VRAM reserve in MiB")
    p.add_argument("--idle", type=int, default=300, help="Idle unload in seconds, 0 disables it")
    p.add_argument("--cleanup", type=Path, help="Trusted local PowerShell script supporting -BoostOnce")
    p.add_argument("--deep", action="store_true", help="Rehash inputs and all generated files")
    p.add_argument("--long", action="store_true", help="Also run the 92k synthetic retrieval test")
    p.add_argument("--reload", action="store_true", help="Test idle unload and subsequent generation")
    p.add_argument("--report", type=Path, help="Write a new local JSON test report")
    a = p.parse_args()
    require(os.name == "nt" and sys.version_info >= (3, 11), "Use Windows and Python 3.11+")
    require(1024 <= a.port <= 65535 and 4096 <= a.context <= 98304, "Invalid port or context")
    require(a.idle == 0 or a.idle >= 5, "Set idle to 0 or at least 5 seconds")
    require(a.ram_target is None or 4 <= a.ram_target <= 64, "RAM target must be 4-64 GiB")
    require(a.vram_reserve is None or a.vram_reserve >= 512, "Reserve at least 512 MiB")
    require(a.kv_resident is None or 0 <= a.kv_resident <= a.context, "kv-resident must be 0..context")
    require(not a.long or a.context >= 94000, "Long test needs at least 94000 tokens")
    require(a.action == "test" or not (a.reload or a.long or a.report), "Use test for test options")
    require(not a.report or not a.report.exists(), "Choose a new report filename")
    require(not a.reload or 5 <= a.idle <= 60, "Use --idle 5 to 60 for --reload")
    a.root = a.root.resolve(strict=True)
    for key, default in dict(control="control", engine="pi-f16/strata.exe",
                             vision="engine/strata-vision.exe", runtime="pi-v51-native",
                             mtp="mtp-rt-iq4nl", dflash="qwen4-35b-a3b-dflash2.q4_0-selq4.pack",
                             mmproj="mmproj-Qwen4-35B-A3B-v5-BF16.gguf").items():
        setattr(a, key, (getattr(a, key) or a.root / default).resolve())
    for key, pattern in (("gguf", "Qwen4-35B-A3B-v5.1-*-Mixed-*.gguf"),
                         ("ple", "Qwen4-35B-A3B-PLE-*.gguf")):
        if getattr(a, key) is None:
            found = list(a.root.glob(pattern))
            require(len(found) == 1, f"Found {len(found)} matches. Specify --{key}.")
            setattr(a, key, found[0])
        setattr(a, key, getattr(a, key).resolve())
    # Do not inherit stale engine tuning, routing or Python path overrides.
    a.env = {k: v for k, v in os.environ.items() if not k.upper().startswith("STRATA_")
             and k.upper() not in ("PYTHONHOME", "PYTHONPATH")}
    a.env.update(PYTHONUTF8="1", PYTHONNOUSERSITE="1")
    return a


def memory():
    data = ctypes.create_string_buffer(64)
    struct.pack_into("<I", data, 0, 64)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(data):
        raise ctypes.WinError()
    return tuple(round(v / 2**30, 2) for v in struct.unpack_from("<QQ", data, 8))


def budget(free, total_gpu, free_gpu, target=None, reserve=None, kv_resident=None, context=98304):
    # Allow for allocations after the expert tier is sized, including the CPU vision tower.
    goal = target if target is not None else round(min(7.0, max(4.0, free - 20)), 2)
    default_spare = 640 if total_gpu <= 12288 else min(2048, round(total_gpu * .09))
    spare = reserve if reserve is not None else default_spare
    kv_res = kv_resident if kv_resident is not None else (min(24576, context) if total_gpu <= 12288 else 0)
    require(free >= goal + 5, "Insufficient available RAM. Free memory and retry.")
    require(free_gpu >= spare + 3584, "Insufficient free VRAM. Close GPU workloads and retry.")
    return {"available_gib": free, "goal_gib": goal, "headroom_gib": round(goal + 4.25, 2),
            "gpu_total_mib": total_gpu, "gpu_free_mib": free_gpu, "reserve_mib": spare,
            "kv_resident": kv_res}


def hardware(a):
    smi = shutil.which("nvidia-smi.exe")
    require(smi, "nvidia-smi.exe is required on PATH")
    require(os.environ.get("CUDA_VISIBLE_DEVICES", "0") == "0",
            "Use the default single CUDA device or set CUDA_VISIBLE_DEVICES=0")
    line = sp.check_output([smi, "-i", "0", "--query-gpu=name,memory.total,memory.free",
                            "--format=csv,noheader,nounits"], text=True, timeout=10)
    name, total, free = line.strip().rsplit(",", 2)
    ram, avail = memory()
    plan = budget(avail, int(total), int(free), a.ram_target, a.vram_reserve, a.kv_resident, a.context)
    plan.update(gpu=name, total_gib=ram)
    print(json.dumps(plan), flush=True)
    return plan


def engine_check(exe, env):
    stamp(exe)
    with exe.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
        require(data.find(b"STRATA_PI_F16_SHARED") >= 0,
                "Missing Pi F16 patch. Build the patched engine before serving.")
    build = json.loads(sp.check_output([exe, "--build-info"], cwd=exe.parent, env=env, timeout=15))
    require(build.get("version") in weights.CONTROL_PINS and
            (build.get("geometry"), build.get("backend")) == ("q4_lite", "cuda") and
            build.get("verify_max_t") == 128,
            "Expected the patched 0.1.101 or 0.1.100 q4_lite CUDA build, verify_max_t=128")
    return build.get("version")


def drafting(a):
    mode = a.draft
    if mode == "auto":
        mode = "dflash2" if a.dflash.exists() else "mtp" if (a.mtp / "experts.bin").exists() else "none"
    if mode == "dflash2":
        # The layer is off. Only the vocabulary from the official control bundle is used.
        a.mtp = a.control / "data"
    if mode != "none":
        require(weights.digest(a.mtp / "draft_vocab.bin") ==
                "b1e1d3a7a9e4bf862dcd5923ce661fb59bbd07907e594df5cf86a62ac235cb91",
                "Unexpected Qwen4 draft vocabulary. Check --mtp or use --draft none.")
    if mode == "dflash2":
        require(weights.digest(a.dflash) in {
            "5998c27230a728413d0011a3f9522ea9f856b1ccd8d7f078c4a3335b62ff008b",
            "af02d7e35c0f6f48124096cd695a823e15ae10e3c3770e63493dc8475ab946c3",
            "b7db0283da0ac68ee28a338876ca71216af285f958b65a2e5af6d4352d6d0476",
            "0396fbc9a0569ec33e3890408491ccb1dc7e5c2fc5e771a58763293beed21d29"},
            "Expected a Qwen4 Strata DFlash2 Q4_0 pack")
    if mode == "mtp":
        for part in ("dense.bin", "dense.txt", "experts.bin", "experts.txt"):
            stamp(a.mtp / part)
    print("Requested drafter:", mode, flush=True)
    return mode


def profile(a, mode, plan, log, label):
    pack = a.runtime / "pack"
    kv_res = plan.get("kv_resident", 0)
    args = ["--pack", pack, "--native", a.runtime / "trunk40.gguf",
            "--ple-gguf", a.ple, "--ple-io", "direct",
            "--expert-profile", a.control / "data/qwen4_strp_ranks.bin",
            "--expert-cache", "auto", "--expert-cache-per-layer", "--resident-experts",
            "--pool-affinity", a.affinity, "--kv", "int8", "--kv-resident", kv_res, "--max-context", a.context,
            "--prompt-cache", 1, "--prompt-cache-every", 0, "--conversation-cache-mib", 0,
            "--prefill", "auto", "--vram-reserve-mib", plan["reserve_mib"]]
    if getattr(a, "engine_version", "0.1.101") != "0.1.100":
        host_core = getattr(a, "host_core", "sibling")
        aux_cpus = getattr(a, "aux_cpus", "auto")
        if host_core:
            args.extend(["--host-core", host_core])
        if aux_cpus and aux_cpus != "off":
            args.extend(["--aux-cpus", aux_cpus])
    if mode != "none":
        args.extend(["--mtp", a.mtp, "--spec", 6 if mode == "dflash2" else 4, "--spec-min-p", .5])
    else:
        # Native packs require a verifier width, even without a drafter.
        args.extend(["--spec", 2, "--suffix-draft", 0, "--lookup-chain", 0])
    if mode == "dflash2":
        args.extend(["--draft", mode, "--draft-model", a.dflash, "--draft-tap", "block-input",
                     "--draft-fallback", "none"])
    env = {"STRATA_RESIDENT_PIN": "0", "STRATA_Q4_TIER_RESET": "0",
           "STRATA_PI_F16_SHARED": "1",
           "STRATA_RESIDENT_HEADROOM_GIB": str(plan["headroom_gib"])}
    if kv_res == 0:
        env["STRATA_KV_AUTO_RESIDENT"] = "0"
    # vram_fit.fit_start() only respects a fixed KV placement in user_args.
    return dict(exe=str(a.engine), args=list(map(str, args)), cwd=str(a.control),
                user_args=["--kv-resident", str(kv_res), "--vram-reserve-mib", str(plan["reserve_mib"])],
                tokenizer=str(pack / "tokenizer"), model_name="qwen4-35b-a3b", arch="qwen4exp",
                log=str(log), lib_dirs=[], port=a.port, host="127.0.0.1",
                drafting="off" if mode == "none" else mode,
                effort="high", thinking="on", reasoning_budget_tokens=min(65536, a.context - 2048),
                gpu=0, kv_resident=kv_res, open_browser=False, idle_unload_s=a.idle,
                display_name="Pi-Agent-v5.1-" + label,
                env=env,
                vision=dict(exe=str(a.vision), mmproj=str(a.mmproj), model=str(a.gguf),
                            threads=min(8, os.cpu_count() or 1), gpu=False, elastic=True, elastic_idle_s=2))


@contextmanager
def child(a, cfg, folder):
    # Each invocation owns a fresh log and one Windows job. Closing the job also
    # reaps any encoder/engine children if the controller crashes or we exit.
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        s.bind((cfg["host"], a.port))
    src = folder / "profile.json"
    src.write_text(json.dumps(cfg, indent=2), encoding="utf8")
    cmd = [a.control / "python/python.exe", "-B", "strata.py", "serve", "--profile", src,
           "--host", cfg["host"], "--port", str(a.port), "--parallel", "1", "--quiet"]
    env = a.env.copy()
    if os.environ.get("STRATA_API_KEY"):
        env["STRATA_API_KEY"] = os.environ["STRATA_API_KEY"]
    kernel = ctypes.windll.kernel32
    kernel.CreateJobObjectW.restype = ctypes.c_void_p
    job = ctypes.c_void_p(kernel.CreateJobObjectW(None, None))
    if not job.value:
        raise ctypes.WinError()
    try:
        # JOBOBJECT_EXTENDED_LIMIT_INFORMATION on 64-bit Windows.
        require(ctypes.sizeof(ctypes.c_void_p) == 8, "Use 64-bit Python")
        info = ctypes.create_string_buffer(144)
        struct.pack_into("<I", info, 16, 0x2000)  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if not kernel.SetInformationJobObject(job, 9, info, len(info)):
            raise ctypes.WinError()
        with (folder / "controller.log").open("wb") as f:
            proc = sp.Popen(cmd, cwd=a.control, env=env, creationflags=sp.CREATE_NO_WINDOW,
                            stdout=f, stderr=sp.STDOUT)
            if not kernel.AssignProcessToJobObject(job, ctypes.c_void_p(int(proc._handle))):
                error = ctypes.WinError()
                proc.kill()
                proc.wait()
                raise error
            try:
                yield proc
            finally:
                kernel.TerminateJobObject(job, 1)
                proc.wait(timeout=15)
    finally:
        kernel.CloseHandle(job)


def launch(a, mode, label):
    import probe
    if a.cleanup:
        require(a.cleanup.is_file() and a.cleanup.suffix.lower() == ".ps1",
                "Expected a trusted PowerShell cleanup script")
        sp.run(["powershell.exe", "-NoProfile", "-File", a.cleanup.resolve(), "-BoostOnce"],
               timeout=60, check=True)
    plan = hardware(a)
    report = {"model": label, "drafter": mode, "plan": plan, "context": a.context, "cases": []}
    seen = [plan["available_gib"]]
    stop = threading.Event()

    def monitor():
        while not stop.wait(.25):
            seen[0] = min(seen[0], memory()[1])

    with tempfile.TemporaryDirectory(prefix="pi-v51-") as tmp:
        folder = Path(tmp)
        cfg = profile(a, mode, plan, folder / "engine.log", label)
        if a.action == "test":
            threading.Thread(target=monitor, daemon=True).start()
        try:
            with child(a, cfg, folder) as proc:
                probe.run(a, proc, cfg, report)
                if a.action == "serve":
                    print(f"Serving http://127.0.0.1:{a.port}/v1 (Ctrl+C to stop)", flush=True)
                    while proc.poll() is None:
                        time.sleep(.5)
                    raise RuntimeError(f"Controller exited unexpectedly ({proc.returncode})")
            report["passed"] = True
        except Exception:
            report["passed"] = False
            if not report["cases"]:
                for path in (folder / "controller.log", folder / "engine.log"):
                    if path.exists():
                        print(path.read_text(encoding="utf8", errors="replace")[-750:], file=sys.stderr)
            raise
        finally:
            stop.set()
            if a.action == "test":
                report["min_available_gib"] = seen[0]
                report["ram_goal_met"] = seen[0] >= plan["goal_gib"]
                print("Minimum sampled available RAM (GiB):", seen[0], flush=True)
                if not report["ram_goal_met"]:
                    print("RAM dipped below target. Increase --ram-target or free more memory.")
                if a.report:
                    with a.report.open("x", encoding="utf8") as f:
                        json.dump(report, f, indent=2)


def main():
    a = arguments()
    weights.components(a)
    for path, _ in weights.inputs(a).values():
        stamp(path)
    if a.action == "prepare":
        print("Prepared", weights.prepare(a), "in", a.runtime)
        return
    a.engine_version = engine_check(a.engine, a.env)
    stamp(a.vision)
    mode = drafting(a)
    if a.action == "doctor":
        hardware(a)
        weights.shared(a.gguf)
        if a.runtime.exists():
            weights.validate(a)
        else:
            print("Not prepared. Run prepare next.")
        print("Preflight only. Run test to verify generation.")
        return
    label = weights.validate(a)
    print("Runtime:", label, flush=True)
    launch(a, mode, label)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except (OSError, KeyError, ValueError, RuntimeError, sp.SubprocessError) as exc:
        sys.exit(f"Pi-Agent v5.1: {exc}")
