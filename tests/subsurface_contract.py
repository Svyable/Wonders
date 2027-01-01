#!/usr/bin/env python3
"""Validate provenance and generated artifact consistency."""
from pathlib import Path
import json, re
ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/"source/subsurface/catalogue.json").read_text())
sources={s["id"]:s for s in data["sources"]}
sites={s["id"]:s for s in data["sites"]}
assert len(sources)==len(data["sources"])
assert len(sites)==len(data["sites"])
assert len({f["id"] for f in data["features"]})==len(data["features"])
assert data["registration"]["rawScans"] is False
for f in data["features"]:
    assert f["site"] in sites and f["evidence"] in ("explored","detected","disputed")
    assert f["sources"] and all(s in sources for s in f["sources"])
    assert f["datum"] and f["note"] and f["method"]
    assert f["depth"] is None or 0<=f["depth"][0]<=f["depth"][1]
    if f["geometry"]=="hypothesis": assert f["evidence"]=="disputed"
    if f["depth"] is None: assert f["geometry"] in ("unlocated","hypothesis")
    if "sar" in f["sources"]: assert "retraction" in f["sources"] and f["evidence"]=="disputed"
assert sources["sar"]["status"]=="retracted"
assert all(s["url"].startswith("https://") for s in sources.values())
page=(ROOT/"beneath/index.html").read_text()
embedded=re.search(r'<script id="catalogue" type="application/json">(.*?)</script>',page,re.S)
assert embedded and json.loads(embedded.group(1))==data
assert "__CATALOGUE__" not in page
assert 'id="disputed" type="checkbox">' in page
template=(ROOT/"source/subsurface/template.html").read_text()
payload=json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
engine=(ROOT/"source/subsurface/orbit_engine.js").read_text()
grid=(ROOT/"source/subsurface/grid_engine.js").read_text()
assert page==template.replace("__CATALOGUE__",payload).replace("__ORBIT_ENGINE__",engine).replace("__GRID_ENGINE__",grid)
assert "__GRID_ENGINE__" not in page
assert "__ORBIT_ENGINE__" not in page
assert 'id="view"' in page and 'id="near"' in page and 'id="far"' in page
assert data["spatial"]["verticalDatum"] is None
assert data["spatial"]["unit"]=="m"
assert all(i in sources for i in data["spatial"]["sourceIds"]+data["geology"]["sourceIds"])
assert len(data["spatial"]["monuments"])==3
for m in data["spatial"]["monuments"]:
    assert len(m["corners"])==4
    assert max(abs(sum(p[i] for p in m["corners"])/4-m["center"][i]) for i in (0,1))<0.2
assert sum(s["count"] for s in data["geology"]["surveys"])==55
assert all(f["depth"] is None for f in data["features"] if f["site"]=="teotihuacan")
m=data["measurements"]
assert m["source"] in sources and m["feature"] in {f["id"] for f in data["features"]}
assert m["frame"]["globalTransform"] is None
assert {p["id"] for p in m["parameters"]}=={"W","H","L","X","Y","Z","slope"}
for p in m["parameters"]:
    for k in ("nagoya","cea"):
        assert len(p[k])==3 and p[k][1]>=0 and p[k][2]>=0
assert len({v["id"] for v in data["datasets"]})==len(data["datasets"])
assert all(v["source"] in sources and v["site"] in sites for v in data["datasets"])
assert [v["id"] for v in data["datasets"] if v["availability"]=="embedded"]==["nfc-params"]
assert len(sites)==29
assert len(data["features"])==65
assert len(sources)==68
for s in sites.values():
    assert s["country"] and s["aliases"] and s["anchorSource"].startswith("https://")
    assert -90<=s["lat"]<=90 and -180<=s["lon"]<=180
assert all(f["yearBasis"] for f in data["features"] if f["site"] not in ("giza","hawara","teotihuacan"))
features={f["id"]:f for f in data["features"]}
assert len(data["architecture"])==12
for m in data["architecture"]:
    assert m["site"]==features[m["feature"]]["site"] and m["source"] in sources
    assert m["source"] in features[m["feature"]]["sources"]
    assert m["kind"] in ("levels","sequence","branches","inventory")
    assert m["nodes"] and all(0<=i<len(m["nodes"]) for link in m["links"] for i in link)
    assert features[m["feature"]]["evidence"]=="explored"
    assert "note" in m
