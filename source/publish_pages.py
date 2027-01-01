#!/usr/bin/env python3
"""Build and check the explicit public-only Pages artifact."""
import argparse
from pathlib import Path
from shutil import copyfile
from build_share_routes import ROOT,routes
def public_paths():
    names={"index.html","beneath/index.html","space-weather/index.html","assets/wonders-then-now-social-v1.jpg","assets/giza-atlas-social-v3.jpg","assets/beneath-atlas-social-v2.jpg"}
    for _,site,card,_ in routes():
        names.add(site["id"]+"/index.html")
        names.add("assets/"+card["image"])
        if card.get("video"):names.add("assets/"+card["video"])
    return sorted(names)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    out=Path(args.out).resolve()
    assert out!=ROOT and out not in ROOT.parents
    paths=public_paths()
    if not args.check:
        assert not out.exists() or (out.is_dir() and not any(out.iterdir())), "Choose an empty output folder"
        out.mkdir(parents=True,exist_ok=True)
        for name in paths:
            source=ROOT/name
            assert source.is_file() and not source.is_symlink(),f"Missing approved asset or route: {name}"
            dest=out/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            copyfile(source,dest)
        (out/".nojekyll").write_bytes(b"")
    expected=set(paths)|{".nojekyll"}
    actual={str(p.relative_to(out)) for p in out.rglob("*") if p.is_file()}
    assert actual==expected,(actual-expected,expected-actual)
    for name in paths:assert (ROOT/name).read_bytes()==(out/name).read_bytes(),name
    assert (out/".nojekyll").read_bytes()==b""
    print("Verified allowlisted Pages artifact:",len(expected),"files;",sum((out/n).stat().st_size for n in expected),"bytes.")
if __name__=="__main__":
    main()
