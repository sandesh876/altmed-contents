# Daily video playbook: Altmed Medical Center

The daily scheduled task follows this file. Edit it here to change how videos are made; the task reads the latest version every run.

**Goal (Mina's words):** grow the social presence, with proper hooks, higher audience retention, and more comments and shares; analyse weekly progress and improve reach and followers.
**Audience:** people in Manassas, Manassas Park, Bristow, Gainesville, Centreville, Woodbridge and Prince William County, Virginia. All times are US Eastern (America/New_York).
**Brand:** always "Altmed Medical Center" (never "AltMed"). Brand hashtag #AltmedMedicalCenter. 8551 Rixlew Lane, Manassas, VA 20109 · (703) 361-4357 · altmedfirst.com · walk-ins welcome Mon–Fri 9 AM–5 PM. Services: https://altmedfirst.com/services.

## Schedule (one video a day, 7 days)

| Day | Pillar | Theme |
| --- | --- | --- |
| Mon | DOT driver explainer | dot |
| Tue | Everyday health / before your visit | teal |
| Wed | Weight and metabolic health | plum |
| Thu | Employer compliance (drug testing, random pools, fleet, workers' comp) | charcoal |
| Fri | Trust and people (why Altmed, clinic FAQ, what a visit is like) | teal |
| Sat | Seasonal or everyday health | teal |
| Sun | DOT / CDL driver | dot |

Post time (Mina's choice, Dec 11): **all three at 4:30 PM Kathmandu = 10:45 UTC**, which is **5:45 AM Eastern** while EST (-05:00, until 2027-03-14) and 6:45 AM Eastern while EDT (-04:00, 2027-03-14 to 2027-11-07). Use dueAt `<tomorrow>T05:45:00-05:00` (or `T06:45:00-04:00` in EDT). Facebook and TikTok publish automatically; **Instagram is a Buffer reminder** (`schedulingType: notification`): Buffer pings Mina's phone and she posts it in the Instagram app with an in-app sound, because app-posted reels got about 9x more Instagram views than Buffer-sent ones (Oct–Dec data).
`ops/weekly-plan.md`, if present, may swap topics within a pillar.

## Steps for each run (build TOMORROW's video)

0. **Setup.** Repo is cloned. Tomorrow = the next calendar day in America/New_York. First, for today, tomorrow and the day after, read any `videos/<id>/buffer.json` and convert leftover `drafts` to scheduled (step 8 rules), earliest due time first, as far as the 10-post queue allows. Then, if `jobs/<tomorrow>-*.json` already exists, don't make a second video: do step 10 and report. Otherwise build tomorrow's video from step 1.
1. **Learn from data.** Read `ops/weekly-plan.md` first: it is the current plan from the weekly review and takes priority for topics, hooks, formats and lengths. Buffer org `6b117114f5faa2233385b645`; channels Facebook `6b1171758541f09ecb2fede1`, Instagram `6b1171a68541f09ecb2fefa3`, TikTok `6b1172318541f09ecb2ff49b`. Pull the last 14 days with `list_posts` (`includeMetrics: true`, status sent). Watch time and shares are the main signals, then saves and comments. Append 2–4 dated lines to `ops/insights.md`: what worked and what to change. (The weekly review task writes `ops/weekly-plan.md`; don't overwrite it.)
2. **Pick the topic.** Use tomorrow's pillar, a service from altmedfirst.com/services, and what locals search now. Check Google autocomplete / People also ask with WebSearch, e.g. "<topic> Manassas", "<topic> near me", "do I need ... for DOT physical". Use Semrush keyword data only if it has API units. Favour questions people actually ask, plus seasonal hooks and observance days. Never repeat a topic or hook from the last 30 rows of `ops/history.csv`.
3. **Research and write.** Every fact comes from CDC, MedlinePlus, FMCSA/DOT, NIH, FDA or another official source. Open the page (WebFetch) and keep its URL. No diagnosis, no dosing, no individual advice, no guarantees, no before/after weight claims, no prices unless on altmedfirst.com. Addiction topics: blog and search only, not this video series.
   - **Hook:** the payoff is in scene 1's headline (frame 0 is the cover): a number, a yes/no answer or a surprising fact, plus a local or personal angle ("DOT physical next week?").
   - **Format follows the topic.** A real step-by-step process gets `steps` = its true count with step badges. A single rule, myth vs fact (`stamp`), a number reveal (`big`), a question someone asks (`bubble`), a checklist (`graphic: checklist`, good for saves) or a quote from an official source (`graphic: quote`) get `steps: 0`. Use 3–7 scenes, 20–45 s total. One idea per scene, VO lines of 6–16 words.
   - **Voice: always `af_heart` at speed 1.05** (the prediabetes video voice; Mina's choice on Dec 7). Don't change voice or speed unless `ops/weekly-plan.md` says so. The renderer fixes how brand words are spoken ("Altmed" is said "Alt-Med"; see `SAY` in `pipeline/prepare.py`, and add to it if another word is misread), so write "Altmed Medical Center" normally. Vary the layout and overlays day to day.
   - **Motion first:** give most scenes a `video` with a short, concrete stock-video search query that matches the line ("truck driver highway", "nurse taking blood pressure", "woman reading prescription label", "healthy breakfast table"). Aim for at least 3 clip scenes per video. ALWAYS also give the same scene an Unsplash `image` as the fallback. Clips come from Pixabay (or Pexels) when the repo has that API key as a secret. Without one, the fallback photos are used automatically.
   - Photos: Unsplash connector only (free licence). `search_photos` with `plus: none`, `content_filter: high`, portrait. One photo per scene, relevant to the line, no recognisable patient-looking close-ups implying a diagnosis. Call `download_asset` for each photo used. Use `urls.regular` (append `&w=1080` if missing) and credit "Photo: <name> / Unsplash". Never use Getty or Shutterstock (paid).
4. **Write the job** `jobs/<tomorrow>-<slug>.json` in the format in `README.md`, including the `post` block:
   - `facebook`: 80–150 words, the answer in the first line, a short list, a local line (Manassas / Prince William County), phone + "book at altmedfirst.com", a share prompt, max 5 hashtags.
   - `instagram`: answer first, "save this" line, a keyword-rich local line, max 5 hashtags.
   - `tiktok`: one line + max 5 hashtags. `tiktok_title`: max 60 characters, searchable phrasing.
   - `first_comment`: a question that invites replies + address/phone (Mina pins it by hand; Buffer's plan can't auto-comment).
   - `google_business`: 60–120 words, no hashtags (Mina posts it by hand).
   - `sources`: the URLs used.
   - Hashtags: 1–2 topic, 1–2 local (#ManassasVA, #PrinceWilliamCounty, #NorthernVirginia, #NoVA), plus #AltmedMedicalCenter. No more than 5.
   Then commit and push to `main`. This starts the **Render videos** GitHub Action.
5. **Wait for the render.** Poll every 30 s, for up to 15 min: `git pull`, until `videos/<id>/meta.json` exists. If `ok` is false, read `videos/<id>/render.log`, fix the job (often a bad image URL: swap the photo), delete `videos/<id>/` and push again, once. If it still fails, report and stop.
   Look at `videos/<id>/cover.png` and `videos/<id>/sheet.jpg`. If headline text is cut off or overlaps, shorten `l1`/`l2`. If a clip doesn't match its line (wrong subject, logos or text, anything that looks like a real patient's private moment, or anything inappropriate), change that scene's query to something more specific, or drop `video` to use the photo. Then delete `videos/<id>/` and re-render, once.
6. **Host.** The video URL for Buffer (called "secure_url" below) is `https://raw.githubusercontent.com/sandesh876/altmed-contents/main/videos/<id>/reel.mp4`. Check it with `curl -sI` (HTTP 200, content-length matches the file). Buffer fetches it again at publish time, so a reel must stay in the repo until all its posts are sent (step 10 removes it after that).
7. **Quality gate.** Schedule only if ALL are true: meta.json ok; every fact traced to a source in `post.sources`; captions use "Altmed Medical Center" and max 5 hashtags; nothing from the "No ..." list in step 3. Otherwise create the posts as drafts (`saveToDraft: true`) and say why in step 9.
8. **Schedule in Buffer.** First `list_posts` status scheduled: the plan allows 10 scheduled posts, so if 3 more would exceed it, schedule Instagram, then TikTok, then Facebook as far as fits and leave the rest as drafts.
   If `videos/<id>/buffer.json` lists draft IDs under `drafts` for this job, convert only those with `edit_post`, ALWAYS passing both `mode: customScheduled` and `dueAt` in the same call (an edit without them drops the draft into Buffer's default queue slot at a wrong time). If Buffer refuses an edit, create a new scheduled post instead and note the old draft in buffer.json under `stale_drafts_to_delete_by_hand`. Otherwise `create_post` with `schedulingType: automatic` (Instagram: `notification`), `mode: customScheduled`, the video asset (`url` = secure_url, `metadata.thumbnailOffset: 0`) and:
   - Facebook: `metadata.facebook.type: "reel"`, text = post.facebook, dueAt tomorrow at the post time above.
   - Instagram: `metadata.instagram: {type: "reel", shouldShareToFeed: true, isAiGenerated: true, geolocation: {id: "301293043333997", text: "Altmed Medical Center"}}` (the clinic's Facebook page location in Manassas, VA; also add it when converting an Instagram draft), text = post.instagram, `schedulingType: notification` (a reminder for Mina), dueAt at the post time above. Check the returned post shows the geolocation; if Buffer rejects it, retry once without it, schedule anyway and say so in the report.
   - Facebook and TikTok have no location field in Buffer: name Manassas, VA (and Prince William County where it fits) in the caption, keep #ManassasVA among the 5 hashtags, and put "Manassas" or "Manassas VA" in `tiktok_title` when it reads naturally.
   - TikTok: `metadata.tiktok: {title: post.tiktok_title, isAiGenerated: true}`, text = post.tiktok, dueAt at the post time above.
   Do not set firstComment (the free plan rejects it). Check each result's status is `scheduled`. If one is refused, retry once, then save it as a draft. Never publish now. Never touch posts this job didn't create.
   Write `videos/<id>/buffer.json` (post IDs, status, dueAt, secure_url). Append a row to `ops/history.csv`: `date,pillar,theme,topic,hook,format,seconds,voice,id`. Commit and push.
9. **Report** with SendUserMessage (if available) in under 100 words: tomorrow's topic and hook, format and length, one line on what the data showed, and either "Scheduled for 4:30 PM Kathmandu (5:45 AM Eastern): Facebook + TikTok automatic, Instagram as a reminder for Mina to post in the app" or what was drafted and why. Add the first comment to pin and the Google Business text to post by hand. Send `videos/<id>/cover.png` and `reel.mp4` with SendUserFile.
   If something blocked the run (connector gone, render failing twice, push refused), say exactly what in one message.
10. **Clean up posted videos.** `list_posts` with status `sent` for the last 14 days. For each `videos/*/buffer.json` whose every post ID (scheduled and drafts) shows as sent, `git rm` that folder's `reel.mp4`. Keep the small files (job.json, cover.png, sheet.jpg, meta.json, buffer.json) as the record, and set `"status": "sent"` in buffer.json. Commit "Clean up posted videos" and push. Never remove a reel that has any post not yet sent, and never rewrite git history or force-push.
