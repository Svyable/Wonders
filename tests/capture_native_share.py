#!/usr/bin/env python3
"""Capture real native Wonders views; no external reconstruction or stock art."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Thread
import json
import re
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"native-share"
OUT.mkdir(parents=True,exist_ok=True)
ALLOW_THREE={
 "https://cdnjs.cloudflare.com/ajax/libs/three.js/0.160.0/three.min.js",
 "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js",
 "https://unpkg.com/three@0.160.0/build/three.min.js",
}
def restrict(route):
    # Try only the existing native Three.js sources; no satellite tiles or third-party illustration.
    if route.request.url in ALLOW_THREE:route.continue_()
    else:route.abort()
def font(size,bold=False):
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",size)
def fit(image,w,h):
    return ImageOps.contain(Image.open(BytesIO(image)).convert("RGB"),(w,h),Image.Resampling.LANCZOS)
def paste_fit(canvas,image,box):
    x,y,w,h=box; fitted=fit(image,w,h)
    canvas.paste(fitted,(x+(w-fitted.width)//2,y+(h-fitted.height)//2))
    return fitted
def card_base(title,caption):
    canvas=Image.new("RGB",(1200,630),(7,24,34));d=ImageDraw.Draw(canvas)
    d.text((24,14),title,font=font(29,True),fill=(235,194,124))
    d.text((25,52),caption,font=font(16),fill=(216,234,230))
    return canvas,d
def save_card(canvas,name):
    canvas.save(ROOT/"assets"/name,quality=90,optimize=True)
    canvas.save(OUT/name,quality=90,optimize=True)
def shot(page,name):
    data=page.screenshot()
    (OUT/name).write_bytes(data)
    return data
def label_year(legacy):
    return legacy.locator("#year").text_content()
def set_year(legacy,y):
    # Use the native visible range input, with its own public year-to-position map.
    legacy.locator("#scrub").evaluate("""(el,y)=>{
      const G=el.ownerDocument.defaultView.G;
      el.value=String(Math.round(G.yearToPos(y)*2000));
      el.dispatchEvent(new Event('input',{bubbles:true}));
    }""",y)
def frame_image(data):
    canvas=Image.new("RGB",(1200,630),(7,24,34))
    paste_fit(canvas,data,(0,0,1200,630))
    return canvas
with ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(ROOT))) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}/"
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        for width,height in [(390,700),(320,640)]:
            mobile=browser.new_page(viewport={"width":width,"height":height},device_scale_factor=1,is_mobile=True,has_touch=True,reduced_motion="reduce" if width==320 else "no-preference")
            mobile.route("https://**",restrict)
            mobile.goto(base+"giza/")
            expect(mobile.locator("#atlas")).to_be_visible()
            box=mobile.locator("#atlas").bounding_box()
            assert box and box["width"]>=width-2 and box["height"]>=height*.65,(width,box)
            m_atlas=mobile.frame_locator("#atlas")
            expect(m_atlas.locator("#archive")).to_be_visible(timeout=20000)
            expect(m_atlas.locator("#archive")).to_have_class(re.compile("compact-giza-embed"))
            m_legacy=m_atlas.frame_locator("#legacyFrame")
            expect(m_atlas.locator("#archive > .archive-bar")).not_to_be_visible()
            expect(m_legacy.locator("#scrub")).to_be_visible(timeout=30000)
            expect(m_legacy.locator("#loading")).not_to_be_visible(timeout=30000)
            expect(m_legacy.locator("#year")).to_have_text(re.compile("2,?500 BCE"))
            expect(m_legacy.locator("#mobileHud")).to_be_visible()
            expect(m_legacy.locator("#brand")).not_to_be_visible()
            expect(m_legacy.locator("#right")).not_to_be_visible()
            expect(m_legacy.locator("#navrail")).not_to_be_visible()
            assert mobile.locator("header").bounding_box()["height"]<=60
            assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            assert m_legacy.locator("#c").evaluate("(c)=>c.clientWidth>=innerWidth-2&&c.clientHeight>=innerHeight-2")
            # Sample nine interior points, not merely iframe dimensions.
            assert m_legacy.locator("body").evaluate("""()=>[.25,.5,.75].every(x=>[.3,.5,.7].every(y=>!!document.elementFromPoint(innerWidth*x,innerHeight*y)?.closest('#c,#labels')))"""),"Plateau center obscured by HUD"
            for button in ("#mobileInfo","#mobileTools","#mobileView","#btnPlay"):
                rect=m_legacy.locator(button).bounding_box()
                assert rect and rect["height"]>=44 and rect["width"]>=44,(width,button,rect)
            shot(mobile,f"giza-native-{width}.png")
            m_legacy.locator("#mobileInfo").click()
            expect(m_legacy.locator("#mobileInfo")).to_have_attribute("aria-expanded","true")
            for control in ("#btnPlaces","#btnTour","#btnChronicle","#peoplePeek","#chapText"):
                expect(m_legacy.locator(control)).to_be_visible()
            shot(mobile,f"giza-info-{width}.png")
            m_legacy.locator("#btnChronicle").click()
            expect(m_legacy.locator("#chroniclePanel")).to_be_visible()
            m_legacy.locator("#chronicleClose").click()
            m_legacy.locator("#mobileInfo").click()
            expect(m_legacy.locator("#mobileInfo")).to_have_attribute("aria-expanded","false")
            expect(m_legacy.locator("#brand")).not_to_be_visible()
            m_legacy.locator("#mobileTools").click()
            expect(m_legacy.locator("#tools")).to_be_visible()
            expect(m_legacy.locator("#btnLabels")).to_be_visible()
            expect(m_legacy.locator("#btnHelp")).to_be_visible()
            shot(mobile,f"giza-tools-{width}.png")
            m_legacy.locator("#mobileTools").click()
            expect(m_legacy.locator("#right")).not_to_be_visible()
            m_legacy.locator("#mobileView").click()
            expect(m_legacy.locator("body")).to_have_attribute("data-mode","xray")
            expect(m_legacy.locator("#mobileView")).to_have_text("Surface")
            shot(mobile,f"giza-xray-{width}.png")
            m_legacy.locator("#mobileView").click()
            expect(m_legacy.locator("body")).to_have_attribute("data-mode","surface")
            set_year(m_legacy,-2490)
            expect(m_legacy.locator("#year")).to_have_text(re.compile("2,?490 BCE"))
            set_year(m_legacy,-2500)
            expect(m_legacy.locator("#year")).to_have_text(re.compile("2,?500 BCE"))
            if width==320:
                assert mobile.locator(".route-mark").evaluate("e=>getComputedStyle(e).animationName")== "none"
            mobile.close()
        page=browser.new_page(viewport={"width":1280,"height":850},device_scale_factor=1)
        page.route("https://**",restrict)
        page.goto(base+"giza/")
        expect(page.locator("#atlas")).to_be_visible()
        atlas=page.frame_locator("#atlas")
        expect(atlas.locator("#archive")).to_be_visible(timeout=20000)
        expect(atlas.locator("#timeSlider")).to_have_value("-2500")
        legacy=atlas.frame_locator("#legacyFrame")
        expect(legacy.locator("#scrub")).to_be_visible(timeout=30000)
        expect(legacy.locator("#year")).to_have_text(re.compile("2,?500 BCE"),timeout=30000)
        expect(legacy.locator("#hawaraView")).not_to_be_visible()
        expect(legacy.locator("#c")).to_be_visible()
        expect(legacy.locator("#brand")).to_be_visible()
        expect(legacy.locator("#tools")).to_be_visible()
        expect(legacy.locator("#mobileHud")).not_to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        renderer="native 2D fallback" if legacy.locator("#offlineNote").is_visible() else "native atlas view"
        year=label_year(legacy)
        giza=shot(page,"giza-native-desktop.png")
        years=[];frames=[]
        for i,y in enumerate([-2600,-2589,-2575,-2566,-2558,-2540,-2532,-2510,-2500,-2490,2026]):
            set_year(legacy,y)
            page.wait_for_timeout(300)
            actual=label_year(legacy);years.append({"requested":y,"displayed":actual})
            data=shot(page,f"timeline-{i:02d}.png")
            frame_image(data).save(OUT/f"motion-{i:02d}.png")
            frames.append(data)
        assert len({x["displayed"] for x in years})>=6,"Actual timeline did not vary"
        # Old unextended hash still opens the planetary atlas, not the legacy modal.
        page.goto(base+"index.html#site=giza&year=-2500")
        expect(page.locator("#timeSlider")).to_have_value("-2500")
        expect(page.locator("#archive")).not_to_be_visible()
        b=browser.new_page(viewport={"width":1280,"height":850},device_scale_factor=1)
        b.route("https://**",lambda route:route.abort())
        b.goto(base+"beneath/?site=giza")
        expect(b.locator("#site")).to_have_value("giza")
        assert not b.locator("#disputed").is_checked(),"Do not render disputed structures as fact"
        b.locator("#depth").select_option("100")
        b.locator("#view").select_option("orbit")
        expect(b.locator("#orbitControls")).to_be_visible()
        diagram=b.locator("#section").screenshot()
        (OUT/"beneath-native-diagram.png").write_bytes(diagram)
        assert "NOT SCAN DATA" in b.locator("#section").text_content().upper()
        records=b.locator("#records").screenshot()
        (OUT/"beneath-native-records.png").write_bytes(records)
        beneath=shot(b,"beneath-native-desktop.png")
        for j,(depth,view) in enumerate([("40","section"),("100","orbit"),("800","orbit")]):
            b.locator("#depth").select_option(depth)
            b.locator("#view").select_option(view)
            assert not b.locator("#disputed").is_checked()
            data=shot(b,f"beneath-state-{j:02d}.png")
            frame_image(data).save(OUT/f"motion-{len(years)+j:02d}.png")
        # Home card uses the real native Timeportal renderer for each
        # historical and present-day stage. No generated stock art.
        catalog={p["id"]:p for p in json.loads((ROOT/"source/portals.json").read_text())}
        site_names={p["id"]:p["name"] for p in json.loads((ROOT/"source/sites.json").read_text())}
        home=browser.new_page(viewport={"width":1280,"height":850},device_scale_factor=1)
        home.route("https://**",lambda route:route.abort())
        home_tiles=[]
        home_receipt=[]
        for ident in ("stonehenge","petra","rome"):
            portal=catalog[ident]
            home.goto(base+f"index.html?capture_site={ident}#site={ident}&year={portal['stages'][1]['year']}&view=portal")
            expect(home.locator("#timeportal")).to_be_visible(timeout=15000)
            expect(home.locator("#tpTitle")).to_have_text(site_names[ident])
            name=home.locator("#tpTitle").text_content()
            photos=[]
            for i in (1,2):
                home.locator(f'#tpStages [data-tp-stage="{i}"]').click()
                actual=home.locator("#tpDate").text_content()
                stage=home.locator("#tpEra").text_content()
                img=home.locator("#tpCanvas").screenshot()
                (OUT/f"home-{ident}-{i}.png").write_bytes(img)
                photos.append((img,actual,portal["stages"][i]["name"]))
                home_receipt.append({"site":name,"phase":i,"displayedYear":actual,"sourceStage":portal["stages"][i]["name"],"nativeEra":stage})
            assert photos[0][1]!=photos[1][1] and photos[0][0]!=photos[1][0],ident
            home_tiles.append((name,photos))
        home.close()
        browser.close()
    server.shutdown()
# Composition uses only captured native pixels and concise evidence/route labels.
canvas,draw=card_base("Wonders: Giza","Actual Giza timeline + BENEATH research view · not a measured survey")
draw.rectangle((17,84,740,590),outline=(84,134,142),width=2)
paste_fit(canvas,giza,(22,89,713,496))
draw.rectangle((751,84,1182,590),outline=(84,134,142),width=2)
draw.text((765,94),"BENEATH",font=font(19,True),fill=(235,194,124))
paste_fit(canvas,diagram,(760,125,414,304))
paste_fit(canvas,records,(760,437,414,143))
draw.text((24,602),f"Giza {year} · {renderer}     |     Source-linked schematic underground view",font=font(15),fill=(177,203,205))
save_card(canvas,"giza-atlas-social-v3.jpg")
canvas,draw=card_base("BENEATH  /  WONDERS","Actual Giza research view · recorded depths and evidence classes, not scan geometry")
draw.rectangle((16,84,835,593),outline=(84,134,142),width=2)
paste_fit(canvas,diagram,(21,89,809,499))
draw.rectangle((846,84,1183,593),outline=(84,134,142),width=2)
paste_fit(canvas,records,(851,89,327,499))
draw.text((24,602),"Disputed interpretations remain off in this native view.",font=font(15),fill=(177,203,205))
save_card(canvas,"beneath-atlas-social-v2.jpg")
# Equal-width native model pairs, same historical/current-stage split for three sites.
canvas,draw=card_base("Wonders","Travel through time · actual native historical and present-day models")
draw.text((23,80),"THEN",font=font(16,True),fill=(235,194,124))
draw.text((23,333),"NOW",font=font(16,True),fill=(142,216,222))
for col,(name,photos) in enumerate(home_tiles):
    x=22+col*392
    for row,(img,actual,label) in enumerate(photos):
        y=105+row*253
        draw.rectangle((x,y,x+374,y+221),outline=(84,134,142),width=2)
        draw.text((x+8,y+5),name+" · "+actual,font=font(15,True),fill=(232,242,238))
        paste_fit(canvas,img,(x+6,y+29,362,162))
        draw.text((x+8,y+197),label,font=font(14),fill=(180,204,205))
draw.text((24,601),"Illustrative native Timeportals · historical and current-period modeled views, not surveys.",font=font(15),fill=(177,203,205))
save_card(canvas,"wonders-then-now-social-v1.jpg")

# Optional actual native timeline/underground montage, not simulated camera footage.
if shutil.which("ffmpeg"):
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-framerate","1","-i",str(OUT/"motion-%02d.png"),"-vf","fps=24","-an","-c:v","libx264","-preset","fast","-crf","25","-pix_fmt","yuv420p","-movflags","+faststart","-y",str(OUT/"giza-native-timeline.mp4")],check=True)
(OUT/"capture-receipt.json").write_text(json.dumps({"renderer":renderer,"initialYear":year,"timeline":years,"beneath":{"site":"giza","view":"orbit","disputed":False},"homeComparisons":home_receipt,"images":["wonders-then-now-social-v1.jpg","giza-atlas-social-v3.jpg","beneath-atlas-social-v2.jpg"],"interpretation":"Actual native interface captures; not a survey or independent archaeological proof."},indent=2)+"\n")
print("Native captures, actual time transitions, and 320/390 route sizing PASS:",renderer)
