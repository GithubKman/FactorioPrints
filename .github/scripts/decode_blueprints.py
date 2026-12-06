#!/usr/bin/env python3
"""Decode Factorio blueprint strings to JSON.

Format (https://wiki.factorio.com/Blueprint_string_format):
  1 version byte (currently '0') + base64( zlib( JSON ) )

For every non-JSON file in the given directories that has no "{name}.json" next to
it yet, writes one. Existing JSON files are left untouched.
"""
import base64
import json
import sys
import zlib
from pathlib import Path


def decode(blueprint: str) -> dict:
    blueprint = blueprint.strip()
    version, payload = blueprint[0], blueprint[1:]
    if version != "0":
        raise ValueError(f"unsupported blueprint string version {version!r}")
    return json.loads(zlib.decompress(base64.b64decode(payload)))


def main(dirs: list[str]) -> int:
    failed = False
    for d in dirs:
        for src in sorted(Path(d).iterdir()):
            if not src.is_file() or src.suffix == ".json" or src.name.startswith("."):
                continue
            dst = src.with_suffix(".json")
            if dst.exists():
                print(f"{src}: already converted, skipping")
                continue
            try:
                data = decode(src.read_text(encoding="utf-8"))
            except Exception as e:  # noqa: BLE001
                print(f"::error file={src}::failed to decode: {e}")
                failed = True
                continue
            dst.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"{src} -> {dst}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["books", "prints"]))
