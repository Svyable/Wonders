"""Exercise the embedded BENEATH application from WonderTime, offline."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(1440,900),(390,844)]:
        page=browser.new_page(viewport={"width":width,"height":height})
        errors=[]
        page.on("pageerror",lambda error:errors.append(str(error)))
        page.route("https://*",lambda route:route.abort())
        page.goto((ROOT/"index.html").as_uri())
        # Search is the mobile-friendly entry point.
        page.locator("#query").fill("underground Hawara")
        page.locator("#query").press("Enter")
        expect(page.locator("#beneathArchive")).to_be_visible()
        frame=page.frame_locator("#beneathFrame")
        expect(frame.locator("#site")).to_have_value("hawara")
        assert not frame.locator("#disputed").is_checked()
        page.locator("#closeBeneath").click()
        expect(page.locator("#beneathArchive")).not_to_be_visible()
        page.locator("#query").fill("beneath Giza")
        page.locator("#query").press("Enter")
        expect(frame.locator("#site")).to_have_value("giza")
        frame.locator("#view").select_option("map")
        expect(frame.locator("#section [data-zone]")).to_have_count(3)
        page.locator("#closeBeneath").click()
        expect(page.locator("#beneathArchive")).not_to_be_visible()
        for query,site,records in [("underground Djoser","saqqara",3),("underground Cappadocia","derinkuyu",2),("beneath Chichén Itzá","chichen",3),("underground Durrington","stonehenge",2),("underground Kaymaklı","kaymakli",2),("underground Hal Saflieni","hypogeum",2),("beneath Qin Shi Huang","qin",3),("underground Ellora","ellora",2),("underground Newgrange","newgrange",2),("underground Wieliczka","wieliczka",2),("underground Sahure","abusir",2),("underground Siloam","jerusalem",2)]:
            page.locator("#query").fill(query)
            page.locator("#query").press("Enter")
            expect(frame.locator("#site")).to_have_value(site)
            expect(frame.locator("#records button")).to_have_count(records)
            page.locator("#closeBeneath").click()
            expect(page.locator("#beneathArchive")).not_to_be_visible()
        assert not errors,errors
        page.locator("#query").fill("beneath Giza")
        page.locator("#query").press("Enter")
        expect(frame.locator("#site")).to_have_value("giza")
        frame.locator("#view").select_option("grid")
        frame.locator("#gridDemo").click()
        expect(frame.locator("#gridCanvas")).to_be_visible()
        expect(frame.locator("#gridMeta")).to_contain_text("SYNTHETIC")
        frame.locator("#gridLayout").select_option("linked")
        expect(frame.locator("#volumeOverview")).to_be_visible()
        expect(frame.locator("#volumeSliders input")).to_have_count(3)
        frame.locator("#gridLayout").select_option("threshold")
        expect(frame.locator("#thresholdCanvas")).to_be_visible()
        expect(frame.locator("#thresholdStats")).to_contain_text("matching")
        page.locator("#closeBeneath").click()
        page.close()
        print(width,"WonderTime / BENEATH integration PASS")
    browser.close()
