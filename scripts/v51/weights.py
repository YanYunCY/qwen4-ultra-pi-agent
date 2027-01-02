"""Prepare a separate Strata runtime. Never modify the downloaded GGUF files."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


RELEASES = {
    "af45dd906874acd6411aaf1308a5d57ff5fe5c5b7b80eed4e78d860a0828e252": "Standard-IQ3_S",
    "f64f2f24207367dde5ea626b9e27695cfde2ea392e4229510adc29bdacd4bccc": "Standard-IQ4_XS",
    "588336d3e737025aaa07d18c17b26d25b5debefa71302a1da4f0866b6dbeaf6b": "Standard-Q4_K_L",
    "b8a4936e17137f256f342eb96d120c3721b6e69a5225fe2aa010ddde2e574107": "Standard-Q4_K_M",
    "e24e16e7c725f666dfbab318d3dba7115418cedf00522e4ef223daca068ce4ee": "Standard-Q6_K",
    "fb04fa6a402e1cf16b6cac172aaa36d340f3b640d1475b8ddeae8fb184658465": "Uncensored-IQ3_S",
    "41477e0b3d76a534641aae7373d3a2bd0c824a3d0c54f6ed02d6f770f437d239": "Uncensored-IQ4_XS",
    "e706addb003bd5f5fe75d2dda8dfb5a2d35e930613f13633445baa4ac567062b": "Uncensored-Q4_K_L",
    "c6ff804f0d666e9b827568ad86e8c3141856f6b1ed0c436a2d3455ba3a7b5d04": "Uncensored-Q4_K_M",
    "98e42a7266d725eaf927917e4950c5e1151cf9408f8e59acd54363e69eecc8b4": "Uncensored-Q6_K",
}
PLE = {"2d98fe1c307fa80497dfc5e10ac47afddee0154a210f420431fe51831cda2c60": "Q4",
       "d40e5a44c5859d1a9c215c219feb1108d212898f8f3b74565703e3147d7bbf56": "Q8_0"}
VISION = {"bb5cba2aa1652906d6be343d6f81848257aa310e265160ee47f5aac050e64e6f": "v5-BF16"}
CONTROL_PINS = {
    "0.1.101": "d23d8a368d0d28f4b7c5f16b5e7a63feb1ed6bd8",
    "0.1.100": "0ad1f3d24c201765f14a0946cff9b4547b2c0daf",
}
PIN = CONTROL_PINS["0.1.101"]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def stamp(path):
    stat = path.stat()
    require(path.is_file() and stat.st_size, f"Missing or empty file: {path}")
    return [stat.st_size, stat.st_mtime_ns]


def digest(path):
    before = stamp(path)
    with path.open("rb") as stream:
        value = hashlib.file_digest(stream, "sha256").hexdigest()
    require(before == stamp(path), f"File changed while reading: {path}")
    return value


def components(a):
    c = a.control
    ver = (c / "VERSION").read_text().strip()
    commit = (c / "COMMIT").read_text().strip()
    require(CONTROL_PINS.get(ver) == commit,
            "Use the full v0.2.49 (0.1.101) or v0.2.48 (0.1.100) Windows control component.")
    for rel in ("python/python.exe", "strata.py", "tools/gguf_reader.py",
                "tools/qwen4_split_gguf.py", "tools/iq_pack.py", "data/qwen4_strp_ranks.bin"):
        stamp(c / rel)
    sys.path.insert(0, str(c / "tools"))


def shared(gguf):
    from gguf_reader import GGUFFile
    model = GGUFFile(gguf)
    table = {t.name: t for t in model.tensors}
    require(len(table) == len(model.tensors), "Duplicate tensor names")
    size = gguf.stat().st_size
    for t in table.values():
        n = t.expected_bytes()
        require(n and model.data_start + t.offset + n <= size, f"Unknown or short tensor: {t.name}")
    offsets = {}
    for i in range(12, 40):
        for key in ("gate", "up", "down"):
            name = f"blk.{i}.ffn_{key}_shexp.weight"
            t = table.get(name)
            dims = [512, 2048] if key == "down" else [2048, 512]
            require(t and t.type_name == "F16" and t.shape[:2] == dims and
                    t.expected_bytes() == 2097152, f"Expected original F16 matrix: {name}")
            offsets[name] = (model.data_start + t.offset, dims)
    return offsets


def check_pack(raw, folder):
    trunk = folder / "trunk40.gguf"
    pack = folder / "pack"
    original, split = shared(raw), shared(trunk)
    rows = {}
    for line in (pack / "index.txt").read_text(encoding="utf8").splitlines():
        fields = line.split()
        if fields and fields[0] in original:
            require(len(fields) >= 9 and fields[0] not in rows, "Malformed or duplicate pack entry")
            rows[fields[0]] = fields
    with raw.open("rb") as source, trunk.open("rb") as view, (pack / "dense.bin").open("rb") as dense:
        for name, (pos, dims) in original.items():
            row = rows.get(name)
            require(row and row[2] == "5" and int(row[4]) == 2097152 and
                    list(map(int, row[7:9])) == dims, f"Expected F16 pack entry: {name}")
            source.seek(pos)
            view.seek(split[name][0])
            dense.seek(int(row[3]))
            block = source.read(2097152)
            require(len(block) == 2097152 and block == view.read(len(block)) == dense.read(len(block)),
                    f"Matrix differs from original: {name}")
    for name in ("native_experts.txt", "tokenizer/vocab.json", "tokenizer/merges.txt",
                 "tokenizer/tokenizer.json", "tokenizer/chat_template.jinja"):
        stamp(pack / name)
    print("Verified 84 original F16 matrices against trunk and pack.", flush=True)


def inputs(a):
    return {"main": (a.gguf, RELEASES), "ple": (a.ple, PLE), "vision": (a.mmproj, VISION)}


def files(folder):
    data = [folder / "trunk40.gguf"]
    data.extend(p for p in (folder / "pack").rglob("*") if p.is_file())
    return {p.relative_to(folder).as_posix(): p for p in data}


def validate(a):
    base = a.runtime
    record = json.loads((base / "verified.json").read_bytes())
    require(record["control"] == PIN, "Unexpected preparation version")
    for key, (path, known) in inputs(a).items():
        item = record["inputs"][key]
        require(item["sha256"] in known and item["stamp"] == stamp(path) and
                item["path"] == str(path), f"{key} changed. Prepare a new runtime.")
        if a.deep:
            require(digest(path) == item["sha256"], f"Changed source: {key}")
    outputs = files(base)
    require(outputs.keys() == record["files"].keys(), "Runtime file list changed")
    for key, path in outputs.items():
        item = record["files"][key]
        require(stamp(path) == item["stamp"], f"Runtime changed: {key}")
        if a.deep:
            require(digest(path) == item["sha256"], f"Runtime checksum mismatch: {key}")
    check_pack(a.gguf, base)
    return RELEASES[record["inputs"]["main"]["sha256"]]


def prepare(a):
    if a.runtime.exists():
        require((a.runtime / "verified.json").is_file(),
                "Destination exists without a manifest. Select a new --runtime directory.")
        a.deep = True
        print("Checking existing runtime. No files will be overwritten.")
        return validate(a)
    parent = a.runtime.parent
    parent.mkdir(parents=True, exist_ok=True)
    require(shutil.disk_usage(parent).free > a.gguf.stat().st_size + 3 * 2**30,
            "Prepare needs free space for a second main GGUF plus 3 GiB.")
    record = {"control": PIN, "inputs": {}, "files": {}}
    for key, (path, known) in inputs(a).items():
        print(f"Hashing {key}...", flush=True)
        value = digest(path)
        require(value in known, f"{key} is not a recognized release file. Check the download.")
        record["inputs"][key] = {"sha256": value, "path": str(path), "stamp": stamp(path)}
        print(f"Verified {key} {known[value]}", flush=True)
    with tempfile.TemporaryDirectory(dir=parent, prefix=".pi-v51-") as tmp:
        folder = Path(tmp) / "build"
        folder.mkdir()
        trunk = folder / "trunk40.gguf"
        python = a.control / "python/python.exe"
        tools = a.control / "tools"
        for script, args in [("qwen4_split_gguf.py", [a.gguf, "--out", trunk]),
                             ("iq_pack.py", [trunk, "--out", folder / "pack", "--compat-bf16"])]:
            subprocess.run([python, "-B", tools / script, "--gguf", *args], cwd=a.control,
                           env=a.env, check=True)
        check_pack(a.gguf, folder)
        for key, path in files(folder).items():
            record["files"][key] = {"sha256": digest(path), "stamp": stamp(path)}
        for key, (path, _) in inputs(a).items():
            require(stamp(path) == record["inputs"][key]["stamp"], "Inputs changed during build")
        (folder / "verified.json").write_text(json.dumps(record, indent=2), encoding="utf8")
        folder.rename(a.runtime)  # Windows refuses an existing destination.
    return RELEASES[record["inputs"]["main"]["sha256"]]
