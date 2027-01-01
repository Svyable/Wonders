# Wonders — The World Is a Time Machine

**Release:** 100-site atlas · January 2027 · **Format:** one portable HTML application with an editable source package.

Wonders is now a 100-site planetary atlas: **two preserved deep site atlases (Giza and Hawara)** and **98 interactive, evidence-labelled Timeportals**. A Timeportal is a real-time orbitable *3D-style conceptual diorama* with a three-stage temporal progression and an evidence-labelled civilization HUD. It is not a laser scan, measured reconstruction, photogrammetry model or archaeological ground truth.

## Run

Open `index.html` in an up-to-date browser. The globe, local natural-language destination guide and the new Timeportals work **without external scripts or an API key**. For the original Giza deep atlas, browser-native gzip decompression is required, and its original online Three.js renderer still needs an internet connection; an existing 2D fallback is retained.

## Explore

1. Spin the Earth or type a destination, such as “take me to Stonehenge,” “take me to Petra,” or “take me to Machu Picchu.”
2. Tap the location and **Enter 4D Timeportal**, or use the Timeportal quick jump in the right-hand rail. For an explicit “take me to...” search, the Timeportal opens directly.
3. **Drag** the model to orbit, scroll or use **+/−** to zoom, **Reset view**, **PNG** to export the current rendering, or **Play history** to move through three interpretive phases. Buttons let you jump between phases. Mobile supports dragging and pinch zoom.
4. Select **Earth** to return to the globe. Choosing a stage also updates the global year when you return.

## Experiences

- **22 original locations with distinct scene compositions:** Göbekli Tepe, Stonehenge, Petra, Machu Picchu, Angkor, Chichén Itzá, Teotihuacan, Borobudur, Rapa Nui, Nan Madol, Tikal, Great Zimbabwe, Pompeii, the Colosseum, the Great Wall, Taj Mahal, Abu Simbel, Sigiriya, Mohenjo-daro, Lalibela, Persepolis and Sacsayhuamán/Cusco.
- **50 additional locations:** 13 Americas, 12 Europe, 10 Africa, 10 Asia, 5 Oceania. Each includes three source-linked lenses and an original schematic scene. Deep-time lenses extend the global chronology to 50,000 BCE; no new historical precision is implied. Published survey context (including Sarmizegetusa, Ephesus and Budj Bim) is linked only, not imported. Carthage amphitheatre LiDAR is linked with its noncommercial share-alike terms; Palmyra scan remains embargoed and was not acquired. Sensitive living heritage is landscape-scale only.
- **26 locations retained from the 50-site release, each with an individually authored scene:** Sahure’s pyramid at Abusir, Aksum, Meroë, Kilwa, Djenné, Bagan, Hampi, Sukhothai, Nara, Taxila, Samarkand, Kuk, Chief Roi Mata’s Domain, Cahokia, Mesa Verde, L’Anse aux Meadows, Palenque, Copán, Tiwanaku, Caral, Brú na Bóinne, Alhambra, Split, the Athens Acropolis, Butrint and Skara Brae.
- Every Timeportal has **three named, dated story phases**, a visual evidence limitation, a time-scoped civilization HUD and a source link.
- The civilization HUD shows language, writing/records, political setting, engineering, ecological/economic context and population estimates **only when scope and evidence justify a number**. The HUD never synthesizes population-by-year curves.
- Pompeii now has representative urban architecture and ash-fall stages; Great Zimbabwe, Mohenjo-daro and Lalibela have substantially revised silhouettes.
- **Original Giza and Hawara experiences are preserved** as embedded deep atlases, with their shared **82 research chapters**.
- Planetary globe, coordinate waypoints, catalogue, comparisons, chronology and bookmarks stay available.

## Source layout

