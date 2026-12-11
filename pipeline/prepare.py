"""Turn a job file (jobs/<id>.json) into render-ready assets + Remotion props.

Usage: python pipeline/prepare.py jobs/<id>.json
Writes template/public/job/* (images, voice, music) and template/props.json.
Needs: kokoro-onnx, soundfile, numpy; KOKORO_DIR with kokoro-v1.0.onnx + voices-v1.0.bin.
"""
import json, os, re, shutil, sys, urllib.request
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "template", "public")
JOBDIR = os.path.join(PUB, "job")
MODEL_DIR = os.environ.get("KOKORO_DIR", os.path.join(ROOT, ".kokoro"))

DEFAULTS = {
    "footer": "8551 Rixlew Lane, Manassas, VA · altmedfirst.com",
    "phone": "(703) 361-4357",
    "disclaimer": "General health education, not medical advice.",
    "steps": 0,
    "source": "",
}


def word_times(text, dur):
    words = text.split()
    w = [len(re.sub(r"[^a-z0-9']", "", x, flags=re.I)) + 2 + (3 if re.search(r"[.,?!:;]$", x) else 0) for x in words]
    tot = sum(w) or 1
    acc, out = 0, []
    for word, wt in zip(words, w):
        out.append((word, acc / tot * dur * 0.97))
        acc += wt
    return out


def cue_time(item, vo_text, vo_dur):
    """Return seconds into the scene when an overlay should appear."""
    if "at" in item:
        return float(item["at"])
    cue = (item.get("cue") or "").lower().strip()
    if cue and vo_text:
        for word, t in word_times(vo_text, vo_dur):
            if re.sub(r"[^a-z0-9']", "", word.lower()).startswith(re.sub(r"[^a-z0-9']", "", cue)):
                return round(t + 0.1, 2)
    return 0.6


def fetch(url, dest):
    if not url.startswith("http"):
        path = url.replace("file://", "")
        if not os.path.isabs(path):  # repo-relative, e.g. media/library/clip.mp4
            path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), path)
        shutil.copy(path, dest)
        return
    req = urllib.request.Request(url, headers={"User-Agent": "altmed-contents-render/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        f.write(r.read())


def probe_duration(path):
    import subprocess
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def pexels_pick(query, min_seconds, used):
    """Search Pexels for a portrait clip; return (url, credit, id) or None."""
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return None
    from urllib.parse import quote
    for orient in ("portrait", ""):
        url = f"https://api.pexels.com/videos/search?query={quote(query)}&per_page=20&size=medium" + (f"&orientation={orient}" if orient else "")
        req = urllib.request.Request(url, headers={"Authorization": key, "User-Agent": "altmed-contents-render/1.0"})
        try:
            data = json.load(urllib.request.urlopen(req, timeout=30))
        except Exception as e:
            print("pexels search failed:", e, file=sys.stderr)
            return None
        for v in data.get("videos", []):
            if v["id"] in used or v.get("duration", 0) < min(min_seconds * 0.6, 6):
                continue
            files = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and f.get("width") and f.get("height")]
            files = [f for f in files if 540 <= min(f["width"], f["height"]) <= 1440]
            if not files:
                continue
            files.sort(key=lambda f: (f["height"] < f["width"], abs(min(f["width"], f["height"]) - 1080)))
            used.add(v["id"])
            return files[0]["link"], f"Video: {v['user']['name']} / Pexels", v["id"]
    return None


def pixabay_pick(query, min_seconds, used):
    """Search Pixabay videos; return (url, credit, id) or None."""
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return None
    from urllib.parse import quote
    print(f"pixabay: searching '{query}'", file=sys.stderr)
    url = f"https://pixabay.com/api/videos/?key={key}&q={quote(query[:100])}&per_page=50&safesearch=true&video_type=film&order=popular"
    try:
        data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "altmed-contents-render/1.0"}), timeout=30))
    except Exception as e:
        print("pixabay search failed:", e, file=sys.stderr)
        return None
    print(f"pixabay: {len(data.get('hits', []))} hits for '{query}'", file=sys.stderr)
    words = [w for w in re.findall(r"[a-z]+", query.lower()) if len(w) > 2]
    best = None
    for rank, h in enumerate(data.get("hits", [])):
        if h["id"] in used or h.get("duration", 0) < min(min_seconds * 0.6, 6):
            continue
        tags = h.get("tags", "").lower()
        match = sum(1 for w in words if w in tags or w.rstrip("s") in tags)
        need = len(words) if len(words) <= 2 else len(words) - 1
        if words and match < need:
            continue
        vids = h.get("videos", {})
        f = next((vids.get(k) for k in ("medium", "small") if (vids.get(k) or {}).get("url")), None)
        if not f:
            continue
        portrait = f["height"] > f["width"]
        score = (-match, 0 if portrait else 1, rank)
        if best is None or score < best[0]:
            best = (score, f["url"], f"Video: {h.get('user', 'Pixabay')} / Pixabay", h["id"], tags)
    if not best:
        return None
    used.add(best[3])
    print(f"pixabay: picked {best[3]} tags='{best[4]}'", file=sys.stderr)
    return best[1], best[2], best[3]


