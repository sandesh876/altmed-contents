#!/usr/bin/env bash
# Render one job: bash pipeline/render.sh jobs/<id>.json
# Output: videos/<id>/reel.mp4 (1080x1920, H.264, AAC, loudness-normalised) and videos/<id>/cover.png
set -euo pipefail
JOB="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ID="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["id"])' "$JOB")"
OUT="$ROOT/videos/$ID"
mkdir -p "$OUT"
python3 "$ROOT/pipeline/prepare.py" "$JOB"
cd "$ROOT/template"
BROWSER_ARGS=()
if [ -n "${CHROME_PATH:-}" ]; then BROWSER_ARGS=(--browser-executable="$CHROME_PATH"); fi
npx remotion render src/index.ts Short "$OUT/raw.mp4" --props=props.json --codec=h264 --crf=18 --log=error "${BROWSER_ARGS[@]}"
npx remotion still src/index.ts Short "$OUT/cover.png" --props=props.json --frame=0 --log=error "${BROWSER_ARGS[@]}"
ffmpeg -v error -y -i "$OUT/raw.mp4" -c:v copy -af "loudnorm=I=-15:TP=-1.5:LRA=11" -c:a aac -b:a 192k -ar 48000 -brand mp42 -movflags +faststart "$OUT/reel.mp4"
rm -f "$OUT/raw.mp4"
# Quality checks: audio present and audible, duration sane
python3 - "$OUT" <<'PY'
import json, re, subprocess, sys
out = sys.argv[1]
reel = f"{out}/reel.mp4"
err = subprocess.run(["ffmpeg", "-hide_banner", "-i", reel, "-af", "volumedetect", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
m = re.search(r"mean_volume:\s*(-?[\d.]+)", err)
mean = float(m.group(1)) if m else -99.0
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", reel], capture_output=True, text=True).stdout.strip() or 0)
ok = mean > -40 and 8 < dur < 90
json.dump({"mean_volume_db": mean, "duration_s": round(dur, 2), "ok": ok}, open(f"{out}/meta.json", "w"), indent=1)
print("checks", mean, dur, ok)
sys.exit(0 if ok else 1)
PY
# Contact sheet for review (one frame every 1.5 s) and the clip log
ffmpeg -v error -y -i "$OUT/reel.mp4" -vf "fps=1/1.5,scale=216:-1,tile=8x3" -frames:v 1 "$OUT/sheet.jpg" || true
cp "$ROOT/template/clips.json" "$OUT/clips.json" 2>/dev/null || true
cp "$JOB" "$OUT/job.json"
