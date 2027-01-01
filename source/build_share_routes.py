#!/usr/bin/env python3
"""Generate selected stable site URLs from the canonical atlas and card registry."""
import html
import json
import re
from pathlib import Path
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"source"
def read(name):
    return json.loads((SRC/name).read_text(encoding="utf-8"))
def routes():
    config=read("share_routes.json")
    assert config["schemaVersion"]==1
    base=config["baseURL"]
    assert base=="https://svyable.github.io/Wonders/"
    sites={s["id"]:s for s in read("sites.json")}
    seen=set()
    for card in config["sites"]:
        ident=card["id"]
        assert re.fullmatch(r"[a-z0-9_-]+",ident) and ident in sites and ident not in seen
        seen.add(ident)
        assert isinstance(card["year"],int) and -10000<=card["year"]<=2026
        for key,suffix in [("image",".jpg"),("video",".mp4")]:
            if key not in card:
                assert key=="video"
                continue
            asset=card[key]
            assert re.fullmatch(r"[a-z0-9_-]+\.(jpg|mp4)",asset) and asset.endswith(suffix)
            # Byte existence is enforced by the Pages allowlist and final asset gate.
        for key in ("title","description","alt"):
            assert isinstance(card[key],str) and card[key].strip()
        site=sites[ident]
        view="atlas" if site["status"]=="immersive" else "portal"
        if view=="portal":assert ident in {p["id"] for p in read("portals.json")}
        fragment=urlencode({"site":ident,"year":card["year"],"view":view})
        yield base,site,card,"../index.html#"+fragment
def render(base,site,card,entry):
    e=lambda s:html.escape(s,quote=True)
    url=base+site["id"]+"/"
    image=base+"assets/"+card["image"]
    fields=[("property","og:type","website"),("property","og:site_name","Wonders"),("property","og:title",card["title"]),("property","og:description",card["description"]),("property","og:url",url),("property","og:image",image),("property","og:image:secure_url",image),("property","og:image:type","image/jpeg"),("property","og:image:width","1200"),("property","og:image:height","630"),("property","og:image:alt",card["alt"]),("name","twitter:card","summary_large_image"),("name","twitter:title",card["title"]),("name","twitter:description",card["description"]),("name","twitter:image",image),("name","twitter:image:alt",card["alt"])]
    tags="\n".join(f'<meta {a}="{k}" content="{e(v)}">' for a,k,v in fields)
    cinema=""
    script=""
    if card.get("video"):
        cinema=f'<details id="cinema"><summary>Cinematic view</summary><div class="cinema-panel"><p>Illustrative aerial artwork · silent camera-like movement over a still image · not a measured reconstruction.</p><video id="cinematicVideo" controls playsinline preload="none" poster="../assets/{e(card["image"])}" src="../assets/{e(card["video"])}" aria-label="Silent illustrative cinematic view"></video></div></details>'
        script='<script>const c=document.getElementById("cinema"),v=document.getElementById("cinematicVideo");c.addEventListener("toggle",()=>{if(!c.open)v.pause()});</script>'
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(card['title'])}</title><meta name="description" content="{e(card['description'])}">
{tags}
<style>
:root{{color-scheme:dark;background:#04131a;color:#e7eee7;font:14px/1.45 system-ui,sans-serif}}*{{box-sizing:border-box}}html,body{{margin:0;width:100%;height:100%;overflow:hidden}}body{{display:grid;grid-template-rows:auto minmax(0,1fr);height:100dvh}}header{{position:relative;z-index:2;display:flex;flex-wrap:wrap;align-items:center;gap:.45rem 1rem;padding:.55rem clamp(10px,3vw,28px);background:#10252e;border-bottom:1px solid #38535a}}header strong{{color:#e9bc72;font:600 1.1rem Georgia,serif}}header strong{{display:flex;align-items:center;gap:7px}}.route-mark{{flex:none;width:34px;height:30px;transform-origin:center;animation:route-mark-reveal 2.6s ease-out both}}.route-mark .ridge{{stroke-dasharray:1;stroke-dashoffset:0;animation:route-ridge-reveal 2.1s ease-out both}}@keyframes route-mark-reveal{{0%{{transform:translateY(2px);opacity:.65}}100%{{transform:translateY(0);opacity:1}}}}@keyframes route-ridge-reveal{{0%{{stroke-dashoffset:1}}100%{{stroke-dashoffset:0}}}}@media(prefers-reduced-motion:reduce){{.route-mark,.route-mark .ridge{{animation:none!important}}}}header a,summary{{color:#91d9e0;text-decoration:underline;text-underline-offset:.18em;cursor:pointer}}header a:focus-visible,summary:focus-visible,video:focus-visible{{outline:2px solid #e9bc72;outline-offset:3px}}.spacer{{flex:1}}iframe{{display:block;width:100%;height:100%;min-width:0;min-height:0;border:0;background:#04131a}}details{{position:relative}}.cinema-panel{{position:absolute;right:0;top:calc(100% + .5rem);width:min(550px,calc(100vw - 28px));background:#0b2631;border:1px solid #648b91;padding:12px;border-radius:12px;box-shadow:0 20px 55px #000a}}.cinema-panel p{{margin:0 0 9px;color:#c3d7d7;font-size:.85rem}}video{{display:block;width:100%;height:auto}}@media(max-width:760px){{header{{flex-wrap:nowrap;justify-content:space-between;gap:8px;padding:4px 10px;min-height:44px}}header strong{{font-size:1rem;white-space:nowrap}}.route-mark{{width:30px;height:27px}}.spacer,.full-atlas-link{{display:none}}header>a{{display:inline-flex;align-items:center;min-height:44px;white-space:nowrap}}details{{position:static}}.cinema-panel{{right:12px;top:100%}}}}noscript{{position:absolute;bottom:0;background:#10252e;padding:12px;z-index:3}}noscript a{{color:#91d9e0}}
</style></head><body>
<header aria-label="Site navigation"><strong><svg class="route-mark" viewBox="0 0 36 32" width="34" height="30" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M2 27L17 4 33 27H2Z" fill="#e9bc7215"/><path class="ridge" pathLength="1" d="M17 4v23M2 27l15-9 16 9M24 17l7-9 4 19"/><path d="M5 30h26" stroke="#91d9e0" stroke-opacity=".65"/></svg> {e(card['title'])}</strong><a href="../">Earth atlas</a><span class="spacer"></span>{cinema}<a class="full-atlas-link" href="{e(entry)}">Open full atlas ↗</a></header>
<iframe id="atlas" title="{e(site['name'])} interactive historical atlas" src="{e(entry)}" allow="fullscreen"></iframe>
<noscript>{e(site['name'])} requires JavaScript for the interactive atlas. <a href="{e(entry)}">Open the full atlas</a>.</noscript>{script}
</body></html>
"""
def main():
    for base,site,card,entry in routes():
        destination=ROOT/site["id"]/"index.html"
        destination.parent.mkdir(exist_ok=True)
        destination.write_text(render(base,site,card,entry),encoding="utf-8")
        print(destination)
if __name__=="__main__":
    main()
