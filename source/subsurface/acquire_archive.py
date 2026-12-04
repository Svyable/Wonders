#!/usr/bin/env python3
"""Explicit, bounded download of a pinned open survey file; no automatic downloads."""
import argparse, hashlib, json, os, tempfile
from pathlib import Path
from urllib.request import urlopen
ROOT=Path(__file__).resolve().parents[2]
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("filename")
    parser.add_argument("destination",type=Path,help="directory outside generated bundles")
    args=parser.parse_args()
    data=json.loads((ROOT/"source/subsurface/catalogue.json").read_text(encoding="utf-8"))
    archive=next((a for a in data["surveyArchives"] if a["id"]==args.archive),None)
    if not archive: parser.error("unknown archive")
    f=next((v for v in archive["files"] if v["name"]==args.filename),None)
    if not f or "maxBytes" not in f: parser.error("file not in bounded acquisition allowlist")
    try:
        print(json.dumps(acquire(archive,f,args.destination),indent=2))
    except (OSError,ValueError) as exc:
        parser.exit(1,f"Acquisition failed: {exc}\n")

def acquire(archive,f,destination,opener=urlopen):
    """Install a single explicitly allowlisted file only after checksum validation."""
    if Path(f["name"]).name!=f["name"] or not f["url"].startswith("https://zenodo.org/records/"):
        raise ValueError("invalid manifest file")
    destination.mkdir(parents=True,exist_ok=True)
    dst=destination/f["name"]
    if dst.exists(): raise FileExistsError(dst)
    md5=hashlib.md5(usedforsecurity=False)
    sha256=hashlib.sha256()
    size=0
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(dir=destination,delete=False) as out:
            tmp=Path(out.name)
            with opener(f["url"],timeout=30) as response:
                if not response.geturl().startswith("https://"): raise ValueError("non-HTTPS redirect")
                while chunk:=response.read(65536):
                    size+=len(chunk)
                    if size>f["maxBytes"]: raise ValueError("file exceeds acquisition bound")
                    md5.update(chunk)
                    sha256.update(chunk)
                    out.write(chunk)
        if md5.hexdigest()!=f["md5"]: raise ValueError("publisher MD5 mismatch")
        os.link(tmp,dst)
        return {"file":str(dst),"bytes":size,"md5":md5.hexdigest(),"sha256":sha256.hexdigest(),"doi":archive["doi"],"license":archive["license"]}
    finally:
        if tmp is not None: tmp.unlink(missing_ok=True)
if __name__=="__main__": main()
