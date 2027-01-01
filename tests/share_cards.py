#!/usr/bin/env python3
"""Validate static preview metadata, stable native route and reviewed asset bytes."""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parents[1]
BASE="https://svyable.github.io/Wonders/"
CONFIG=json.loads((ROOT/"source/share_routes.json").read_text())
class Surface(HTMLParser):
    def __init__(self):
        super().__init__();self.in_head=False;self.in_footer=False;self.tags={};self.footer=[];self.frames=[];self.videos=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="head":self.in_head=True
        if tag=="footer":self.in_footer=True
        if self.in_head and tag=="meta":
            key=a.get("property") or a.get("name")
            if key and key.startswith(("og:","twitter:")):self.tags.setdefault(key,[]).append(a.get("content"))
        if self.in_footer and tag=="a":self.footer.append(a.get("href"))
        if tag=="iframe":self.frames.append(a)
        if tag=="video":self.videos.append(a)
    def handle_endtag(self,tag):
        if tag=="head":self.in_head=False
        if tag=="footer":self.in_footer=False
def jpeg_dimensions(data):
    assert data[:2]==b"\xff\xd8","Not JPEG"
    i=2
    while i+7<len(data):
        assert data[i]==255,"Malformed JPEG marker"
        while data[i]==255:i+=1
        marker=data[i];i+=1;n=int.from_bytes(data[i:i+2],"big")
        if marker in (0xc0,0xc1,0xc2):
            return int.from_bytes(data[i+5:i+7],"big"),int.from_bytes(data[i+3:i+5],"big")
        assert n>=2,"Malformed JPEG length"
        i+=n
    raise ValueError("No JPEG frame dimensions")
def fetch(url,mime):
    with urlopen(Request(url,headers={"User-Agent":"Twitterbot/1.0","Accept-Encoding":"identity"}),timeout=16) as response:
        assert response.status==200 and response.headers.get_content_type()==mime,(url,response.status,response.headers)
        return response.read()
def require(condition,label):
    if not condition:raise AssertionError(label)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root",nargs="?",default=str(ROOT));ap.add_argument("--live",action="store_true")
    ap.add_argument("--metadata-only",action="store_true",help="Candidate review before genuine capture assets are committed; never suffices for deployment")
    args=ap.parse_args();root=Path(args.root)
    require(not(args.live and args.metadata_only),"live mode requires actual assets")
    selected={r["id"]:r for r in CONFIG["sites"]}
    route_cards=[("","wonders-then-now-social-v1.jpg"),("beneath/","beneath-atlas-social-v2.jpg")]
    route_cards.extend((key+"/",r["image"]) for key,r in selected.items())
    used_assets=set()
    for route,asset in route_cards:
        raw=(root/route/"index.html").read_bytes()
        if args.live:require(fetch(BASE+route,"text/html")==raw,route+" served HTML bytes")
        head=Surface();head.feed(raw.decode("utf-8"))
        uri=BASE+"assets/"+asset
        expected={"og:type":"website","og:site_name":"Wonders","og:url":BASE+route,"og:image":uri,"og:image:secure_url":uri,"og:image:type":"image/jpeg","og:image:width":"1200","og:image:height":"630","twitter:card":"summary_large_image","twitter:image":uri}
        for key,value in expected.items():require(head.tags.get(key)==[value],(route,key,head.tags.get(key)))
        for key in ("title","description"):
            v=head.tags.get("og:"+key);require(bool(v) and len(v)==1 and bool(v[0]),(route,key))
            require(head.tags.get("twitter:"+key)==v,(route,key))
        alt=head.tags.get("og:image:alt")
        require(bool(alt) and len(alt)==1 and bool(alt[0]),route)
        require(head.tags.get("twitter:image:alt")==alt,route)
        require(any(word in alt[0].lower() for word in ("illustrative","schematic","native visualizations")),route+" evidence limitation")
        if route in ("","beneath/"):
            for url in ("https://github.com/Svyable/Wonders","https://github.com/Svyable","https://svyable.github.io/LibLib/galaxy/"):
                require(head.footer.count(url)==1,(route,url,head.footer))
        if route.rstrip("/") in selected:
            ident=route.rstrip("/")
            site=next(s for s in json.loads((ROOT/"source/sites.json").read_text()) if s["id"]==ident)
            view="atlas" if site["status"]=="immersive" else "portal"
            f=[x for x in head.frames if x.get("id")=="atlas"]
            require(len(f)==1 and f[0].get("src")==f"../index.html#site={ident}&year={selected[ident]['year']}&view={view}",(route,f))
            if selected[ident].get("video"):
                require(len(head.videos)==1 and "autoplay" not in head.videos[0] and "controls" in head.videos[0],route+" no autoplay")
                require(head.videos[0].get("src")=="../assets/"+selected[ident]["video"],route)
        used_assets.add(asset)
        print("Verified initial HTML and native route:",BASE+route)
    if args.metadata_only:
        print("Preview assets NOT certified in metadata-only mode.")
        return
    for asset in used_assets:
        data=(root/"assets"/asset).read_bytes()
        require(jpeg_dimensions(data)==(1200,630),asset)
        require(len(data)<350000,asset)
        if args.live:require(fetch(BASE+"assets/"+asset,"image/jpeg")==data,asset+" public JPEG bytes")
        print("Verified JPEG 1200x630:",asset,len(data),"bytes")
    for card in selected.values():
        if card.get("video"):
            data=(root/"assets"/card["video"]).read_bytes()
            require(data[4:8]==b"ftyp" and len(data)<5_000_000,card["video"])
            if args.live:require(fetch(BASE+"assets/"+card["video"],"video/mp4")==data,"exact public video bytes")
if __name__=="__main__":main()
