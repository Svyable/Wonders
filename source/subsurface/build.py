#!/usr/bin/env python3
"""Generate the standalone offline BENEATH explorer."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/"source/subsurface"
data=json.loads((src/"catalogue.json").read_text(encoding="utf-8"))
template=(src/"template.html").read_text(encoding="utf-8")
assert template.count("__CATALOGUE__")==1 and template.count("__ORBIT_ENGINE__")==1
engine=(src/"orbit_engine.js").read_text(encoding="utf-8")
grid=(src/"grid_engine.js").read_text(encoding="utf-8")
assert template.count("__GRID_ENGINE__")==1
# Compact ASCII-safe JSON; prevent script tag termination.
payload=json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
out=ROOT/"beneath/index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(template.replace("__CATALOGUE__",payload).replace("__ORBIT_ENGINE__",engine).replace("__GRID_ENGINE__",grid),encoding="utf-8")
print(out)
