---
name: finn-maps
description: Create GeoGlobeTales-style 9:16 vertical animated geography explainers with a real Three.js 3D spinning globe in space, crisp Esri bathymetry/satellite maps, glowing danger badges, multi-ocean color washes, colliding cyclones, animated multi-branch shipping networks with live rerouting, spherical country comparisons, whip-zoom B-roll cut-ins, synchronized SFX, and British/documentary narration for $0.
---

# Finn Maps (V3 — GeoGlobeTales 3D Globe & Motion Graphics Studio)

Build complete **30-60 second 9:16 vertical (`720×1280`, 30fps)** geography explainers that match the exact visual density, 3D globe dives, and motion-graphics grammar of **GeoGlobeTales** — using **$0 in AI video generation** and **zero `npm install`**.

Copy `studio/` into a new project folder and edit that copy. The included `geo_studio.html` ships a complete 45-second working reference film (*Drake Passage — The Most Dangerous Sea Route*) showcasing every primitive.

## Requirements & Quick Run

Requires **Python 3.11+**, **Node 22+**, **Google Chrome / Chromium**, and **FFmpeg**. (No `npm install` needed — `three.min.js` is bundled in `vendor/` and `render_geo.mjs` drives Chrome natively over WebSocket CDP.)

```sh
python -m pip install -r requirements.txt

# 1. Fetch crisp Esri World Imagery global + regional satellite/bathymetry textures
python fetch_tiles.py --region -72,34,-122,-18 --zoom 4

# 2. Generate $0 voiceover + words.json + mastered GeoGlobeTales music & SFX mix
#    (Or pass --voice take.mp3 for ElevenLabs narration!)
python mix_audio.py --script script.txt --cues cues.json --mood upbeat --out out/mix.wav

# 3. Render a 12-frame QA contact sheet (check.jpg) in ~3 seconds before full export
node render_geo.mjs --preview --duration 45

# 4. Render final 9:16 H.264 MP4 with synchronized stereo audio
node render_geo.mjs --html geo_studio.html --audio out/mix.wav --fps 30 --out out/final.mp4
```

## The 4-Act GeoGlobeTales Directing Formula

Never stay on one flat static map for 30 seconds. Structure every geography Short into **4 fast-moving visual acts** with a fresh motion-graphic beat every 3-5 seconds:

1. **Act 1 — Hook & Scale (0-10s):** High satellite map dive -> `GeoFX.dangerBadge()` (red pulsing laser ring + `skull`/`warning`/`question` icon + curved uppercase label) -> `GeoFX.straitBridge()` glowing corridor -> `GeoFX.fogGraveyard()` or `GeoFX.dimensionArrow()` (`500 mi / 800 km`).
2. **Act 2 — B-Roll Whip-Zoom + Real 3D Spinning Globe in Space (10-24s):** Radial `GeoFX.whipFlash()` cut into `GeoFX.stormCutIn()` (drop any documentary image at `assets/broll.jpg` or use procedural waves) -> whip out to **`GlobeEngine`** (real Three.js 3D lit Earth floating in starry space) -> call `globe.drawLatitudeBands(...)` to wrap translucent color heat-bands (`0°/20°/40°/50°/60°`) directly onto the rotating sphere -> slide in `GeoFX.sailorCameo()` (or any transparent PNG at `assets/cameo.png`).
3. **Act 3 — Geographic Mechanism (24-35s):** Dive back to crisp Esri satellite map -> `GeoFX.oceanWash()` multi-color glowing ocean masks -> `GeoFX.coastlineGlow()` neon golden coastlines from `geo.json` + `GeoFX.funnelArrows()` -> `GeoFX.cyclones()` dual counter-rotating spiral storms + animated wind streamlines (or `GeoFX.countryMorph()` for spherical true-size country dragging!).
4. **Act 4 — Historical Twist & Live Reroute Payoff (35-45s+):** Pulsing `?` badge -> pan to global hub (`Panama Canal`, `Suez Canal`, `Strait of Malacca`) -> `GeoFX.shippingNetwork()` draws 7-12 glowing curved Bézier lanes -> red `X` badge slams (`slam` SFX) -> lanes dynamically reroute live around the chokepoint!

## Built-In `GeoFX` Primitives (in `geo_studio.html`)

| Primitive | What It Renders |
|---|---|
| `globe.drawLatitudeBands(bands)` + `globe.render(lon, lat, dist)` | Real Three.js 3D spinning Earth in starry space with sphere-mapped latitude zones & Fresnel rim |
| `GeoFX.dangerBadge(ctx, pt, { icon, label, color, radius, prog, dashed })` | Pulsing red laser/dashed ring + `skull`, `question`, or `x` icon + top label |
| `GeoFX.straitBridge(ctx, p1, p2, title, prog)` | Luminous cyan corridor highlight across a strait + angled bold title |
| `GeoFX.fogGraveyard(ctx, pt, prog, t)` | Volumetric storm fog cloud + staggered bounce-in crosses & life preservers |
| `GeoFX.dimensionArrow(ctx, p1, p2, line1, line2, prog)` | Glowing double-headed measurement arrow anchored to real coordinates |
| `GeoFX.oceanWash(ctx, project, regions, prog)` | Translucent glowing multi-ocean color masks with bold labels |
| `GeoFX.coastlineGlow(ctx, project, geoFeatures, names, prog)` | Neon glowing country coastlines traced directly from `geo.json` (242 countries) |
| `GeoFX.funnelArrows(ctx, center, prog, t)` | 4 animated curved white convergence arrows showing chokepoint squeeze |
| `GeoFX.cyclones(ctx, project, c1, c2, prog, t)` | Dual counter-rotating hurricane spirals colliding + shooting wind streamlines |
| `GeoFX.shippingNetwork(ctx, project, lanes, prog, t)` | Multi-branch glowing curved Bézier shipping/flight lanes with moving pulse dots |
| `GeoFX.countryMorph(ctx, project, geoFeatures, { name, fromLon, fromLat, toLon, toLat, prog })` | True 3D spherical rotation & Mercator distortion drag for any country in `geo.json` |
| `GeoFX.stormCutIn(ctx, brollImg, prog, t)` + `GeoFX.whipFlash(ctx, intensity)` | Vertical blurred-bars B-roll cut-in + radial zoom-blur whip transitions |
| `GeoFX.sailorCameo(ctx, cameoImg, prog, t)` | Bottom-left slide-in character/narrator cameo (custom `assets/cameo.png` or built-in vector) |
| `GeoFX.captions(ctx, caps, t)` | Word-synced lower-center bold white captions auto-built from `words.json` (zero overlap) |