def pexels_by_id(vid):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return None
    req = urllib.request.Request(f"https://api.pexels.com/videos/videos/{vid}", headers={"Authorization": key, "User-Agent": "altmed-contents-render/1.0"})
    v = json.load(urllib.request.urlopen(req, timeout=30))
    files = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and f.get("width")]
    files.sort(key=lambda f: (f["height"] < f["width"], abs(min(f["width"], f["height"]) - 1080)))
    return files[0]["link"], f"Video: {v['user']['name']} / Pexels", v["id"]


# How words should be SPOKEN (captions keep the normal spelling).
SAY = [
    (r"(?i)\baltmedfirst\.com\b", "Alt-Med first dot com"),
    (r"(?i)\baltmed\b", "Alt-Med"),
    (r"\bPWC\b", "Prince William County"),
    (r"\bFMCSA\b", "F M C S A"),
    (r"\bCDL\b", "C D L"),
    (r"\bGLP-1\b", "G L P one"),
]


def spoken(text):
    for pat, rep in SAY:
        text = re.sub(pat, rep, text)
    return text


def tts(engine, text, voice, speed, dest):
    s, sr = engine.create(spoken(text), voice=voice, speed=speed, lang="en-us")
    a = np.abs(s)
    idx = np.where(a > 0.01)[0]
    if len(idx):
        s = s[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.1 * sr)]
    sf.write(dest, s, sr)
    return round(len(s) / sr, 3)


