"""Loopback-only generation checks. No prompt, completion or image is saved in reports."""
import base64
import ctypes
import http.client
import json
import os
from pathlib import Path
import re
import struct
import time
import zlib

from weights import require


def disk_read(drive):
    """Windows volume counter, including other processes. Unavailable is not zero."""
    if not re.fullmatch("[a-zA-Z]:", drive):
        return None
    k = ctypes.windll.kernel32
    k.CreateFileW.restype = ctypes.c_void_p
    handle = ctypes.c_void_p(k.CreateFileW("\\\\.\\" + drive, 0, 3, None, 3, 0, None))
    if handle.value == ctypes.c_void_p(-1).value:
        return None
    try:
        data = ctypes.create_string_buffer(256)
        length = ctypes.c_ulong()
        if k.DeviceIoControl(handle, 0x70020, None, 0, data, 256, ctypes.byref(length), None):
            return struct.unpack_from("<Q", data)[0]
    finally:
        k.CloseHandle(handle)
    return None


def picture():
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    pixels = bytearray()
    for y in range(256):
        pixels.append(0)
        for x in range(512):
            if 48 <= x < 208 and 48 <= y < 208:
                pixels.extend((0, 40, 255))
            elif (x - 384)**2 + (y - 128)**2 < 80**2:
                pixels.extend((255, 0, 0))
            else:
                pixels.extend((255, 255, 255))
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 512, 256, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))
    return "data:image/png;base64," + base64.b64encode(png).decode("ascii")