| File | Purpose |
| --- | --- |
| `source/sites.json` | Georeferenced 100-site registry; two sites retain `immersive` status, others remain research-level `preview` status plus a new Timeportal scene. |
| `source/portals.json` | Declarative 98-portal phases, stage sources and clocks; 76 individually authored schematic feature sets; original 22 native scene cases preserved. |
| `source/civilization.json` | Evidence-qualified, 294-stage civilization context dataset with scoped population claims. |
| `docs/CIVILIZATION_DATA_POLICY.md` | Rules for temporal attribution, evidence classes and population comparisons. |
| `source/timeportal_engine.js` | Offline Canvas software 3D rendering, camera orbit, phased architecture, controls, PNG export. |
| `source/timeportal.css` | Timeportal desktop/mobile UI. |
| `source/timeportal_markup.html` | Portal interface template. |
| `source/template.html` | Assembled shell + embedded engine source, using placeholder tokens. |
| `source/chronology.json` | 82 preserved Giza/Hawara chapters plus 294 source-linked Timeportal phase entries (376 total; not 376 long-form chapters). |
| `source/legacy_giza_hawara_v2.html` | Preserved deep Giza/Hawara atlas. |
| `assets/earth.webp` | Locally generated globe art, not geospatial or satellite proof. |
| `source/build.py` | Standard-library single HTML builder. |
| `source/materials.json` | Reviewed material evidence for all 100 atlas sites; explicit stone, non-stone, in-situ and mixed contexts, sourced regional or likely origin, unresolved provenance, and separate documented/proposed/modern movement accounts. Not site survey data or precise quarry inventories. |
| `source/atlas_release.json` | Exact 100-site cohort and entry-type counts, with zero imported measured survey geometry. |
| `source/validate.py` | Geographic, source, evidence and portal data validation. |
| `tests/` | Desktop, mobile, navigation and rendering smoke tests. |

Rebuild with `python source/validate.py`, `python tests/civilization_contract.py`, `node tests/scene_contract.mjs`, then `python source/build.py`. The output is `index.html`.

## Historical honesty and limitations

These scenes are **artistically interpretive models**, drawn with code using generalized architecture types (circles of stones, stepped pyramids, walls, terraces, rock facades, temple spires). They are deliberately **not presented as precise 3D reconstructions** of every site, do not have real-world scale and must not be mistaken for measured terrain, interiors, exact construction sequences or scanned buried structures. Stage dates are broad historical navigation anchors, not proof of a precise day, year, or architectural phase.

**Two clocks.** The history clock describes occupation, construction or material changes. The research/heritage clock describes a later report, discovery, conservation or present-day context. A modern detection does not date the object’s original existence. Every added survey record separates documented input/method, interpretation, historical age uncertainty, rights and visual geometry. No imported point-cloud or registered survey geometry is claimed, including the later Sahure chamber reports, Tiwanaku drone study, Hampi laser scanning and Brú na Bóinne aerial observations. Chief Roi Mata’s Domain uses island-scale conceptual views only, not sensitive burial or access geometry.

Historical sources can document an object without establishing its lost full geometry. Modern scenes for preserved Taj Mahal, Abu Simbel, Borobudur, Lalibela and others intentionally avoid depicting imaginary wholesale collapse. Pompeii's last phase is the **eruption in 79 CE**, not present day.

All curated initial links are stored in `source/sites.json` and repeated in `source/portals.json`. For stronger future editions, upgrade each location with period-specific scholarly event citations, excavated plans, optional rights-cleared photogrammetry / LiDAR / point clouds, measured dimensions and localized terrain. Until then, site-specific caveats appear directly beside each rendering.

**Not a connected LLM:** the search assistant is an offline rules-based guide. No API key, MCP server, live search, satellite feed or remotely hosted AI powers the initial app.

## Release 4.0: Zoomable Earth and Discovery Lab

This release replaces the handmade map art with an embedded NASA Blue Marble composite and corrects the WebGL north/south inversion. Rotate Earth, use mouse wheel / touch controls to zoom, or choose **◉** to approach the surface. Geographic zoom uses local NASA texture without connectivity; with network access, NASA GIBS and EOX Cloudless 2016 tiled imagery can provide closer regional and satellite detail (zoom 3–14, subject to provider availability and terms). Back to orbit restores the globe. Modern base maps never purport to depict ancient landscapes.

