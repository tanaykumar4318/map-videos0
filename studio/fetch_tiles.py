#!/usr/bin/env python3
"""
finn-maps V4 — Multi-Layer Map Tile & Automatic B-Roll Fetcher
- Global Mercator & 3D Globe textures (Esri World Imagery)
- Multi-layout regional plates: satellite, street (OSM), dark (Carto Dark), topo (OpenTopoMap)
- High-detail street-level inset (zoom 15-17) around target focus coordinates
- Automatic multi-image search & download (Wikimedia Commons + Openverse fallback) with strict RGB/JPEG validation
"""
import argparse
import io
import json
import math
import os
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

USER_AGENT = "FinnMapsStudio/4.0 (https://github.com/borderlinefacts; contact@borderlinefacts.hq)"

TILE_SOURCES = {
    "satellite": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    "street": "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
    "dark": "https://a.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}.png",
    "topo": "https://a.tile.opentopomap.org/{z}/{x}/{y}.png",
}


def fetch_bytes(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def latlon_to_tile(lat, lon, zoom):
    lat = max(-85.0511, min(85.0511, lat))
    n = 2 ** zoom
    x = int((lon + 180.0) / 360.0 * n)
    lat_rad = math.radians(lat)
    y = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
    return max(0, min(n - 1, x)), max(0, min(n - 1, y))


def tile_to_latlon(x, y, zoom):
    n = 2 ** zoom
    lon = x / n * 360.0 - 180.0
    lat_rad = math.atan(math.sinh(math.pi * (1.0 - 2.0 * y / n)))
    lat = math.degrees(lat_rad)
    return lat, lon


def merc_y(lat):
    r = math.radians(max(-85.0511, min(85.0511, lat)))
    return math.degrees(math.asinh(math.tan(r)))


def download_tile(url_tpl, z, x, y):
    url = url_tpl.format(z=z, x=x, y=y)
    for attempt in range(3):
        try:
            raw = fetch_bytes(url, timeout=12)
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            return im
        except Exception:
            time.sleep(0.25 * (attempt + 1))
    return Image.new("RGB", (256, 256), (7, 36, 56))


def stitch_bbox(style, lat_min, lat_max, lon_min, lon_max, zoom, out_path):
    url_tpl = TILE_SOURCES.get(style, TILE_SOURCES["satellite"])
    x0, y0 = latlon_to_tile(lat_max, lon_min, zoom)
    x1, y1 = latlon_to_tile(lat_min, lon_max, zoom)
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0

    # Cap grid size to prevent runner OOM while keeping sharp resolution
    while (x1 - x0 + 1) * (y1 - y0 + 1) > 144 and zoom > 2:
        zoom -= 1
        x0, y0 = latlon_to_tile(lat_max, lon_min, zoom)
        x1, y1 = latlon_to_tile(lat_min, lon_max, zoom)

    cols = x1 - x0 + 1
    rows = y1 - y0 + 1
    print(f"Fetching [{style}] tiles (zoom {zoom}, {cols}x{rows}={cols * rows} tiles)...")

    coords = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    canvas = Image.new("RGB", (cols * 256, rows * 256))

    with ThreadPoolExecutor(max_workers=10) as ex:
        futures = {ex.submit(download_tile, url_tpl, zoom, x, y): (x, y) for x, y in coords}
        for fut, (x, y) in futures.items():
            tile_im = fut.result()
            canvas.paste(tile_im, ((x - x0) * 256, (y - y0) * 256))

    top_lat, left_lon = tile_to_latlon(x0, y0, zoom)
    bot_lat, right_lon = tile_to_latlon(x1 + 1, y1 + 1, zoom)
    canvas.save(out_path, "JPEG", quality=92, optimize=True)

    return {
        "lonMin": left_lon,
        "lonMax": right_lon,
        "latMin": bot_lat,
        "latMax": top_lat,
        "mercMin": merc_y(bot_lat),
        "mercMax": merc_y(top_lat),
        "zoom": zoom,
    }


def stitch_street_inset(lat, lon, zoom, radius_tiles, out_path):
    """Builds a high-detail street-level zoom inset (e.g., zoom 15-16) centered on (lat, lon)."""
    cx, cy = latlon_to_tile(lat, lon, zoom)
    n = 2 ** zoom
    x0 = max(0, cx - radius_tiles)
    x1 = min(n - 1, cx + radius_tiles)
    y0 = max(0, cy - radius_tiles)
    y1 = min(n - 1, cy + radius_tiles)
    cols = x1 - x0 + 1
    rows = y1 - y0 + 1
    print(f"Fetching street-level satellite inset (zoom {zoom}, {cols}x{rows}={cols * rows} tiles)...")

    coords = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    canvas = Image.new("RGB", (cols * 256, rows * 256))
    with ThreadPoolExecutor(max_workers=10) as ex:
        futures = {ex.submit(download_tile, TILE_SOURCES["satellite"], zoom, x, y): (x, y) for x, y in coords}
        for fut, (x, y) in futures.items():
            canvas.paste(fut.result(), ((x - x0) * 256, (y - y0) * 256))

    top_lat, left_lon = tile_to_latlon(x0, y0, zoom)
    bot_lat, right_lon = tile_to_latlon(x1 + 1, y1 + 1, zoom)
    canvas.save(out_path, "JPEG", quality=93, optimize=True)
    return {
        "lonMin": left_lon,
        "lonMax": right_lon,
        "latMin": bot_lat,
        "latMax": top_lat,
        "mercMin": merc_y(bot_lat),
        "mercMax": merc_y(top_lat),
        "zoom": zoom,
    }


def search_wikimedia_images(query, limit=6):
    urls = []
    try:
        q = urllib.parse.quote(query)
        api = (
            "https://commons.wikimedia.org/w/api.php?"
            f"action=query&generator=search&gsrsearch=filetype:bitmap+{q}"
            f"&gsrnamespace=6&gsrlimit={limit}&prop=imageinfo&iiprop=url|size&iiurlwidth=1280&format=json"
        )
        data = json.loads(fetch_bytes(api, timeout=12).decode("utf-8"))
        pages = (data.get("query") or {}).get("pages") or {}
        for _, p in sorted(pages.items(), key=lambda kv: kv[1].get("index", 999)):
            ii = (p.get("imageinfo") or [{}])[0]
            u = ii.get("thumburl") or ii.get("url")
            w = ii.get("width", 0)
            if u and w >= 600 and not u.lower().endswith((".svg", ".tif", ".tiff")):
                urls.append(u)
    except Exception as e:
        print(f"Wikimedia search note for '{query}': {e}")
    return urls


def search_openverse_images(query, limit=6):
    urls = []
    try:
        q = urllib.parse.quote(query)
        api = f"https://api.openverse.org/v1/images/?q={q}&page_size={limit}"
        data = json.loads(fetch_bytes(api, timeout=12).decode("utf-8"))
        for item in data.get("results") or []:
            u = item.get("url")
            if u and not u.lower().endswith((".svg", ".gif")):
                urls.append(u)
    except Exception as e:
        print(f"Openverse search note for '{query}': {e}")
    return urls


def fetch_broll_gallery(queries, assets_dir, max_images=4):
    saved = []
    seen = set()
    for q in queries:
        q = q.strip()
        if not q:
            continue
        candidates = search_wikimedia_images(q, limit=6) + search_openverse_images(q, limit=6)
        for u in candidates:
            if u in seen or len(saved) >= max_images:
                continue
            seen.add(u)
            try:
                raw = fetch_bytes(u, timeout=14)
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                if im.width < 500 or im.height < 350:
                    continue
                idx = len(saved)
                fname = f"broll_{idx}.jpg"
                im.save(os.path.join(assets_dir, fname), "JPEG", quality=90)
                if idx == 0:
                    im.save(os.path.join(assets_dir, "broll.jpg"), "JPEG", quality=90)
                saved.append(f"assets/{fname}")
                print(f"Saved {fname} ({im.size}) from query '{q}'")
                break
            except Exception:
                continue
    return saved


def build_global_textures(assets_dir):
    merc_path = os.path.join(assets_dir, "earth_merc.jpg")
    globe_path = os.path.join(assets_dir, "earth_globe.jpg")
    if os.path.exists(merc_path) and os.path.exists(globe_path):
        return

    print("Fetching global Esri World Imagery (zoom 3, 64 tiles)...")
    z = 3
    n = 8
    merc_img = Image.new("RGB", (n * 256, n * 256))
    coords = [(x, y) for y in range(n) for x in range(n)]
    with ThreadPoolExecutor(max_workers=12) as ex:
        futures = {ex.submit(download_tile, TILE_SOURCES["satellite"], z, x, y): (x, y) for x, y in coords}
        for fut, (x, y) in futures.items():
            merc_img.paste(fut.result(), (x * 256, y * 256))
    merc_img.save(merc_path, "JPEG", quality=90)

    # Reproject Mercator -> Equirectangular for 3D sphere UV mapping
    gw, gh = 2048, 1024
    globe_img = Image.new("RGB", (gw, gh))
    m_px = merc_img.load()
    g_px = globe_img.load()
    mw, mh = merc_img.size
    max_m = math.pi
    for py in range(gh):
        lat = 90.0 - (py + 0.5) / gh * 180.0
        lat_c = max(-85.0511, min(85.0511, lat))
        my = math.asinh(math.tan(math.radians(lat_c)))
        sy = int((1.0 - my / max_m) * 0.5 * (mh - 1))
        sy = max(0, min(mh - 1, sy))
        for px in range(gw):
            sx = int(px / gw * (mw - 1))
            g_px[px, py] = m_px[sx, sy]
    globe_img.save(globe_path, "JPEG", quality=92)
    print(f"Saved earth_merc.jpg ({merc_img.size}) and earth_globe.jpg ({globe_img.size})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", default="topic.json", help="Optional topic.json config")
    ap.add_argument("--region", default="-38,48,-18,75", help="lat_min,lat_max,lon_min,lon_max")
    ap.add_argument("--zoom", type=int, default=5)
    ap.add_argument("--street-lat", type=float, default=None)
    ap.add_argument("--street-lon", type=float, default=None)
    ap.add_argument("--street-zoom", type=int, default=15)
    ap.add_argument("--broll", default="Suez Canal container ship")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    topic = {}
    if os.path.exists(args.topic):
        with open(args.topic, "r", encoding="utf-8") as f:
            topic = json.load(f)

    region_str = topic.get("region") or args.region
    zoom = int(topic.get("regionZoom") or args.zoom)
    street_cfg = topic.get("streetInset") or {}
    s_lat = args.street_lat if args.street_lat is not None else street_cfg.get("lat", 30.5852)
    s_lon = args.street_lon if args.street_lon is not None else street_cfg.get("lon", 32.2654)
    s_zoom = int(args.street_zoom if args.street_lat is not None else street_cfg.get("zoom", 15))
    broll_queries = topic.get("brollQueries") or [q.strip() for q in args.broll.split("|") if q.strip()]
    layouts = topic.get("layouts") or ["satellite", "dark", "street"]

    assets_dir = "assets"
    os.makedirs(assets_dir, exist_ok=True)
    build_global_textures(assets_dir)

    lat_min, lat_max, lon_min, lon_max = [float(v.strip()) for v in region_str.split(",")]
    meta_out = {"layouts": {}}

    for style in layouts:
        fname = "region.jpg" if style == "satellite" else f"region_{style}.jpg"
        fpath = os.path.join(assets_dir, fname)
        info = stitch_bbox(style, lat_min, lat_max, lon_min, lon_max, zoom, fpath)
        info["file"] = f"assets/{fname}"
        meta_out["layouts"][style] = info
        if style == "satellite":
            meta_out.update(info)

    if s_lat is not None and s_lon is not None:
        street_info = stitch_street_inset(float(s_lat), float(s_lon), s_zoom, radius_tiles=3, out_path=os.path.join(assets_dir, "street_inset.jpg"))
        street_info["file"] = "assets/street_inset.jpg"
        meta_out["streetInset"] = street_info

    with open(os.path.join(assets_dir, "region_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta_out, f, indent=2)

    broll_files = fetch_broll_gallery(broll_queries, assets_dir, max_images=4)
    with open(os.path.join(assets_dir, "broll_meta.json"), "w", encoding="utf-8") as f:
        json.dump({"images": broll_files}, f, indent=2)

    print("All map layouts, street inset, and B-roll images ready.")


if __name__ == "__main__":
    main()
