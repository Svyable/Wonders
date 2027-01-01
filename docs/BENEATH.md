# BENEATH — round 01

Open `beneath/index.html` directly in a browser. This independent pilot avoids changing the existing compressed legacy atlas or generated root application. Rebuild with `python source/subsurface/build.py`; validate with `python tests/subsurface_contract.py`.

## Evidence and registration

- Source-linked observations are distinct from interpretive and disputed geometry. The 2022 Khufu SAR paper was retracted on 10 August 2026; the 2025 Khafre claims are separate, disputed press-reported hypotheses.
- Horizontal spacing is categorical, not spatial. WGS84 anchors are copied from the main site registry; no feature coordinates or shared vertical datum have been established. Depths are relative to each local surface. A facade offset or corridor length is not a depth.
- The deep shaft illustration encodes eight shafts and the reported 648 m depth only. Spiral pitch, shaft diameter and positions are arbitrary display choices; the two reported cubes remain catalogue-only because their placement is uncertain.
- No raw SAR, muon, GPR, ERT, LiDAR or other measured scans are embedded. Do not label the diagrams tomograms. No copied research figures or third-party images are redistributed.
- Knowledge-year filtering is based on recorded discovery/report years (the Hawara record uses a reference-era marker, not a discovery date). It does not change architecture in antiquity. Current retraction and hypothesis warnings remain visible at all knowledge years to avoid misleading historical playback.

## Scope

Round 01 delivers a structured research registry, metric local-depth sections, evidence and method filters, source inspection, knowledge-year playback, SVG export and a second site catalogue pilot. Not yet delivered: common geospatial registration, true 3D clipping, geological models, instrument volume ingestion, measured assets, historical architecture timeline synchronization, root UI integration, browser regression.

## Next

Register feature-level geometry using authoritative plans, CRS/vertical datum and uncertainty; acquire rights-cleared processed data with acquisition metadata; integrate the independent panel with the existing Giza atlas; add three-dimensional clipping, geological context, survey footprints and comparative tomography. Preserve the offline shell and require evidence separation in regression tests.

## Round 02 — comparative orbit and method matrix

The new orthographic view projects local-depth intervals into categorical display lanes, not real-world x/z positions. Orbit with drag or sliders; set near/far depth planes; use Descend to animate a moving depth window. Clipping intersects the original-depth helices rather than stretching their depth to fit the visible interval. Shaft radius, pitch and placement are illustrative, not measured; claimed cubes remain unregistered. Vertical scale is metric at a given camera setting, with normal foreshortening at nonzero elevation. No common vertical datum or instrument volume is claimed.

Survey comparison is a method-by-feature matrix derived from the catalogue. A check is a listed association, not independent validation. Both views share evidence, date, method and site filters. SVG export is available for depth and orbit views only. Current evidence warnings remain visible. Run `node tests/subsurface_orbit.test.js` for deterministic projection, clipping and lane checks. Browser testing and root-shell integration remain separate steps.

The BENEATH CI workflow now includes desktop and mobile Chromium interaction checks via Playwright. Run `python -m pip install playwright`, `python -m playwright install chromium`, then `python tests/subsurface_browser.py` locally. The test covers default hypothesis isolation, clipping, rotation, SVG downloads, animation, filters, and site switching.

## Round 03 — first spatial registration and survey context

The Giza surface plan transcribes the three pyramid corner and center estimates from Glen Dash (2017 revision, Table 1). Coordinates are in the historical GPMP local metre grid, not WGS84. Only surface footprints are registered; all underground features remain unregistered. Marker associations are categorical. Source figures are linked, not redistributed.

The geology panel summarizes the reported ranges from Sharafeldin et al. (2019), including 55 profile surveys and variable shallow stratigraphy. Velocity bars show published ranges on a common axis; they do not represent thickness or a subsurface image. Raw data require author access; no uniform deep geology is extrapolated. The Teotihuacan pilot adds two research records without fabricating registered geometry. The standalone application supports `?site=teotihuacan` and an embedded site selection attribute.

Round 03 embeds BENEATH in the root offline WonderTime bundle, reachable via the Beneath navigation item, supported site detail actions, or queries such as `underground Hawara`. The iframe is recreated for each launch and cleared on close. Rebuild both bundles with `python source/subsurface/build.py` followed by `python source/build.py`. Root integration is exercised in desktop/mobile Chromium CI.

## Round 04 — measurement lab and data access registry