The new **Discoveries** tab opens an original interactive remote-sensing laboratory with five documented archaeological studies (Angkor, Caracol, Guatemala Maya lowlands, Campeche, and Bolivia Casarabe). Reveal illustrative under-canopy earthwork geometry, toggle feature outlines, follow scholarly links, or fly to the study region on Earth. These views illustrate evidence types; they are *not genuine LiDAR DEMs* or exact surveyed layouts. See `docs/SATELLITE_AND_LIDAR.md` and `source/discoveries.json` for evidence provenance and licensing.

Rebuild: `python source/build.py`. Extra checks: `python tests/discovery_contract.py`, `python tests/globe_discovery_regression.py` and the existing `tests/timeportal_regression.py`.

## BENEATH — Round 01

Open [`beneath/index.html`](beneath/index.html) for the independent offline Giza depth explorer and Hawara catalogue pilot. See [research provenance and limitations](docs/BENEATH.md). Rebuild with `python source/subsurface/build.py`; validate with `python tests/subsurface_contract.py`. The existing root atlas is unchanged.

BENEATH Round 02 adds an offline comparative 3D orbit, depth clipping and descent animation, and a survey-method matrix. Display lanes are schematic, not registered scan geometry. See [BENEATH methodology](docs/BENEATH.md).

BENEATH Round 03 adds a surveyed local-grid surface plan, Giza hydrogeology research panel and Teotihuacan research records. Underground coordinates remain unregistered. See [BENEATH methodology](docs/BENEATH.md).

Open **Beneath** from the main navigation or search `underground Giza`, `underground Hawara`, or `underground Teotihuacan`. The embedded explorer works without network access. Rebuild both bundles with `python source/subsurface/build.py` followed by `python source/build.py`.

BENEATH Round 04 adds a North Face Corridor measurement lab (two independent muon analyses, seven fitted parameters) and explicit data-access registry. No raw scans or geographic transform are claimed.

BENEATH Round 05 expands the catalogue to 12 sites and 31 records, with a global site index and source-backed additional archaeological features.

Try `underground Djoser`, `underground Cappadocia`, `beneath Chichén Itzá`, or `underground Durrington`. Select **Global site index** in BENEATH to compare all 12 locations. Saqqara and Derinkuyu are BENEATH-only entries for now.

Round 06 expands BENEATH to 21 sites, 50 feature records and 53 sources. Choose Architecture diagrams to inspect source-backed chamber sequences and ordinal level inventories. New site search examples: `underground Kaymaklı`, `underground Hal Saflieni`, `beneath Qin Shi Huang`, `underground Ellora`.

Round 07 expands BENEATH to 29 sites, 65 records and 68 sources, with 12 categorical architecture models and a global dimensions comparison. Try `underground Newgrange`, `underground Wieliczka`, `underground Sahure` or `underground Siloam`.

Use the Research library to search across all sites and export filtered catalogue records as CSV or JSON. Disputed evidence stays opt-in, with warnings in global views.

Round 08 adds an offline **Local scan-grid lab** for documented numerical scalar volumes, with orthogonal slice inspection, fixed range, missing-data masks and PNG exports. No real scan assets are bundled; the optional mathematical demo is explicitly synthetic.

Round 09 adds linked orthogonal slices, shared sample probing, local plane overview, scalar profile, histogram and linked PNG/profile CSV export to the scan-grid lab.

Round 10 adds a rotatable threshold sample field and known-neighbor contrast-face display, with slab clipping, exact sample counts and PNG/analysis JSON exports. No interpolated archaeological surfaces are claimed.

Round 11 adds an **Open survey archives** view, three CC BY 4.0 archive records and actual published local XYZ electrode coordinates from Arma Veirana cave (48 points, attributed CSV). Raw survey observations and inverted scan grids remain unacquired.
