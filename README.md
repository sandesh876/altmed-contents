# Altmed Medical Center: short-video pipeline

Daily educational shorts for Facebook, Instagram and TikTok, made from a job file.

**How it works**

1. A daily Claude scheduled task researches a topic, picks free Unsplash photos, writes the script and captions, and commits `jobs/<id>.json`.
2. The **Render videos** GitHub Action (`.github/workflows/render.yml`) runs on that push: it makes the voiceover (Kokoro TTS), downloads the photos, renders with Remotion (`template/`) and commits `videos/<id>/reel.mp4`, `cover.png` (frame 0, which is also the in-app thumbnail) and `meta.json` (loudness and duration checks).
3. The task schedules the reel in Buffer using its public GitHub link `https://raw.githubusercontent.com/sandesh876/altmed-contents/main/videos/<id>/reel.mp4`. Once every post of a video has been published, the daily task deletes its `reel.mp4`.

Render locally: `KOKORO_DIR=<model dir> bash pipeline/render.sh jobs/<id>.json` (set `CHROME_PATH` to use an installed Chrome).

## Job file

```json
{
  "id": "2026-12-09-a1c-numbers",          // date-slug, unique; becomes videos/<id>/
  "theme": "plum",                          // dot (navy/gold, drivers) · teal (patients) · charcoal (employers) · plum (weight/metabolic)
  "series": "Know your numbers",            // top label
  "steps": 0,                               // >0 shows a numbered tracker and step badges; 0 shows a pill label
  "source": "Source: CDC · General info, not medical advice",
  "voice": "af_heart",                      // house voice: af_heart at speed 1.05. Spoken-word fixes ("Altmed" -> "Alt-Med") live in SAY in pipeline/prepare.py
  "speed": 1.05,
  "checklist": { "title": "...", "items": ["..."] },   // used by a scene with "graphic": "checklist"
  "scenes": [
    {
      "l1": "5.7% on your A1C?", "l2": "That's prediabetes.",   // headline: line 1 white, line 2 accent
      "step": 1,                                               // only when steps > 0
      "vo": "Voiceover line for this scene.",                  // scene length = voice length + 0.55 s
      "video": { "query": "doctor checking blood pressure" },        // stock clip by search: Pixabay (PIXABAY_API_KEY secret), then Pexels (PEXELS_API_KEY); or {"pexels_id": 123}; or {"url": "<direct .mp4>", "credit": "..."}
      "image": { "url": "https://images.unsplash.com/...", "credit": "Photo: Name / Unsplash", "focus": "50% 40%" },   // photo; also the fallback if no clip is found
      "chips":  [{ "text": "Normal: under 5.7%", "cue": "normal", "tone": "green" }],   // tone: white | accent | green | red
      "big":    { "text": "5.7%", "sub": "prediabetes starts here", "cue": "prediabetes" },
      "stamp":  { "text": "Myth", "cue": "myth", "tone": "red" },
      "bubble": { "text": "Do I need to fast?", "cue": "ask" },
      "graphic": "checklist",                                  // or "quote" with "quote": {"text", "by"}
      "minSeconds": 2.2
    }
  ],
  "end": { "l1": "Know your number.", "l2": "Ask for an A1C.", "cta": "Walk-ins welcome", "vo": "Altmed Medical Center in Manassas." },
  "post": { "...": "captions, hashtags, first comment, schedule: read by the scheduled task, ignored by the renderer" }
}
```

`cue` = the word in the scene's voiceover where the overlay appears (or give `"at"` in seconds). The first scene shows its headline fully at frame 0, so the payoff is on screen before anyone scrolls.

Clips: Pixabay or Pexels (free stock video). Credits are recorded in the job and `clips.json` but not shown on screen (none of Unsplash, Pixabay or Pexels requires attribution; set `"showCredits": true` in a job to show them). The render picks the first portrait HD clip for the scene's query, never reusing a clip within a video, and slows it (down to 0.5×) if it is shorter than the scene. `videos/<id>/sheet.jpg` (a frame every 1.5 s) and `clips.json` show what was picked.
Photos: Unsplash (free for commercial use; attribution not required) or Altmed's own `media/library`. Music: generated per video by `pipeline/music.py` (original, no licence needed). Voice: AI (label posts as AI-generated where the platform asks).
