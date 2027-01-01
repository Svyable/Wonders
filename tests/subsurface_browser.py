"""Exercise the generated BENEATH page offline, desktop and mobile."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(1440,900),(390,844)]:
        page=browser.new_page(viewport={"width":width,"height":height},accept_downloads=True)
        errors=[]
        page.on("pageerror",lambda err: errors.append(str(err)))
        page.route("https://*",lambda route:route.abort())
        page.goto((ROOT/"beneath/index.html").as_uri())
        assert page.locator("#records button").count()==7
        assert not page.locator("#disputed").is_checked()
        assert page.locator("#section [data-id='khafre-shafts']").count()==0
        page.select_option("#depth","800")
        page.select_option("#view","orbit")
        assert page.locator("#orbitControls").is_visible()
        page.check("#disputed")
        assert page.locator("#warning").is_visible()
        assert page.locator("#section [data-id='khafre-shafts']").count()==1
        def slider(id,value):
            page.locator("#"+id).evaluate("(e,v)=>{e.value=String(v);e.dispatchEvent(new Event('input',{bubbles:true}))}",value)
        slider("near",100)
        slider("far",200)
        assert page.locator("#nearOut").inner_text()=="100 m"
        assert page.locator("#farOut").inner_text()=="200 m"
        assert page.locator("#section [data-id='osiris']").count()==0
        assert page.locator("#section [data-id='khafre-shafts']").count()==1
        before=page.locator("#section [data-id='khafre-shafts']").inner_html()
        slider("az",-60)
        assert page.locator("#section [data-id='khafre-shafts']").inner_html()!=before
        with page.expect_download() as download:
            page.click("#export")
        assert download.value.suggested_filename.endswith(".svg")
        page.click("#descend")
        page.wait_for_timeout(250)
        assert int(page.locator("#near").input_value())>0
        page.click("#descend")
        page.select_option("#view","matrix")
        assert page.locator("#matrixPanel").is_visible()
        assert page.locator("#matrix tbody tr").count()==10
        assert page.locator("#export").is_disabled()
        page.select_option("#method","Muon radiography")
        assert page.locator("#matrix tbody tr").count()==2
        page.select_option("#method","")
        slider("year",2017)
        assert page.locator("#matrix tbody tr").count()==2
        assert page.locator("#warning").is_visible()
        slider("year",2026)
        page.select_option("#site","hawara")
        assert page.locator("#matrix tbody tr").count()==1
        page.select_option("#view","orbit")
        assert "No local-depth geometry" in page.locator("#section").text_content()
        assert not page.locator("#warning").is_visible()
        assert not errors,(width,errors)
        page.select_option("#site","giza")
        page.select_option("#view","map")
        assert page.locator("#section [data-zone]").count()==3
        page.select_option("#view","geology")
        assert page.locator("#geologyPanel").is_visible()
        assert page.locator("#geologyPanel .geo-bar").count()==3
        slider("year",2017)
        assert "published in 2019" in page.locator("#geologyPanel").inner_text()
        slider("year",2026)
        page.select_option("#view","measurements")
        assert page.locator("#section [data-team]").count()==2
        page.uncheck("#cea")
        assert page.locator("#section [data-team]").count()==1
        slider("year",2017)
        assert page.locator("#section [data-team]").count()==0
        slider("year",2026)
        page.select_option("#view","datasets")
        assert page.locator("#datasetPanel .geo-row").count()==6
        page.uncheck("#disputed")
        assert page.locator("#datasetPanel .geo-row").count()==5
        page.select_option("#site","teotihuacan")
        page.select_option("#view","matrix")
        assert page.locator("#matrix tbody tr").count()==2
        page.select_option("#view","map")
        assert page.locator("#section [data-zone]").count()==0
        page.select_option("#view","world")
        assert page.locator("#worldPanel [data-site-jump]").count()==29
        page.locator("[data-site-jump='saqqara']").click()
        assert page.locator("#site").input_value()=="saqqara"
        assert page.locator("#records button").count()==3
        page.select_option("#site","derinkuyu")
        page.select_option("#depth","100")
        assert page.locator("#section [data-id='derinkuyu-city']").count()==1
        assert "° E" in page.locator("#anchor").inner_text()
        page.select_option("#site","chichen")
        assert "° W" in page.locator("#anchor").inner_text()
        assert page.locator("#records button").count()==3
        page.select_option("#site","kaymakli")
        page.select_option("#view","architecture")
        assert page.locator("#architecturePanel [data-node]").count()==8
        page.select_option("#site","hypogeum")
        assert page.locator("#architecturePanel [data-node]").count()==3
        page.select_option("#site","dahshur")
        assert page.locator("#architecturePanel [data-model]").count()==2
        page.select_option("#site","ellora")
        assert page.locator("#architecturePanel [data-node]").count()==34
        page.select_option("#site","qin")
        assert page.locator("#architecturePanel [data-model]").count()==0
        assert page.locator("#records button").count()==3
        slider("year",1985)
        assert page.locator("#records button").count()==1
        assert "Soil mercury" in page.locator("#records").inner_text()
        slider("year",2026)
        page.select_option("#site","wieliczka")
        page.select_option("#view","architecture")
        assert page.locator("#architecturePanel [data-node]").count()==9
        page.select_option("#view","compare")
        assert page.locator("#comparisonPanel [data-metric='wieliczka-levels']").count()==2
        assert page.locator("#comparisonPanel [data-metric='khafre-shafts']").count()==0
        page.check("#disputed")
        assert page.locator("#comparisonPanel [data-metric='khafre-shafts']").count()==1
        page.uncheck("#disputed")
        page.locator("#comparisonPanel [data-metric='newgrange-passage'] button").click()
        assert page.locator("#site").input_value()=="newgrange"
        page.select_option("#site","abusir")
        page.select_option("#view","datasets")
        assert page.locator("#datasetPanel .geo-row").count()==1
        page.select_option("#view","library")
        assert page.locator("#libraryResults [data-library-record]").count()==62
        page.locator("#librarySearch").fill("Wieliczka")
        assert page.locator("#libraryResults [data-library-record]").count()==2
        with page.expect_download() as download:
            page.click("#libraryJson")
        import json
        payload=json.loads(download.value.path().read_text())
        assert len(payload["features"])==2 and len(payload["sites"])==1
        assert payload["sites"][0]["id"]=="wieliczka"
        with page.expect_download() as download:
            page.click("#libraryCsv")
        import csv
        with download.value.path().open(encoding="utf-8-sig",newline="") as f:
            assert len(list(csv.DictReader(f)))==2
        page.locator("#librarySearch").fill("Khafre shaft")
        assert page.locator("#libraryResults [data-library-record='khafre-shafts']").count()==0
        page.check("#disputed")
        assert page.locator("#warning").is_visible()
        assert page.locator("#libraryResults [data-library-record='khafre-shafts']").count()==1
        page.uncheck("#disputed")
        page.locator("#librarySearch").fill("nonexistent-query-zzz")
        assert page.locator("#libraryJson").is_disabled()
        page.locator("#librarySearch").fill("Newgrange passage")
        page.locator("#libraryResults [data-library-record='newgrange-passage'] button").click()
        assert page.locator("#site").input_value()=="newgrange"
        assert page.locator("#view").input_value()=="section"
        page.select_option("#view","archives")
        assert page.locator("#archivePanel [data-archive]").count()==3
        assert page.locator("#archivePanel [data-electrode]").count()==144
        with page.expect_download() as download:
            page.click("#electrodeCsv")
        with download.value.path().open() as f:
            assert len(list(csv.DictReader(f)))==48
        slider("year",2017)
        assert page.locator("#archivePanel [data-archive]").count()==0
        slider("year",2026)
        page.select_option("#view","grid")
        assert not page.locator("#gridCanvas").is_visible()
        page.click("#gridDemo")
        assert page.locator("#gridCanvas").is_visible()
        assert "SYNTHETIC" in page.locator("#gridMeta").inner_text()
        before=page.locator("#gridCanvas").evaluate("(c)=>c.toDataURL()")
        page.select_option("#gridAxis","0")
        slider("gridIndex",2)
        assert page.locator("#gridCanvas").evaluate("(c)=>c.toDataURL()")!=before
        page.locator("#gridFile").set_input_files({"name":"bad.json","mimeType":"application/json","buffer":b"{}"})
        from playwright.sync_api import expect
        expect(page.locator("#gridStatus")).to_contain_text("Rejected")
        assert page.locator("#gridCanvas").is_visible()
        with page.expect_download() as download:
            page.click("#gridPng")
        assert download.value.suggested_filename.endswith(".png")
        with page.expect_download() as download:
            page.click("#gridExample")
        sample=json.loads(download.value.path().read_text())
        assert sample["kind"]=="synthetic"
        sample["title"]="Browser test fixture"
        page.locator("#gridFile").set_input_files({"name":"sample.json","mimeType":"application/json","buffer":json.dumps(sample).encode()})
        expect(page.locator("#gridMeta")).to_contain_text("Browser test fixture")
        page.select_option("#gridLayout","linked")
        assert page.locator("#linkedVolume").is_visible()
        assert not page.locator("#gridCanvas").is_visible()
        assert page.locator("#volumeSliders input").count()==3
        before=page.locator("#volumeZ").evaluate("(c)=>c.toDataURL()")
        slider("volumeCursor2",0)
        assert page.locator("#volumeZ").evaluate("(c)=>c.toDataURL()")!=before
        assert "Z depth 0.00000 m" in page.locator("#volumeProbe").inner_text()
        page.select_option("#volumeProfileAxis","0")
        with page.expect_download() as download:
            page.click("#volumeProfileCsv")
        with download.value.path().open() as f:
            assert len(list(csv.DictReader(f)))==32
        with page.expect_download() as download:
            page.click("#volumeExport")
        assert download.value.suggested_filename=="beneath-linked-synthetic.png"
        page.click("#volumeReset")
        assert page.locator("#volumeCursor2").input_value()=="7"
        page.select_option("#gridLayout","threshold")
        assert page.locator("#thresholdCanvas").is_visible()
        assert not page.locator("#linkedVolume").is_visible()
        before=page.locator("#thresholdCanvas").evaluate("(c)=>c.toDataURL()")
        slider("thresholdAz",-70)
        assert page.locator("#thresholdCanvas").evaluate("(c)=>c.toDataURL()")!=before
        slider("thresholdValue",0)
        expect(page.locator("#thresholdStats")).to_contain_text("deterministic display subset")
        slider("thresholdValue",500)
        page.select_option("#thresholdMode","faces")
        slider("thresholdLo",3)
        slider("thresholdHi",7)
        with page.expect_download() as download:
            page.click("#thresholdJson")
        analysis=json.loads(download.value.path().read_text())
        assert analysis["metadata"]["kind"]=="synthetic"
        assert "values" not in analysis["metadata"]
        assert analysis["analysis"]["lo"]==3 and analysis["analysis"]["hi"]==7
        assert analysis["analysis"]["mode"]=="faces"
        assert analysis["analysis"]["rendered"]<=5000
        assert analysis["analysis"]["matched"]<=analysis["analysis"]["valid"]
        with page.expect_download() as download:
            page.click("#thresholdPng")
        assert download.value.suggested_filename=="beneath-threshold-synthetic.png"
        page.click("#gridClear")
        assert not page.locator("#thresholdPanel").is_visible()
        assert not page.locator("#gridCanvas").is_visible()
        assert not page.locator("#linkedVolume").is_visible()
        assert not errors,(width,errors)
        page.close()
        print(width,"BENEATH browser interactions passed")

    # Separate new direct-entry tests at small phone, phone and desktop widths.
    for width,height in [(320,740),(390,844),(1280,900)]:
        page=browser.new_page(viewport={"width":width,"height":height})
        errors=[]
        page.on("pageerror",lambda err: errors.append(str(err)))
        page.route("https://*",lambda route:route.abort())
        url=(ROOT/"beneath/index.html").as_uri()
        page.goto(url+"?feature=bigvoid")
        assert page.locator("#site").input_value()=="giza"
        assert page.locator("#view").input_value()=="bigvoid"
        assert page.locator("#bigVoidPanel").is_visible()
        assert page.locator("#records button[aria-pressed=true]").inner_text().startswith("ScanPyramids Big Void")
        assert page.locator("#bigVoidSvg [data-detector]").count()==3
        assert page.locator("#bigVoidSvg [data-hypothesis='signal'] rect").count()==0
        page.check("input[name='bigVoidGeometry'][value='horizontal']")
        assert page.locator("#bigVoidSvg [data-hypothesis='horizontal'] rect").count()==1
        page.check("input[name='bigVoidGeometry'][value='inclined']")
        assert page.locator("#bigVoidSvg [data-hypothesis='inclined'] rect").get_attribute("transform")
        page.check("input[name='bigVoidGeometry'][value='multiple']")
        assert page.locator("#bigVoidSvg [data-hypothesis='multiple'] rect").count()==3
        page.uncheck("#bigVoid-cea")
        assert page.locator("#bigVoidSvg [data-detector]").count()==2
        assert "evidence is unchanged" in page.locator("#bigVoidDetectorReadout").inner_text()
        assert "not vertical altitude" in page.locator("#bigVoidPanel").inner_text()
        assert "2026" in page.locator("#bigVoidPanel").inner_text()
        assert page.locator("#bigVoidPanel a.bv-action").get_attribute("href").endswith("?site=giza&feature=bigvoid&view=bigvoid")
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),width
        page.select_option("#eraMode","ancient")
        assert page.locator("#eraOut").inner_text()=="c. 2000 BCE"
        assert page.locator("#records button").count()==3
        assert "North Face Corridor" in page.locator("#records").inner_text()
        assert "Osiris Shaft" in page.locator("#records").inner_text()
        assert "construction-era inference" in page.locator("#bigVoidPanel").inner_text().lower()
        def set_year(value):
            page.locator("#year").evaluate("(e,v)=>{e.value=String(v);e.dispatchEvent(new Event('input',{bubbles:true}))}",value)
        set_year(2016)
        assert "unavailable" in page.locator("#bigVoidPanel").inner_text()
        assert page.locator("#records button").count()==1
        set_year(2026)
        page.select_option("#view","section")
        page.locator("#records button").filter(has_text="Osiris Shaft").click()
        assert "modern surveyed depth" in page.locator("#detail").inner_text()
        assert page.locator("#section [data-id='osiris']").count()==0
        page.check("#disputed")
        assert page.locator("#warning").is_visible()
        assert page.locator("#records button").count()==3
        page.check("#eraScenario")
        assert page.locator("#records button").count()==6
        page.select_option("#view","sar")
        assert page.locator("#sarPanel").is_visible()
        assert "Space-based geoarchaeology" in page.locator("#sarPanel").inner_text()
        assert "no independently established underground geometry" in page.locator("#sarPanel").inner_text()
        assert not page.locator("#sarBlueprintToggle").is_checked()
        assert page.locator("#sarBlueprint [data-claim-shaft]").count()==0
        page.check("#sarBlueprintToggle")
        assert page.locator("#sarBlueprint [data-claim-shaft]").count()==8
        assert "648 m" in page.locator("#sarBlueprint").inner_text()
        assert "Age not determined" in page.locator("#sarBlueprint").inner_text()
        assert page.locator("#warning").is_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),width
        page.uncheck("#eraScenario")
        assert page.locator("#sarBlueprint").count()==0
        page.goto(url+"?site=hawara&feature=bigvoid")
        assert page.locator("#site").input_value()=="hawara"
        assert page.locator("#view").input_value()=="section"
        assert not errors,(width,errors)
        page.close()
        print(width,"Big Void, dual clocks and disputed SAR blueprint passed")
    browser.close()
