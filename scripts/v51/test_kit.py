"""Focused offline regression checks. Run with python -B scripts/v51/test_kit.py."""
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import pi
import probe
import weights


class KitTests(unittest.TestCase):
    def test_memory_targets(self):
        p8 = pi.budget(19, 8188, 6600)
        self.assertEqual(p8["goal_gib"], 4)
        self.assertEqual(p8["reserve_mib"], 640)
        self.assertEqual(p8["kv_resident"], 24576)
        p24 = pi.budget(35, 24576, 20000)
        self.assertEqual(p24["goal_gib"], 7)
        self.assertEqual(p24["kv_resident"], 0)
        with self.assertRaises(ValueError):
            pi.budget(18, 8188, 1000)
        with self.assertRaises(ValueError):
            pi.budget(7, 8188, 6600)

    def test_drafter_is_exclusive_and_vram_fit_keeps_kv(self):
        a = SimpleNamespace(**{k: Path(k) for k in
                            "runtime control ple engine vision mmproj gguf mtp dflash".split()},
                            context=98304, port=11459, idle=300, affinity="all")
        for mode in ("dflash2", "mtp", "none"):
            cfg = pi.profile(a, mode, pi.budget(22, 8188, 6500), Path("log"), "test")
            args = cfg["args"]
            self.assertEqual("--draft-model" in args, mode == "dflash2")
            self.assertEqual("--mtp" in args, mode != "none")
            self.assertEqual(cfg["user_args"][:2], ["--kv-resident", "24576"])
            self.assertEqual(args[args.index("--host-core") + 1], "sibling")
            self.assertEqual(args[args.index("--aux-cpus") + 1], "auto")
            self.assertNotIn("STRATA_KV_AUTO_RESIDENT", cfg["env"])
            self.assertEqual(cfg["env"]["STRATA_PI_F16_SHARED"], "1")
            self.assertEqual(cfg["vision"]["model"], "gguf")
            for key, value in (("--prompt-cache", "1"), ("--prompt-cache-every", "0"),
                               ("--conversation-cache-mib", "0")):
                self.assertEqual(args[args.index(key) + 1], value)
        cfg_full = pi.profile(a, "dflash2", pi.budget(35, 24576, 20000), Path("log"), "test")
        self.assertEqual(cfg_full["user_args"][:2], ["--kv-resident", "0"])
        self.assertEqual(cfg_full["env"]["STRATA_KV_AUTO_RESIDENT"], "0")

    def test_rejects_old_q8_and_stock_engine(self):
        t = SimpleNamespace(name="blk.12.ffn_gate_shexp.weight", type_name="Q8_0",
                            offset=0, expected_bytes=lambda: 1)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "dummy"
            path.write_bytes(b"unpatched")
            with self.assertRaisesRegex(ValueError, "Missing Pi F16"):
                pi.engine_check(path, {})
            gguf = SimpleNamespace(tensors=[t], data_start=0)
            with patch.dict("sys.modules", {"gguf_reader": SimpleNamespace(GGUFFile=lambda _: gguf)}):
                with self.assertRaisesRegex(ValueError, "original F16"):
                    weights.shared(path)

    def test_stale_or_incomplete_warmup_cannot_pass(self):
        good = "strata start: engine=test drafter=dflash2 kv=int8/98304/vram\n"
        good += "".join(f"captured the {n}-token window (upload no error, sync no error)\n"
                        for n in range(1, 9)) + "window warm-up: ms per width\n"
        probe.check_start(good, "dflash2", 0)
        probe.check_start(good.replace("/vram", "/streamed"), "dflash2", 24576)
        for text in ("", good + "is not served natively", good.replace("/vram", "/ram"),
                     good + good.splitlines()[0], good.replace("8-token", "7-token")):
            with self.assertRaises(ValueError):
                probe.check_start(text, "dflash2", 0)

    def test_request_deltas_and_missing_counters(self):
        timing = "prompt 59 tokens = 0 reused, 261 generated in 3371 ms (77.4 tok/s)\n"
        before = "425 blob reads from the file\n"
        for count, expected in [(425, 0), (432, 7), (41, None)]:
            now = before + timing + f"{count} blob reads from the file"
            self.assertEqual(probe.timings(before, now)["expert_blob_reads"], expected)
        self.assertIsNone(probe.timings("", timing)["expert_blob_reads"])
        for after in (before, before + timing * 2):
            with self.assertRaises(ValueError):
                probe.timings(before, after)

    def test_rejects_wrong_city_and_truncated_code(self):
        response = {"choices": [{"message": {"tool_calls": [{"function": {
            "name": "get_temperature", "arguments": '{"city":"北京"}'}}]},
            "finish_reason": "tool_calls"}]}
        self.assertFalse(probe.correct("tool", response))
        self.assertFalse(probe.correct("code", {"choices": [
            {"message": {"content": "def f():"}, "finish_reason": "length"}]}))

    def test_accepts_0100_and_0101_control_pins(self):
        self.assertIn("0.1.100", weights.CONTROL_PINS)
        self.assertIn("0.1.101", weights.CONTROL_PINS)
        for ver, commit in weights.CONTROL_PINS.items():
            with tempfile.TemporaryDirectory() as d:
                c = Path(d)
                (c / "VERSION").write_text(ver, encoding="utf8")
                (c / "COMMIT").write_text(commit, encoding="utf8")
                for rel in ("python/python.exe", "strata.py", "tools/gguf_reader.py",
                            "tools/qwen4_split_gguf.py", "tools/iq_pack.py", "data/qwen4_strp_ranks.bin"):
                    p = c / rel
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(b"x")
                weights.components(SimpleNamespace(control=c))
        with tempfile.TemporaryDirectory() as d:
            c = Path(d)
            (c / "VERSION").write_text("0.1.101", encoding="utf8")
            (c / "COMMIT").write_text("0" * 40, encoding="utf8")
            with self.assertRaises(ValueError):
                weights.components(SimpleNamespace(control=c))


if __name__ == "__main__":
    unittest.main()
