#!/usr/bin/env python3
"""Generate the standalone offline BENEATH explorer."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/"source/subsurface"
data=json.loads((src/"catalogue.json").read_text(encoding="utf-8"))
template=(src/"template.html").read_text(encoding="utf-8")
assert template.count("__CATALOGUE__")==1
# Compact ASCII-safe JSON; prevent script tag termination.
payload=json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
out=ROOT/"beneath/index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(template.replace("__CATALOGUE__",payload),encoding="utf-8")
print(out)
