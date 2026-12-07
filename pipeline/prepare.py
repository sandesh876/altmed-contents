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
        shutil.copy(url.replace("file://", ""), dest)
        return
    req = urllib.request.Request(url, headers={"User-Agent": "altmed-contents-render/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        f.write(r.read())


def tts(engine, text, voice, speed, dest):
    s, sr = engine.create(text, voice=voice, speed=speed, lang="en-us")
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
    for i, sc in enumerate(job["scenes"]):
        out = {k: v for k, v in sc.items() if k not in ("vo", "image", "chips", "stamp", "big", "bubble", "minSeconds")}
        vo_text = sc.get("vo", "")
        vo_dur = 0.0
        if vo_text:
            f = f"job/vo{i}.wav"
            vo_dur = tts(engine, vo_text, voice, speed, os.path.join(PUB, f))
            out["vo"] = {"text": vo_text, "file": f, "dur": vo_dur}
        if sc.get("image"):
            img = sc["image"]
            f = f"job/img{i}.jpg"
            fetch(img["url"], os.path.join(PUB, f))
            out["image"] = {"file": f, "credit": img.get("credit", ""), "focus": img.get("focus", "50% 40%")}
        for key in ("stamp", "big", "bubble"):
            if sc.get(key):
                out[key] = {**sc[key], "at": cue_time(sc[key], vo_text, vo_dur)}
        if sc.get("chips"):
            out["chips"] = [{**c, "at": cue_time(c, vo_text, vo_dur)} for c in sc["chips"]]
        out["seconds"] = round(max(float(sc.get("minSeconds", 2.2)), vo_dur + 0.55), 2)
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
    print(json.dumps({"id": job["id"], "seconds": round(total - 1, 1), "scenes": len(scenes)}))


if __name__ == "__main__":
    main(sys.argv[1])
