#!/usr/bin/env python3
"""Check model files: python check_models.py [models folder]"""
import gzip, pathlib, sys

folder = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent / "models")
for f in sorted(folder.glob("*.gz")):
    try:
        with gzip.open(f) as g:
            while g.read(1 << 20):
                pass
        result = "OK "
    except Exception as e:
        result = f"BAD ({e})"
    print(f"{f.stat().st_size / 1e6:6.1f} MB  {f.name:32} {result}")