for m in data["comparisons"]:
    assert m["feature"] in features and m["source"] in features[m["feature"]]["sources"]
    assert m["kind"] in ("depth","route-length","levels") and m["value"]>0
    assert m["unit"]==("levels" if m["kind"]=="levels" else "m")
    assert m["qualifier"]
archives=data["surveyArchives"]
assert len(archives)==3
assert all(a["license"]=="CC BY 4.0" and a["url"].startswith("https://zenodo.org/records/") for a in archives)
assert all(re.fullmatch(r"[0-9a-f]{32}",f["md5"]) and f["url"].startswith("https://zenodo.org/records/") for a in archives for f in a["files"])
coords=archives[0]["coordinates"]
assert [p[0] for p in coords]==list(range(1,49))
assert all(len(p)==4 and all(isinstance(x,(int,float)) for x in p) for p in coords)
assert coords[0]==[1,-4.366994,1.87499,-0.398361] and coords[-1]==[48,2.465,5.69,-0.5]
assert all("not acquired"==f["state"] for a in archives for f in a["files"] if f["name"]!="Electrode coordinates.txt")
print("Global catalogue, architecture, dimensions and open archive contract passed")

# Test the acquisition safety gate without touching the network or claiming a source download.
import hashlib, importlib.util, io, tempfile
spec=importlib.util.spec_from_file_location("acquire_archive",ROOT/"source/subsurface/acquire_archive.py")
acq=importlib.util.module_from_spec(spec)
spec.loader.exec_module(acq)
class FixtureResponse(io.BytesIO):
    def geturl(self): return "https://zenodo.org/fixture"
fixture=b"offline checksum test"
def opener(url,timeout): return FixtureResponse(fixture)
manifest={"name":"fixture.txt","url":"https://zenodo.org/records/fixture","md5":hashlib.md5(fixture,usedforsecurity=False).hexdigest(),"maxBytes":100}
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp)
    for bad in [dict(manifest,md5="0"*32),dict(manifest,maxBytes=1),dict(manifest,name="../escape.txt")]:
        try:
            acq.acquire(archives[0],bad,dest,opener)
            raise AssertionError("unsafe acquisition accepted")
        except ValueError: pass
        assert not list(dest.iterdir())
    result=acq.acquire(archives[0],manifest,dest,opener)
    assert (dest/"fixture.txt").read_bytes()==fixture
    assert result["sha256"]==hashlib.sha256(fixture).hexdigest()
    try:
        acq.acquire(archives[0],manifest,dest,opener)
        raise AssertionError("overwrite accepted")
    except FileExistsError: pass
print("Offline acquisition checksum and failure-cleanup tests passed")

# Round 12: separate observation, construction and claims metadata.
bv=data["bigVoidObservatory"]
assert bv["feature"]=="bigvoid" and bv["source"]=="bigvoid" and bv["reportYear"]==2017
assert bv["registration"] is None and bv["rawScans"] is False and bv["geometry"]=="illustrative-only"
assert features["bigvoid"]["geometry"]=="unlocated" and features["bigvoid"]["depth"] is None
assert features["bigvoid"]["evidence"]=="detected"
assert [d["id"] for d in bv["detectors"]]==["nagoya","kek","cea"]
assert [h["id"] for h in bv["hypotheses"]]==["signal","horizontal","inclined","multiple"]
assert [m["value"] for m in bv["metrics"]]==["≥30 m","40–50 m","21 m","Comparable"]
assert "not vertical altitude or ground depth" in bv["metrics"][1]["note"]
assert all(c["url"].startswith("https://") for c in bv["context"])
chron=data["architecturalChronology"]["entries"]
assert set(chron)=={"bigvoid","nfc","osiris"}
assert all(e["status"]=="inferred" and e["earliestBce"]>=e["latestBce"]>0 for e in chron.values())
assert all(x in sources for e in chron.values() for x in e["sources"])
assert chron["osiris"]["partial"] is True
assert "khafre-shafts" not in chron and "sar-khufu" not in chron
sar=data["sarInterpretation"]
assert sar["rawScans"] is False and sar["registration"] is None
assert sar["reportedCount"]==8 and sar["reportedDepthM"]==648
assert sar["paperSource"]=="sar" and sar["retractionSource"]=="retraction"
assert sources["sar"]["status"]=="retracted" and features["khafre-shafts"]["evidence"]=="disputed"
assert "not LiDAR" in sar["note"] and "No original SAR" in sar["availability"]
print("Big Void observations, independent chronology and disputed SAR provenance contract passed")