def main(job_path):
    job = json.load(open(job_path))
    shutil.rmtree(JOBDIR, ignore_errors=True)
    os.makedirs(JOBDIR)
    from kokoro_onnx import Kokoro
    engine = Kokoro(os.path.join(MODEL_DIR, "kokoro-v1.0.onnx"), os.path.join(MODEL_DIR, "voices-v1.0.bin"))
    voice = job.get("voice", "af_heart")
    speed = float(job.get("speed", 1.05))

    scenes = []
    used_clips, clips_log = set(), []
    print("clip keys:", "PIXABAY set" if os.environ.get("PIXABAY_API_KEY") else "PIXABAY missing",
          "/", "PEXELS set" if os.environ.get("PEXELS_API_KEY") else "PEXELS missing", file=sys.stderr)
    for i, sc in enumerate(job["scenes"]):
        out = {k: v for k, v in sc.items() if k not in ("vo", "image", "video", "chips", "stamp", "big", "bubble", "minSeconds")}
        vo_text = sc.get("vo", "")
        vo_dur = 0.0
        if vo_text:
            f = f"job/vo{i}.wav"
            vo_dur = tts(engine, vo_text, voice, speed, os.path.join(PUB, f))
            out["vo"] = {"text": vo_text, "file": f, "dur": vo_dur}
        seconds = round(max(float(sc.get("minSeconds", 2.2)), vo_dur + 0.55), 2)
        clip = None
        if sc.get("video"):
            v = sc["video"]
            try:
                if v.get("url"):
                    clip = (v["url"], v.get("credit", ""), None)
                elif v.get("pixabay_id"):
                    key = os.environ.get("PIXABAY_API_KEY")
                    d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://pixabay.com/api/videos/?key={key}&id={v['pixabay_id']}", headers={"User-Agent": "altmed-contents-render/1.0"}), timeout=30))
                    h = d["hits"][0]; f = h["videos"].get("medium") or h["videos"]["small"]
                    clip = (f["url"], f"Video: {h.get('user', 'Pixabay')} / Pixabay", h["id"])
                elif v.get("pexels_id"):
                    clip = pexels_by_id(v["pexels_id"])
                elif v.get("query"):
                    clip = pixabay_pick(v["query"], seconds, used_clips) or pexels_pick(v["query"], seconds, used_clips)
            except Exception as e:
                print(f"scene {i}: video lookup failed: {e}", file=sys.stderr)
                clip = None
            if clip:
                f = f"job/clip{i}.mp4"
                fetch(clip[0], os.path.join(PUB, f))
                d = probe_duration(os.path.join(PUB, f)) - float(v.get("start", 0))
                rate = max(0.5, min(1.0, d / seconds)) if d > 0 else 1.0
                credit = v.get("credit") or clip[1]
                out["image"] = {"file": f, "credit": credit if job.get("showCredits") else "", "focus": v.get("focus", "50% 50%"),
                                "video": True, "rate": round(rate, 3), "start": float(v.get("start", 0))}
                clips_log.append({"scene": i, "source": clip[0][:120], "id": clip[2], "credit": credit, "rate": rate})
            elif not sc.get("image"):
                print(f"scene {i}: no clip found and no fallback image", file=sys.stderr)
                sys.exit(2)
            else:
                print(f"scene {i}: no clip, using fallback image", file=sys.stderr)
        if sc.get("image") and not clip:
            img = sc["image"]
            f = f"job/img{i}.jpg"
            fetch(img["url"], os.path.join(PUB, f))
            out["image"] = {"file": f, "credit": img.get("credit", "") if job.get("showCredits") else "", "focus": img.get("focus", "50% 40%")}
        for key in ("stamp", "big", "bubble"):
            if sc.get(key):
                out[key] = {**sc[key], "at": cue_time(sc[key], vo_text, vo_dur)}
        if sc.get("chips"):
            out["chips"] = [{**c, "at": cue_time(c, vo_text, vo_dur)} for c in sc["chips"]]
        out["seconds"] = seconds
        scenes.append(out)

    end = dict(job.get("end", {"l1": "Questions?", "l2": "Walk in or call."}))
    end_seconds = 3.0
    if end.get("vo"):
        f = "job/vo_end.wav"
        d = tts(engine, end["vo"], voice, speed, os.path.join(PUB, f))
        end["vo"] = {"text": end["vo"], "file": f, "dur": d}
        end_seconds = max(end_seconds, d + 0.9)
    end["seconds"] = round(end_seconds, 2)

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import music
    total = sum(s["seconds"] for s in scenes) + end["seconds"] + 1
    music.make(os.path.join(JOBDIR, "music.wav"), total, seed=job["id"])

    props = {**DEFAULTS, **{k: v for k, v in job.items() if k in ("theme", "series", "steps", "source", "footer", "phone", "disclaimer", "checklist")},
             "music": "job/music.wav", "scenes": scenes, "end": end}
    json.dump(props, open(os.path.join(ROOT, "template", "props.json"), "w"), indent=1)
    json.dump(clips_log, open(os.path.join(ROOT, "template", "clips.json"), "w"), indent=1)
    print(json.dumps({"id": job["id"], "seconds": round(total - 1, 1), "scenes": len(scenes)}))


if __name__ == "__main__":
    main(sys.argv[1])