## Audio & Voice Rules

- **Always generate voice FIRST** so you have exact `words.json` timestamps before locking visual beat timings in `geo_studio.html` and `cues.json`.
- **Zero-cost TTS:** `mix_audio.py --script script.txt --tts-voice en-GB-RyanNeural` (or `en-US-AndrewMultilingualNeural` for warm US documentary tone).
- **ElevenLabs:** Generate one take (e.g., Daniel `onwK4e9ZLuTAKqWW03F9` or Aurel `vn2z6tBDh0g6fYeDvEWN`) and pass `--voice take.mp3`.
- **Score moods:** `--mood upbeat` (bright marimba/plucked GeoGlobeTales curiosity groove) or `--mood tense` (dark descending bass + strings + glass motif).
- **SFX cue types for `cues.json`:** `pop`, `slam`, `laser`, `whip`, `storm`, `rush`, `thump`, `click`, `water`.

## Check Natural Earth Country Names in `geo.json`

Before passing names to `coastlineGlow()` or `countryMorph()`, verify exact spelling (e.g. `"United States of America"`, `"United Kingdom"`, `"Russia"`, `"Chile"`, `"Japan"`, `"Antarctica"`):

```sh
python -c "import json; print(sorted(f['properties']['NAME'] for f in json.load(open('geo.json'))['features']))"
```

## QA Checklist Before Delivery

1. Run `node render_geo.mjs --preview --duration <DUR>` and **visually inspect every cell of `check.jpg`** — verify sharp satellite textures, visible 3D globe in starry space, zero clipped labels, and crisp readable captions.
2. Confirm `jsErrors=0` in `render_geo.mjs` output.
3. Export full `720×1280` 30fps MP4 (`--audio out/mix.wav`) and verify audio-video sync with `ffprobe`.

## 10 Ready-to-Build Viral Blueprints

1. **Drake Passage — World's Most Dangerous Sea Route (45s):** `--region -72,34,-122,-18 --zoom 4` (included reference!).
2. **Strait of Hormuz — The 33 km Chokepoint Carrying 20% of Global Oil (45s):** `--region 18,32,46,66 --zoom 5`, `straitBridge` + `dimensionArrow` (`21 mi`) + tanker `shippingNetwork` + red `X` blockade reroute.
3. **Suez Canal — Why One Stuck Ship Cost $9 Billion a Day (45s):** `--region -38,48,-18,75 --zoom 4`, `shippingNetwork` through Suez `(32.3, 30.5)` -> red `X` slam -> reroute around Cape of Good Hope!
4. **The Darién Gap — The Missing 100 km of Highway (40s):** `--region -15,35,-105,-60 --zoom 4`, Pan-American Highway glowing route halting at `(-77.7, 8.2)` with `dangerBadge` skull + `dimensionArrow` (`66 mi`).
5. **Point Nemo — The Loneliest Place on Earth (40s):** `--region -68,-15,-165,-75 --zoom 4`, 3D globe zoom to `(-123.4, -48.9)` + concentric pulsing distance rings (`1,670 mi` to nearest land, closer to ISS!).
6. **Why Planes Never Fly Over Tibet (45s):** `--region 12,48,62,122 --zoom 4`, `coastlineGlow` Himalayas + `shippingNetwork` flight paths curving around the Tibetan Plateau + `dangerBadge` elevation callout.
7. **Greenland vs Africa — The Mercator Lie (25s):** 3D globe -> flat Mercator dive -> `countryMorph('Greenland', -42, 72 -> 20, 0)` shrinking 14× inside glowing Africa.
8. **Chile Stretched Across Europe (25s):** `countryMorph('Chile', -71, -35 -> 12, 48)` + `dimensionArrow` (`2,650 mi`) spanning Norway to Morocco.
9. **Strait of Malacca — Asia's Narrowest Artery (45s):** `--region -12,24,88,128 --zoom 4`, multi-branch `shippingNetwork` squeezing past Singapore `(103.8, 1.3)` -> red `X` -> detour around Lombok Strait.
10. **The Bering Strait — Only 51 Miles Between US and Russia (35s):** `--region 52,74,-180,-145 --zoom 4`, 3D polar globe tilt + `dimensionArrow` (`51 mi`) + Diomede Islands zoom (`2.4 mi` apart, 21 hours apart!).
