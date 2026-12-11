#!/usr/bin/env python3
"""Render a photo/carousel post: python3 pipeline/carousel.py posts/<id>.json

Writes posts/<id>/slide-01.png ... (1080x1350, 4:5) with Playwright (Chromium) and the
system Montserrat/Anton fonts. Slides (in "slides"):
  {"kind": "cover", "title": "...", "sub": "...", "photo": <photo>}
  {"kind": "point", "n": 1, "title": "...", "body": "...", "photo": <photo>}
  {"kind": "cta",   "title": "...", "sub": "...", "photo": <photo>}
  {"kind": "image", "photo": <photo>}   # a full-bleed picture with no text (e.g. a flyer)
<photo> = {"src": "media/library/x.jpg" | "https://...", "credit": "...", "focus": "50% 50%"}
       or {"video": "media/library/x.mp4", "at": 3.0, "credit": "..."} (a frame from a clip)
"""
import html, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = {
    "teal": ("#2ec4b0", "#0d2233", "#17344f", "#0c1e31"),
    "dot": ("#fec330", "#141a22", "#141d2b", "#0b1118"),
    "charcoal": ("#f2a93b", "#1b1d21", "#25282d", "#141619"),
    "plum": ("#ff8a6b", "#2a1427", "#2e1c37", "#1a1020"),
}
W, H = 1080, 1350


def photo_url(p, tmp, i):
    if not p:
        return None
    if p.get("video"):
        out = os.path.join(tmp, f"frame{i}.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(p.get("at", 1)), "-i", os.path.join(ROOT, p["video"]),
                        "-frames:v", "1", "-q:v", "2", out], check=True)
        return "file://" + out
    src = p["src"]
    return src if src.startswith("http") else "file://" + os.path.join(ROOT, src)


def esc(s):
    return html.escape(s or "").replace("\n", "<br>")


def slide_html(s, idx, total, theme, series, source, tmp):
    acc, ink, top, bot = THEMES.get(theme, THEMES["teal"])
    p = s.get("photo")
    url = photo_url(p, tmp, idx)
    focus = (p or {}).get("focus", "50% 50%")
    credit = ""  # credits stay in the post JSON; Unsplash/Pixabay/Pexels don't require on-image attribution
    kind = s.get("kind", "point")
    counter = f'<div class="count">{idx}/{total}</div>' if total > 1 else ""
    if kind == "image":
        body = f'<div class="full" style="background-image:url(\'{url}\');background-position:{focus}"></div>{counter}'
    else:
        photo = (f'<div class="photo" style="background-image:url(\'{url}\');background-position:{focus}">'
                 f'<div class="credit">{credit}</div></div>') if url else ""
        badge = f'<div class="badge">{s["n"]}</div>' if s.get("n") else ""
        sub = f'<div class="sub">{esc(s.get("sub"))}</div>' if s.get("sub") else ""
        txt = f'<div class="body">{esc(s.get("body"))}</div>' if s.get("body") else ""
        swipe = '<div class="swipe">Swipe &rarr;</div>' if kind == "cover" and total > 1 else ""
        foot = ('<div class="foot"><b>Altmed Medical Center</b> · 8551 Rixlew Lane, Manassas · (703) 361-4357</div>'
                f'<div class="src">{esc(source)}</div>')
        body = f"""
        <div class="pill">{esc(series).upper()}</div>{counter}
        <div class="head {kind}">{badge}<div><div class="title">{esc(s.get('title'))}</div>{sub}{txt}</div></div>
        {photo}{swipe}{foot}"""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
    *{{margin:0;padding:0;box-sizing:border-box}}
    body{{width:{W}px;height:{H}px;overflow:hidden;font-family:Montserrat,sans-serif;color:#fff;
      background:linear-gradient(180deg,{top},{bot});position:relative}}
    .pill{{position:absolute;top:56px;left:64px;font-weight:800;font-size:26px;letter-spacing:4px;color:{acc};
      border:3px solid {acc};border-radius:999px;padding:8px 24px}}
    .count{{position:absolute;top:60px;right:64px;font-weight:800;font-size:28px;color:rgba(255,255,255,.7);
      background:rgba(0,0,0,.25);border-radius:999px;padding:8px 20px}}
    .head{{position:absolute;top:150px;left:64px;right:64px;display:flex;gap:28px;align-items:flex-start}}
    .badge{{min-width:120px;height:120px;border-radius:28px;background:{acc};color:{ink};font-family:Anton;
      font-size:86px;display:flex;align-items:center;justify-content:center}}
    .title{{font-weight:900;font-size:68px;line-height:1.06;letter-spacing:-1px}}
    .cover .title{{font-size:84px}}
    .sub{{margin-top:14px;font-weight:800;font-size:44px;line-height:1.15;color:{acc}}}
    .body{{margin-top:24px;font-weight:600;font-size:36px;line-height:1.35;color:rgba(255,255,255,.9)}}
    .photo{{position:absolute;left:64px;right:64px;bottom:170px;height:560px;border-radius:30px;background-size:cover;
      border:5px solid {acc};box-shadow:0 20px 50px rgba(0,0,0,.35)}}
    .cover~.photo,.cta~.photo{{height:720px}}
    .credit{{position:absolute;left:18px;top:14px;font-size:20px;font-weight:600;color:#fff;text-shadow:0 1px 4px rgba(0,0,0,.8)}}
    .swipe{{position:absolute;right:84px;bottom:190px;background:{acc};color:{ink};font-weight:900;font-size:34px;
      padding:14px 30px;border-radius:999px;box-shadow:0 8px 24px rgba(0,0,0,.35)}}
    .foot{{position:absolute;left:64px;right:64px;bottom:84px;font-size:26px;font-weight:600;color:rgba(255,255,255,.85)}}
    .foot b{{color:{acc};font-weight:900}}
    .src{{position:absolute;left:64px;right:64px;bottom:46px;font-size:20px;color:rgba(255,255,255,.55)}}
    .full{{position:absolute;inset:0;background-size:contain;background-repeat:no-repeat;background-color:#fff}}
    </style></head><body>{body}</body></html>"""


def main(job_path):
    job = json.load(open(job_path))
    out_dir = os.path.join(ROOT, "posts", job["id"])
    os.makedirs(out_dir, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        b = pw.chromium.launch(args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": W, "height": H})
        slides = job["slides"]
        files = []
        for i, s in enumerate(slides, 1):
            f = os.path.join(tmp, f"s{i}.html")
            open(f, "w").write(slide_html(s, i, len(slides), job.get("theme", "teal"), job.get("series", ""), job.get("source", ""), tmp))
            pg.goto("file://" + f)
            pg.wait_for_timeout(400)
            out = os.path.join(out_dir, f"slide-{i:02d}.png")
            pg.screenshot(path=out)
            files.append(out)
        b.close()
    # small JPEG copies for posting (Buffer/social apps re-encode anyway)
    for f in files:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-q:v", "3", f[:-4] + ".jpg"], check=True)
        os.remove(f)
    print("\n".join(x[:-4] + ".jpg" for x in files))


if __name__ == "__main__":
    main(sys.argv[1])