def api(port, payload=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=300 if payload else 2)
    headers = {"Content-Type": "application/json"}
    if payload and os.environ.get("STRATA_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["STRATA_API_KEY"]
    try:
        if payload:
            conn.request("POST", "/v1/chat/completions", json.dumps(payload), headers)
        else:
            conn.request("GET", "/health")
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Local Strata returned HTTP {response.status}")
        return json.load(response)
    finally:
        conn.close()


def read_log(path):
    return path.read_text(encoding="utf8", errors="replace") if path.exists() else ""


def check_errors(log):
    error = re.search(r"a window failed|pinned-memory-exhausted|is not served natively|"
                      r"CUDA error|out of memory|window warm-up failed", log, re.I)
    require(not error, f"Engine failure: {error[0]}" if error else "")


def check_start(log, mode, kv_resident=0):
    check_errors(log)
    start = re.findall(r"^strata start: .*?\bdrafter=(\S+)", log, re.M)
    require(start and start[-1] == mode, f"Drafter mismatch: expected {mode}, saw {start[-1:]}")
    if mode != "none":
        section = log.rsplit("strata start:", 1)[-1]
        require("window warm-up: ms per width" in section, "No successful window warm-up")
        windows = {int(n) for n in re.findall(r"captured the (\d+)-token window "
                                               r"\(upload no error, sync no error\)", section)}
        wanted = set(range(1, 9)) if mode == "dflash2" else set(range(1, 5))
        require(wanted <= windows, f"Missing verifier windows: {sorted(wanted - windows)}")
    line = log.rsplit("strata start:", 1)[-1].splitlines()[0]
    fields = dict(re.findall(r"\b(kv|slots|experts_ram_gib|experts_ssd_gib|vram_free_mib)=(\S+)", line))
    allowed = ("/vram", "/streamed") if kv_resident > 0 else ("/vram",)
    require(fields.get("kv", "").endswith(allowed), "Controller changed KV placement")
    return fields


def ready(proc, cfg, log):
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        require(proc.poll() is None, "Controller exited before readiness")
        check_errors(read_log(log))
        try:
            h = api(cfg["port"])
        except (OSError, http.client.HTTPException, RuntimeError):
            time.sleep(.25)
            continue
        require(h.get("service") == "strata" and h.get("model") == cfg["model_name"]
                and h.get("images") and h.get("api_key") == bool(os.environ.get("STRATA_API_KEY")),
                "Unexpected model, vision or authentication state")
        if h.get("loaded"):
            expected = int(cfg["args"][cfg["args"].index("--max-context") + 1])
            require(h.get("max_context") == expected, "Effective context differs from requested context")
            return
        time.sleep(.25)
    raise TimeoutError("Strata did not load within 180 s")


def timings(before, after):
    require(after.startswith(before), "Engine log rotated during measurement")
    delta = after[len(before):]
    matches = re.findall(r"prompt (\d+) tokens .*? (\d+) generated in (\d+) ms \(([\d.]+) tok/s\)", delta)
    require(len(matches) == 1, "Expected exactly one fresh generation record. Run the test alone.")
    n, tokens, elapsed, rate = matches[0]
    stats = dict(input_tokens=int(n), generated=int(tokens), decode_ms=int(elapsed), decode_tps=float(rate))
    counters = [re.findall(r"(\d+) blob reads from the file", part) for part in (before, delta)]
    diff = int(counters[1][-1]) - int(counters[0][-1]) if all(counters) else None
    stats["expert_blob_reads"] = diff if diff is not None and diff >= 0 else None
    accepted = re.search(r"drafts accepted (\d+) of (\d+)", delta)
    if accepted:
        stats.update(accepted=int(accepted[1]), proposed=int(accepted[2]))
    return stats


def cases(long):
    yield "warm", "64 加 29 等于多少？只输出结果的阿拉伯数字。", 64
    yield "vision", [{"type": "text", "text": "请只用中文从左到右依次说出两个图形的颜色和形状。"},
                     {"type": "image_url", "image_url": {"url": picture()}}], 128
    yield "tool", "请调用 get_temperature 查询上海的气温。使用中文城市名。不要猜测或直接回答。", 128
    yield "code", ("用 Python 写一个简单的去重函数，保留整数列表里每个整数第一次出现的顺序，附一个调用示例。"
                   "然后用三句话说明原理、时间复杂度和空间复杂度。"), 512
    yield "reasoning", "仓库有 12 箱，每箱 8 本，送出 3 本，还剩多少本？只给阿拉伯数字。", 1024
    if long:
        codes = {48: "BK74", 2102: "FB25", 4411: "KM39"}
        doc = "\n".join(f"Entry {n}: archived daily report, zero errors, status reviewed, "
                        f"owner {codes.get(n, 'none')}." for n in range(1, 4451))
        yield "long", doc + "\n请按顺序只抄出第 48、2102、4411 三个条目的 owner，用空格分隔。", 96


def correct(kind, result):
    choice = result["choices"][0]
    message = choice["message"]
    if kind == "tool":
        calls = message.get("tool_calls") or []
        if len(calls) != 1 or choice["finish_reason"] != "tool_calls":
            return False
        call = calls[0]["function"]
        return call["name"] == "get_temperature" and json.loads(call["arguments"]) == {"city": "上海"}
    if choice["finish_reason"] != "stop":
        return False
    text = (message.get("content") or "").strip()
    if kind == "vision":
        return bool(re.search(r"蓝.{0,12}方.{0,30}红.{0,12}圆", text, re.S))
    if kind == "code":
        return bool(re.search(r"\bdef \w+\(", text))
    if kind == "long":
        return text.split() == ["BK74", "FB25", "KM39"]
    if kind == "reasoning":
        detail = result.get("usage", {}).get("completion_tokens_details") or {}
        return text == "93" and bool(message.get("reasoning_content") or message.get("reasoning")
                                    or detail.get("reasoning_tokens"))
    return text == "93"


def request(cfg, case, log, drives, report):
    name, prompt, limit = case
    payload = dict(model=cfg["model_name"], messages=[dict(role="user", content=prompt)],
                   temperature=0, seed=42, stream=False, max_tokens=limit)
    if name != "reasoning":
        payload.update(reasoning_effort="none", chat_template_kwargs={"enable_thinking": False})
    if name == "tool":
        args = dict(type="object", properties={"city": {"type": "string"}}, required=["city"])
        payload["tools"] = [dict(type="function", function=dict(
            name="get_temperature", description="查询指定城市的当天气温。", parameters=args))]
    before = read_log(log)
    base = {drive: disk_read(drive) for drive in drives}
    start = time.monotonic()
    result = api(cfg["port"], payload)
    item = {"case": name, "wall_s": round(time.monotonic() - start, 3)}
    end = {drive: disk_read(drive) for drive in drives}
    item["volume_read_mib"] = [
        round((end[d] - base[d]) / 2**20, 2)
        if None not in (end[d], base[d]) and end[d] >= base[d] else None for d in drives]
    time.sleep(.2)
    after = read_log(log)
    info = check_start(after, report["drafter"], cfg.get("kv_resident", 0))
    if name in ("warm", "reload"):
        item["engine"] = info
    # A reload may truncate the old log and reset its cumulative counters.
    item.update(timings(after.rsplit("strata start:", 1)[0] if name == "reload" else before, after))
    if name == "reload":
        item["expert_blob_reads"] = None
    item["passed"] = correct(name, result) and (name != "long" or item["input_tokens"] >= 92000)
    report["cases"].append(item)
    print(json.dumps(item), flush=True)
    require(item["passed"], f"Real response failed the {name} check")


def run(a, proc, cfg, report):
    log = Path(cfg["log"])
    drives = list(dict.fromkeys([a.runtime.drive, a.ple.drive, a.mmproj.drive]))
    ready(proc, cfg, log)
    for case in cases(a.long):
        request(cfg, case, log, drives, report)
        if a.action == "serve":
            return
    if a.reload:
        deadline = time.monotonic() + 2 * a.idle + 15
        while api(a.port).get("loaded") is not False:
            require(time.monotonic() < deadline, "Idle unload not observed")
            time.sleep(.5)
        print("Idle unload confirmed. Testing automatic reload.", flush=True)
        request(cfg, ("reload", "只给数字。100 减 7 是多少？", 64), log, drives, report)
        ready(proc, cfg, log)