The North Face Corridor lab transcribes Procureur et al. (2023), Table 1, including seven fitted parameters and their reported asymmetric or symmetric uncertainties for Nagoya and CEA. The two original nominal cuboids are projected in the Chevron coordinate frame; slope is reported but not applied. The boxes are not a joint uncertainty envelope, measured mesh, or raw tomogram. No transform to GPMP is available. The registry records acquisition barriers: ScanPyramids raw data need author contact and Egyptian Ministry approval; the Western Cemetery and hydrogeological datasets are author-request only. The ScIDEP 2025 report is a separate Khafre muography project, not an independent confirmation of the deep-shaft claim. Western Cemetery shallow anomaly bounds corrected to 0.5–2 m per the paper conclusion.

## Round 05 — global expansion

Nine additional sites and 18 feature records. Existing WonderTime site anchors are reused; Saqqara (GeoNames Djoser anchor) and Derinkuyu (UNESCO component coordinates) are BENEATH-only locations. The Herculaneum record is explicitly regional, not positioned at Pompeii. Undated institutional references use 2026 access snapshots rather than invented discovery dates. Depth ranges for Djoser, Southern Tomb and Derinkuyu are approximate documented extents, not georeferenced shafts or measured cross-sections. Other features stay unlocated where vertical bounds are unavailable. The global index compares records and local depth ranges, not common elevations.

Root navigation now derives supported BENEATH sites and normalized query aliases from the embedded catalogue rather than a hard-coded list. BENEATH-only entries are accessible by query and global site index, not new globe markers. Browser regression covers Djoser, Cappadocia, accented Chichén Itzá and Durrington aliases.

## Round 06 — nine more sites and categorical architecture

Adds 19 features at Dahshur, Valley of the Kings, Kaymaklı, Ħal Saflieni, Naples, Longyou, Qin mausoleum, Ajanta and Ellora. Site anchors use UNESCO geographic records, IntChron and named OSM-derived landmarks; they do not position individual subsurface features. The Longyou roof-cover interval and Naples route depth remain text measurements, not cavity bounds. Qin mercury measurements are geochemical/atmospheric signals and do not image the unopened tomb. Architecture mode renders seven source-backed diagrams of reported chamber order, level count or cave inventory; all geometry is categorical. No scan volume, measured floor plan or fabricated intermediate depth is supplied.

## Round 07 — passage tombs, mines, water infrastructure and comparative dimensions

Adds eight site anchors, fifteen feature records, fifteen references and five categorical architecture models. The global dimensions view groups reported depth, route length and ordinal level count separately, follows evidence and knowledge filters, and links each value to a source. Depths use different local references; they do not share a vertical datum. Sahure and Osireion documentation is tracked in the data-access registry; no raw scan assets or reuse rights acquired. East Jerusalem is a geographic label, not a sovereignty determination. Modern quarry reuse and historical mining are explicitly distinguished from ancient tombs.

### Round 07 research library

The global Research library indexes feature names, sites, aliases, research methods, evidence notes and linked source metadata. Text search is case- and accent-insensitive. Exports contain only the matching evidence-filtered records: CSV includes explicit depth reference and source URLs; JSON preserves catalogue version, filters, sites and source objects. CSV cells with spreadsheet-formula prefixes are neutralized. Global comparisons, site index and library display the hypothesis warning when disputed evidence is enabled, even outside Giza. No external network requests or raw scan downloads are needed.

## Round 08 — Local numerical scan-grid lab

A bounded offline scalar-volume inspector accepts user-supplied JSON with schema `wondertime-grid-v1`. It does not fetch, classify, infer, georegister or merge imported data into the catalogue. All coordinates are local metres; the axes are explicitly named with origin, positive spacing and count. Values are X-fastest, then Y, then Z; null is missing, not zero. The limit is 1 million samples, 256 per axis, 24 MiB input. Required metadata: title, site, quantity, unit, source, license, frame, kind (measured/processed/digitized/synthetic). Scientific inputs require an HTTPS source, but neither source nor rights are independently authenticated. The fixed volume-wide color range avoids misleading per-slice contrast changes. Nearest-neighbor rasterization preserves sample cells. PNG export contains the local-grid classification and axis/range information; retain the original JSON for full provenance. The explicit synthetic Gaussian field is only a demonstration and never an archaeological record.

The lab can download a synthetic example JSON for import-format testing. Step sizes are bounded to at least 1 nanometre and axis coverage to at most 1 billion metres to reject pathological raster extents; local origins are bounded to 1 trillion metres. Desktop/mobile tests cover valid import, rejection without replacing a valid field, axis changes, exports and clearing.

## Round 09 — Linked volume inspection

The optional linked layout displays three orthogonal sample slices with synchronized cursor, axis-labelled metre coordinates, nearest-neighbour cells and a metric-aspect spatial plane overview. The overview depicts plane positions, not a reconstructed surface. A profile along the selected axis preserves null gaps and the fixed full-volume scale; a 32-bin histogram counts valid samples only, calculated once per import. The linked PNG includes all four panels, profile and histogram; CSV exports numeric profile coordinates, values and a masked flag. The source JSON remains the provenance record; no imported data are merged into catalogue records. All rendering is local and uses no interpolation or surface inference.

