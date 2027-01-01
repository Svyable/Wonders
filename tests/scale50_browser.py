"""Exercise the actual Wonders route, filters, clocks, and native scene renderings."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json,re
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
SITES=json.loads((ROOT/'source/sites.json').read_text())
PORTALS=json.loads((ROOT/'source/portals.json').read_text())
HISTORY=json.loads((ROOT/'source/chronology.json').read_text())
site_map={s['id']:s for s in SITES}
MATERIALS=json.loads((ROOT/'source/materials.json').read_text())
material_map={r['id']:r for r in MATERIALS['records']}
RELEASE=json.loads((ROOT/'source/atlas_release.json').read_text())
assert MATERIALS['coverageState']=='complete' and set(material_map)==set(site_map)
assert len(SITES)==RELEASE['siteCount'] and len(PORTALS)==RELEASE['portalCount'] and len(HISTORY)==RELEASE['chronologyEntryCount']
def root_page(browser,base,w,h):
    p=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce' if w==320 else 'no-preference')
    p.route('https://**',lambda r:r.abort())
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(base)
    return p,errors
def open_catalog(page):
    # Header "All places" is visible at every supported width.
    page.locator('header .nav button[data-nav="places"]').click()
    expect(page.locator('#catalogCards')).to_be_visible()
def canvas_digest(page):
    return page.locator('#tpCanvas').evaluate("""c=>{const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let h=2166136261;for(let j=0;j<d.length;j+=103){h=Math.imul(h^d[j],16777619)}return h>>>0}""")
with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT))) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/'
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        for w,h in [(320,640),(390,700),(1280,850)]:
            page,errors=root_page(browser,base,w,h)
            expect(page.locator('.marker')).to_have_count(len(SITES)+1)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),w
            open_catalog(page)
            expect(page.locator('.catalog-card')).to_have_count(len(SITES))
            expect(page.locator('#catalogCount')).to_contain_text(f'{len(SITES)} of {len(SITES)} places')
            page.locator('#catalogExperience').select_option('portal')
            expect(page.locator('.catalog-card')).to_have_count(len(PORTALS))
            page.locator('#catalogRegion').select_option('Africa')
            n=sum(s['region']=='Africa' and s['status']=='preview' for s in SITES)
            expect(page.locator('.catalog-card')).to_have_count(n)
            page.locator('#catalogEvidence').select_option('published-survey')
            page.locator('#catalogQuery').fill('Sahure')
            expect(page.locator('.catalog-card')).to_have_count(1)
            page.locator('.catalog-card[data-id="sahure"]').click()
            expect(page.locator('#sheetTitle')).to_have_text(site_map['sahure']['name'])
            expect(page.locator('.evidence-context')).to_contain_text('Documented method or measurement context')
            expect(page.locator('.evidence-context')).to_contain_text('not a registered or imported survey')
            expect(page.locator('.evidence-context')).to_contain_text('Historical age versus modern report')
            page.locator('[data-action="portal"][data-id="sahure"]').click()
            expect(page.locator('#tpTitle')).to_have_text(site_map['sahure']['name'])
            expect(page.locator('#tpCanvas')).to_be_visible()
            expect(page.locator('#tpClockClass')).to_contain_text('Research or discovery date')
            expect(page.locator('#tpClockBadge')).to_have_text('SCHEMATIC · RESEARCH DATE')
            for i,clock in [(0,'Historical occupation'),(1,'Research or discovery date'),(2,'Research or discovery date')]:
                page.locator(f'[data-tp-stage="{i}"]').click()
                expect(page.locator('#tpClockClass')).to_contain_text(clock)
                assert page.locator('#tpStageSources a').count()>=1
            assert 'view=portal' in page.url
            page.locator('#tpClose').click()
            page.locator('#chronicleOpen').click()
            expect(page.locator('#eventCount')).to_contain_text(f'48 of {len(HISTORY)}')
            page.locator('#eventMore').click()
            expect(page.locator('#eventCount')).to_contain_text(f'96 of {len(HISTORY)}')
            page.locator('#eventSite').select_option('sahure')
            expect(page.locator('#eventCards .event-row')).to_have_count(3)
            page.locator('#eventCards .event-row').first.locator('button').click()
            expect(page.locator('#tpTitle')).to_have_text(site_map['sahure']['name'])
            expect(page.locator('#tpClockClass')).to_contain_text('Historical occupation')
            page.locator('#tpClose').click()
            page.goto(base+'?deep_link=1#site=sahure&year=2026&view=portal')
            expect(page.locator('#tpTitle')).to_have_text(site_map['sahure']['name'])
            expect(page.locator('#tpDate')).to_have_text('2026 CE')
            # These share URLs differ by fragment only: exercise same-document navigation.
            page.evaluate("window.__wondersHashNavigationProbe = 'same-document'")
            page.locator('#tpClose').click()
            page.goto(base+'?deep_link=1#site=kakadu&year=-48000&view=portal')
            assert page.evaluate("window.__wondersHashNavigationProbe") == 'same-document'
            expect(page.locator('#tpTitle')).to_have_text(site_map['kakadu']['name'])
            expect(page.locator('#tpDate')).to_have_text('c. 48,000 BCE')
            expect(page.locator('#tpClockClass')).to_contain_text('Historical occupation')
            page.locator('#tpClose').click()
            expect(page.locator('#timeSlider')).to_have_value('-48000')
            # Fresh document navigation must deliver the same deep-time anchor as well.
            page.goto(base+'?deep_link=2#site=kakadu&year=-48000&view=portal')
            expect(page.locator('#tpTitle')).to_have_text(site_map['kakadu']['name'])
            expect(page.locator('#tpDate')).to_have_text('c. 48,000 BCE')
            page.locator('#tpClose').click()
            expect(page.locator('#timeSlider')).to_have_value('-48000')
            # Site sheet and portal share the same evidence drawer; native controls remain intact.
            open_catalog(page)
            test_id='stonehenge'
            page.locator(f'.catalog-card[data-id="{test_id}"]').click()
            sheet=page.locator('#sheetBody .materials-panel')
            expect(sheet).to_be_visible()
            assert not sheet.evaluate('node=>node.open')
            sheet.locator('summary').focus()
            page.keyboard.press('Space')
            assert sheet.evaluate('node=>node.open')
            record=material_map[test_id]
            expect(sheet.locator('.material-claim')).to_have_count(4)
            for locality in ['West Woods','Carn Goedog','Craig Rhos-y-felin','Orcadian Basin']:
                expect(sheet).to_contain_text(locality)
            expect(sheet).to_contain_text('exact quarry unresolved')
            expect(sheet).to_contain_text('Proposed or inferred movement (not a verified route)')
            assert sheet.locator('a[href^="https://"]').count()>=4
            page.keyboard.press('Space')
            assert not sheet.evaluate('node=>node.open')
            page.locator(f'[data-action="portal"][data-id="{test_id}"]').click()
            portal=page.locator('#tpMaterials .materials-panel')
            expect(portal).to_be_visible()
            assert not portal.evaluate('node=>node.open')
            portal.locator('summary').click()
            assert portal.evaluate('node=>node.open')
            expect(portal.locator('.material-claim')).to_have_count(len(record['claims']))
            expect(portal).to_contain_text('Orcadian Basin')
            expect(portal).to_contain_text('Proposed or inferred movement (not a verified route)')
            portal.locator('summary').click()
            assert not portal.evaluate('node=>node.open')
            expect(page.locator('#tpCanvas')).to_be_visible()
            expect(page.locator('#tpRange')).to_be_visible()
            page.locator('#tpClose').click()
            for ident in ('giza','hawara'):
                open_catalog(page)
                page.locator(f'.catalog-card[data-id="{ident}"]').click()
                deep=page.locator('#sheetBody .materials-panel')
                assert not deep.evaluate('node=>node.open')
                expect(deep.locator('.material-claim')).to_have_count(len(material_map[ident]['claims']))
                page.locator('#closeSheet').click()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),w
            assert not errors,errors
            page.close()
            print(f'{w}px actual atlas catalog/clock/deep-link/material controls PASS',flush=True)
        page,errors=root_page(browser,base,1280,850)
        for portal in PORTALS:
            ident=portal['id']
            open_catalog(page)
            page.locator(f'.catalog-card[data-id="{ident}"]').click()
            page.locator(f'[data-action="portal"][data-id="{ident}"]').click()
            expect(page.locator('#tpTitle')).to_have_text(site_map[ident]['name'])
            expect(page.locator('#tpCanvas')).to_be_visible()
            evidence=page.locator('#tpMaterials .materials-panel')
            assert not evidence.evaluate('node=>node.open')
            expect(evidence.locator('.material-claim')).to_have_count(len(material_map[ident]['claims']))
            assert evidence.locator('a[href^="https://"]').count()>=1
            if 'scene' in portal:
                hashes=[]
                for i in range(3):
                    page.locator(f'[data-tp-stage="{i}"]').click()
                    expect(page.locator('#tpEra')).to_have_text(portal['stages'][i]['name'])
                    hashes.append(canvas_digest(page))
                assert len(set(hashes))==3,(ident,hashes)
            else:canvas_digest(page)
            page.locator('#tpClose').click()
        assert not errors,errors
        page.close();browser.close()
        print(f'{len(PORTALS)} native Timeportal entry points, {sum("scene" in p for p in PORTALS)} sets of 3 distinct rendered phases PASS',flush=True)
    server.shutdown()