## Round 10 — Threshold field rendering

Threshold 3D shows qualifying sample centers or axis-aligned known-neighbor contrast faces, with local-metre aspect ratio, inclusive third-axis slab selection, manual orbit/drag and opacity. A face exists only at the shared half-cell boundary between a qualifying valid sample and an adjacent nonqualifying valid sample. Missing neighbors and dataset edges are counted separately, not surfaced. Slab selection is applied to matching centers; neighbors are evaluated in the full original grid, so clipping does not invent interfaces. Exact counts refer to the slab, while rendering uses a deterministic evenly spaced index subset capped at 5,000 primitives. Camera changes reuse the cached analysis. PNG and analysis JSON record representation, classification, threshold, coordinate axes, slab and exact counts; retain the original values for reproducibility. Neither thresholded samples nor contrast faces represent a verified void, inferred volume, interpolated isosurface, or registered excavation mesh.

## Round 11 — Open survey archives and actual survey geometry

Three open-license archives are recorded in `surveyArchives`, separate from the established feature catalogue. The Arma Veirana electrode coordinate table (48 positions) is transcribed from the public Zenodo preview of Torrese et al., 2021, DOI 10.5281/zenodo.4544550, CC BY 4.0. This transformation preserves the displayed numeric values as JSON and attributed CSV, not the original file bytes; direct download was unavailable in the execution environment. The archive supplies the source MD5 for later byte validation. The raw 432 quadrupole measurements have not been acquired, and electrode geometry is not an inverted resistivity volume. Pompeii and Verdonck collections are archive candidates only. The views use the author's local coordinate frame, with no interpolation, archaeological classification or global transform. The three plots each have their own metric scale and share a local Z color range.

For an explicit, bounded acquisition of one allowlisted file, run `python source/subsurface/acquire_archive.py arma-veirana 'Electrode coordinates.txt' /path/to/downloads`. The script checks the publisher MD5 before installing the file, reports SHA-256, does not unpack archives, and refuses oversized or unallowlisted downloads. Network access is required; no archive bytes were validated in this round.

The contract tests exercise checksum success, hash mismatch, size overflow, path escape rejection, cleanup and no-overwrite behavior using in-memory fixtures only. These tests do not establish successful real archive downloads.

## Round 12 — Big Void observation, independent clocks and satellite interpretation

The standalone route `beneath/?site=giza&feature=bigvoid&view=bigvoid` opens an original, non-metric section of the ScanPyramids Big Void. Morishima et al. (2017), DOI 10.1038/nature24647 ([author manuscript](https://arxiv.org/abs/1711.01576)), provides the three independent detector approaches, minimum length, comparable cross-section and estimated distance from the Queen’s Chamber floor. Detector elevation and distance to the anomaly are not a common vertical depth. The selectable horizontal, inclined and multiple-structure possibilities are categorical conjectural diagrams, not measured polygons, tomograms, acquired scans or a new archaeological discovery. The January 2026 engineer update is separately labelled an ongoing research lead and the supplied Francis Mobberley video is linked as secondary context, not independently inspected or used as scientific evidence.

The construction scene and modern knowledge year are separate controls. The Giza pilot associates the Big Void and North Face Corridor with the documented Khufu chronology as architectural **inferences**, not directly dated voids. For the Osiris Shaft, Hawass (2007, pp. 379–397, especially p. 390) suggests an early Sixth Dynasty cut; the Met's approximate dynasty chronology is used only as a broad interval. In ancient mode the explicit initial-cut record replaces the modern-depth display: later rooms and burial contents are not transported into 2000 BCE. The documented shallow causeway tunnel does not establish a continuous Sphinx–pyramid tunnel. Other unknown ages remain unknown. Disputed features can appear in an ancient scene only when the user enables both disputed evidence and the illustrative scenario; no date is assigned, and modern retraction warnings remain in force.

The separate SAR claims blueprint labels satellite SAR observations as space-based geoarchaeology, not LiDAR, while distinguishing inferred underground claims from measured radar observations. The 2022 Khufu paper was retracted; its data-availability statement does not provide an acquired raw dataset. The 2025 Khafre presentation gallery is a non-peer-reviewed presentation archive, not a verified subsurface volume. The explicitly enabled illustrative blueprint shows only the reported count and 648 m claim, without inferred locations, sizes, spiral pitch, cube coordinates, or underground connections. Existing catalogue records and registrations are unchanged.
