# Bad Tienda de Hoy · learnings (running record)

Every weekly review adds a section. Keep what we learned, why we think so, and what we test next, so we never re-test
something without a reason.

## Starting point (2026-11-24)

- **Accounts:** brand 8343092 connected on TikTok ("Codigo Bad"), Instagram + Threads (@usacodigobad), Facebook, YouTube.
  All new: 0 followers, 0 posts, no history in Metricool.
- **Best times (proxy):** the new brand has no audience data yet, so the schedule uses the owner's closest channel, La Tiendita
  Bad (Spanish item shop, brand 7065085), from Metricool's best-time-to-post, Central time:
  - Instagram: weekdays 10 AM-12 PM (peak 10 AM) and a second peak at 6 PM; weekends much lower.
  - Facebook: 10 AM-12 PM peak, steady through 6 PM.
  - YouTube: afternoon, 2-5 PM peak (4 PM highest).
  - TikTok: 10 AM, 12 PM and 6 PM peaks; Tue-Thu strongest, Sat-Sun weakest.
  - The shop resets at 6 PM CST, which is also an audience peak on TikTok, Instagram and Facebook, so the daily shop video
    goes out at 6:40 PM CST (40 min after the reset). Threads conversation posts take the midday peak (12:15 PM).
  - Re-check with the brand's own best-time data once it has ~2 weeks of posts.
- **What sets this channel apart from its sisters:** the voz-3 host. BAD ROYALE dropped its voice for music-only reels on
  2026-11-24; this channel keeps a voice, which makes it a natural comparison for the owner.
- **Music:** original, synthesized each day (brand/_shared/video/music.py, style "bounce", new melody per day), so there's no
  rights risk and no repeated audio.

## Next tests (one per week)

1. E1 (Nov 25-Dec 1): opening hook, greeting vs. the bundle-saving stat.
2. E2 (Dec 2-8): post time, 6:40 PM vs. 8:15 PM CST.
3. CTA placement: code only at the end vs. one early mention ("…y si te gusta, código BAD").
4. Music style: bounce vs. house vs. trap (the same rotation idea as BAD ROYALE's audio lab).
5. Second daily format at the 11:30 AM peak ("Se va hoy": the 3 priciest items leaving tonight), once the shop video is stable.
6. Video length: 62 s vs. a 35 s cut (6 items).

## 2026-11-27 (DAY run, early signals, not a decision)
- YouTube Shorts carry the brand so far: shop Nov 25 1,021 views, Lote del día Bandada 932, shop Nov 26 391 (avg view 8-11 s); subscribers 7.
- Instagram: Lote del día reels ~110 views and ~52% skip vs shop reels 13-33 views and 62-69% skip. The single-bundle opening holds better on IG.
- TikTok: every VIDEO shows playCount 0 on TikTok's own public page (public, not private) with penaltyContext status 102 / tns 102 ("reviewed": "0"); the welcome PHOTO post (no penalty, auto-added music) has 40 plays. Account has 0 followers. Cause not visible from outside; owner to check TikTok app > Settings > Account > Account status and a video's analytics. Not changing the branded-content (commercialContentThirdParty) or AI label settings without the owner, since they are disclosure choices.

## Week 1 · 2026-11-24 → 2026-11-30 (WEEKLY review 2026-11-30)
**Experiment E1-hook → winner: `stat`** ("¡Ojo! Hoy te puedes ahorrar X monedas… mira esto.").
Instagram shop reels, 3 per variant: skip rate stat 54.7% vs greet 64.0% (14.5% better; stat lower in all 3 back-to-back
pairs), views stat 91.7 vs greet 84.7 (not worse). Avg watch was mixed (mean greet 7.9 s vs stat 7.1 s, pulled up by one
15.5 s greet reel; medians stat 7.3 s vs greet 5.8 s). Why we think it works: the number is a concrete promise in the first
second; the greeting asks the viewer to wait. Default hook is now `stat` from Dec 2.
Caveats: TikTok could not be measured (0 plays on every video); YouTube data in Metricool stops at Nov 26; the Nov 30 reel
had < 72 h.

**What else the week showed (observations, not tests):**
- Lote del día (11:30 AM, one bundle) beats the shop short on Instagram: 108-169 views and 42-53% skip vs shop 16-140 views
  and 52-71% skip. Best IG reel: Botín de la cosecha spot (169 views); lowest skip: El asombroso circo digital (41.7%, 10.5 s).
- Facebook only moves on the 11:30 AM spots (circo digital 187, Botín 133); evening shop reels get 0-29. Time of day may
  matter more on FB than the hook.
- YouTube Shorts were the biggest reach early (shop Nov 25: 1,021 views, Bandada spot: 932) but Metricool stopped reporting
  YouTube after Nov 26, so the week can't be compared there yet.
- Threads: 1-3 views per post, no replies recorded. Questions aren't getting traction yet with ~0 followers.
- TikTok: every video 0 plays with TikTok penalty status 102 (photo post: 50). Owner asked to check Account status.
- Production: 4 of 7 shop builds needed one fix (TTS "loto", overlong line, repeated OG lines, "trece"→"tres" in the long
  video). Fixed in code: "Y el lote de…", OG wording rotation, shorter leaving-OG line, bundle_name/lote_de, counts_ok QA.

**Next tests (queue, one variable per week):**
- E2-time (Dec 2-8, scheduled): shop short right after the reset (6:40 PM CST) vs later (8:15 PM CST).
- E3 candidate (Dec 9-15): shop short opening frame: the bundle "hero" card first (like Lote del día) vs the 3-card intro,
  since the single-bundle format holds IG viewers better. Needs a template variant before it can run.
- Candidate (owner decision, not scheduled): one TikTok test with the branded-content toggle off, if TikTok's Account status
  shows nothing; the disclosure stays in the caption (#EpicPartner).

## 2026-12-01 (DAY run, YouTube data back)
- YouTube Shorts are the brand's engine: every Short from Nov 25-29 has 586-1,182 views (Lote del día 835-1,182; shop
  586-1,080; avg view 7-17 s), subscribers 12. The two long videos have 13 and 1 views: long-form isn't finding viewers yet
  (new channel, little search traffic). Keep the Wed/Sat long video (owner asked for long-form) but watch it; idea for the
  weekly review: test a shorter long video (8 bundles, ~3 min) or a Shorts-style title.
- Lote del día queue: most bundles last 4-5 days, so a 7-day queue keeps running out; the target is now "up to 7, never
  fewer than 3" (PLAYBOOK 2b).

## Week 2 · 2026-12-01 → 2026-12-07 (WEEKLY review 2026-12-07)
Numbers: Metricool, read 2026-12-07 09:30 CT. Posts from Dec 5-7 are under 72 h; YouTube per-video data stops at Dec 4.

**Experiment E2-time (6:40 PM vs 8:15 PM CST) → no decision yet.** The rule needs 3 videos per variant; "late" has 2
(Dec 3 was excluded, the make-up post went out at 1 PM). Instagram so far: evening Dec 2/4/6 = 108/118/136 views, skip
44.1/43.9/42.6%; late Dec 5/7 = 18 and 130 views, skip 75.0% and 37.6% (Dec 7 only ~13 h old). Facebook evening 13/21/58,
late 16/22. The two late videos are the week's worst and almost its best shop reel, so time alone doesn't explain the Dec 5
flop (see "stuck reels" below). Dec 8 (evening) and Dec 9 (late) finish the test; decide at the Dec 14 review. If the slot
changes, it starts Dec 17 so it doesn't land in the middle of E3.

**What the week showed (observations, not tests):**
- The `stat` hook is holding: shop reels that got distribution had 37.6-57.0% skip (week 1: 52-71%). Dec 7's 37.6% is the
  lowest shop skip so far, Dec 7 also has the most interactions on a shop reel (5).
- Lote del día is still the strongest format on Instagram: 115-159 views, skip 36.0-43.2% (best: Sombrero de paja, 159;
  lowest skip: Lil' Uzi Vert, 36.0%). On YouTube it out-does the shop short too (spots 805-1,155 vs shop 150-900; the best
  is the Dec 1 spot with 1,155 views and 15 likes, the most likes on the channel).
- "Stuck" Instagram shop reels: 4 of 14 shop reels stopped at 16-29 reach (Nov 25, Nov 26, Dec 1, Dec 5), all with skip
  >= 51.7%. They happen on both hooks and both post times, so it looks like Instagram's first test audience swiping early,
  not the slot. Worth watching whether the opening frame (3 small cards) is the common factor → E4 candidate below.
- Facebook is spiky: 2 posts above 180 (Dec 1 and Dec 6 spots), the rest 3-58. Both big ones are 11:30 AM spots again.
- Threads: shop posts get 5-12 views, conversation questions 1-2 views and 0 replies all week (0 followers). Keep them
  short and easy; no change until the account has followers.
- TikTok: every video since Nov 26 has 0-2 plays (only the first ever video got 60). Still waiting on the owner's TikTok
  Account status check.
- Long YouTube videos: Dec 2 has 2 views, Nov 25 13, Nov 28 1. Shorts bring the subscribers.
- Followers (Metricool evolution values): YouTube 12 → 20 (+8), Instagram 1 (+0), TikTok 0, Threads 0, Facebook not returned.
- Broken and fixed: `metrics_update.py` cut the `?v=ID` off YouTube URLs, so every YouTube row matched the same record:
  rows after Dec 1 were never written and shop Nov 30 held another video's numbers (1,084 instead of 650). Fixed today;
  all 22 YouTube rows re-read.
- Production: 4 of 4 shop builds (Dec 4-7) needed one or more lines re-voiced (names and "quinientas"); `shop.py fix`
  makes this a ~1 min step. The Lote del día CTA now spells the code ("be, a, de") and Whisper hears BAD in it.

**Next tests (queue, one variable per week):**
- E2-time: finishes Dec 9, decision Dec 14.
- E3-music (Dec 10-16, scheduled in experiments.json): shop short with the house beat vs the current bounce beat, same
  bpm 116, same voice and cards. Measure: IG skip rate and avg watch at 72 h, views not worse.
- E4 candidate (Dec 17-23): shop opening frame, the big bundle "hero" card first (like Lote del día) vs the 3-card intro,
  aimed at the stuck reels. Needs a template variant before it can run.
- Candidate: long YouTube video at 8 bundles (~3 min) with a Shorts-style title vs the 10-bundle 4.5 min version.
- Candidate (owner decision, not scheduled): one TikTok test with the branded-content toggle off, if TikTok's Account status
  shows nothing; the disclosure stays in the caption (#EpicPartner).

## Week 3 · 2026-12-07 → 2026-12-14 (WEEKLY review 2026-12-14)
Numbers: Metricool, read 2026-12-14 09:30 CT (current totals). YouTube per-video data stops around Dec 11; posts from
Dec 12-14 are under 72 h.

**Experiment E2-time (6:40 PM vs 8:15 PM CST) → no winner, re-test as E4-time.** Evening Dec 2/4/6/8 vs late Dec 5/7/9
(Dec 3 excluded). Total views per video: late 1,087 vs evening 817 (+33%), all from YouTube: late 910/1,061/893 vs evening
602/326/1,018/627 (+48%). Facebook went the other way (late 33 vs 45), and Instagram's mean is lower for late only because
the Dec 5 reel got stuck at 16 reach (medians 130 vs 127 views, skip 37.2% vs 42.6%). Our rule needs "not worse on views",
so no winner: 6:40 PM stays. YouTube is where the subscribers come from and +48% is the biggest gap we've measured, so
E4-time (Dec 17-23) runs the same question again with the order flipped (late 17/19/21/23, evening 18/20/22); the Dec 28
review reads both rounds together, 7 videos per slot.

**Experiment E3-music (bounce vs house) → too early, decide Dec 21.** Past ~60 h: bounce Dec 10/12 skip 38.4/42.7%,
avg watch 10.6/10.4 s; house Dec 11/13 skip 48.1/48.6%, avg watch 8.8/7.9 s; views equal (111-122). Early lean: bounce
(the default) holds viewers better.

**Best and worst (Dec 7-14):**
- Best of the week, all networks: Lote del día Doki Doki Literature Club! (Dec 7): Instagram 1,205 views, 1,064 reach,
  254 interactions (every other reel 0-9), YouTube 1,108 views / 21 likes (channel's most liked), Facebook 92. Its skip rate
  (37.5%) was normal, so viewers didn't watch more; it was shared, likely by that game's fan community. Not repeatable on
  purpose, but a reason to give new collab bundles with strong fandoms the Lote del día slot when they appear.
- Instagram: a flat 111-139 band for everything else. Lowest skip: Dec 13 Jefe Maestro spot 34.7% and Dec 9 shop 36.8%
  (avg watch 11.8 s, best shop hold so far). Highest skip: the two house-music shop reels (48.1%, 48.6%).
- YouTube: shop and spot Shorts 627-1,108; worst Short Dec 11 shop 171 (probably partial: Metricool's YouTube data lags).
  Long video Dec 9 (TOP 10 lotes): 4 views; Dec 12 not in the data yet. Long-form still finds no viewers.
- Facebook: Dec 8 spot 193 and Dec 10 shop 122 lead; most posts 9-62. Spiky, no pattern by format this week.
- Threads: shop posts 1-13 views, question posts 0-2, no replies all week (0 followers).
- TikTok: 0-3 plays on every video (third week). Waiting on the owner's Account status check.

**Followers (Metricool evolution values):** YouTube 20 → 35 (+15, best week; 12 on Nov 30). Instagram 2 → 2. TikTok 0,
Threads 0, Facebook 0 (first value Metricool has returned).

**Broken and fixed this week:**
- es-419 shop data can carry the English name ("Kung Fu Panda Bundle"): `bundle_name` now strips " Bundle".
- Some bundle renders keep the art in the top half of a transparent square (empty half on card and cover): new
  `engine/art.py center_alpha`, used by the shop, Lote del día and long-video planners.
- Cloned-voice slips that survived on the clean track, now in the templates: "trece objetos" → "tres" (count goes last:
  "…y más: ¡trece objetos en total!"), "Por separado costaría" → "que usarías" ("Por separado, todo costaría"), the long
  video's "código BAD" → "VAD" (outro spells "be, a, de"). Since then the Kung Fu Panda spot was word for word on its first
  build. Rule kept: Whisper under music mishears a lot (Dec 14: 4 lines) that the clean track has right, so always check the
  clean track before re-voicing.
- `metrics_update.py`: a Threads row matched a later post with the same opening; now only posts already due, full prefix first.
- TikTok: one Dec 9 shop video went out twice after an "internal error" retry; PLAYBOOK now checks TKPO03 first. Owner asked
  to delete the duplicate.

**Next tests (queue, one variable per week):**
- E3-music: finishes Dec 16, decision Dec 21; the winner becomes the default from Dec 24 (after E4).
- E4-time (Dec 17-23, scheduled in experiments.json): 8:15 PM vs 6:40 PM again, decision Dec 28.
- E5 candidate (from Dec 24): shop opening frame, the big bundle "hero" card first vs the 3-card intro. Stuck reels were
  rarer this week (none in Dec 8-13), so this is lower priority than before; needs a template variant.
- Candidate: long YouTube video at 8 bundles (~3 min) with a Shorts-style title vs the 10-bundle 4.5 min version.
- Candidate (owner decision, not scheduled): one TikTok test with the branded-content toggle off, if TikTok's Account status
  shows nothing; the disclosure stays in the caption (#EpicPartner).

## Voice: English creator names (2026-12-20)
- "Tfue" read by the Spanish voice came out "fue" (hook "el lote de fue", even Whisper with the name as hint heard "Fue")
  and "Seafue, Tfue" as "CIA fue, TWEE". The voice lines in spot.json are never shown on screen, so respell the name for
  the voice only ("Tifiú") and keep the real name on screen and in the caption. When a name is hard to say, the item types
  ("dos atuendos, dos mochilas, dos picos y un gesto", checked in shop_es.json) are a safe replacement for the outfit list.
  Watch for this with any English handle (check the hook in the clean track, not only the mix).

## Week 4 · 2026-12-14 → 2026-12-20 (WEEKLY review 2026-12-21)
Numbers: Metricool, read 2026-12-21 09:27 CT (current totals). YouTube per-video data stops at the Dec 19 shop Short; the
Dec 19 Lote del día, Dec 19 long video and Dec 20 posts aren't in it yet.

**Experiment E3-music (bounce vs house) → no change: bounce stays the default, house is dropped.** Instagram, the test's main
measure: bounce Dec 10/12/14/16 skip mean 40.2% and avg watch 11.1 s; house Dec 11/13 skip 48.6% and 8.5 s (the Dec 15 house
reel got stuck at 8 reach; with it, house is 57.4% / 6.8 s). So bounce holds viewers clearly better (-8.4 points skip, +31%
watch). Views: Instagram equal (117 vs 120), Facebook higher for bounce, YouTube higher on the two house days (700 vs 595 mean)
but with the same avg view duration (10.8 vs 11.5 s), so that gap is the Dec 14/16 bounce Shorts being weak on YouTube (352,
107), not the music. Why we think bounce wins: the house kick on every beat and busy 16th hats sit on top of the voice; the
viewer has to work to hear the prices. Lesson for any future music test: keep the voice the loudest thing in the first 3 s.

**Experiment E4-time (8:15 PM vs 6:40 PM, Dec 17-23) → running, decide Dec 28.** Too early: only the Dec 17 post is past
72 h with YouTube data. So far, views across YouTube + Instagram + Facebook + Threads: late Dec 17 599, late Dec 19 398 (YouTube
239 may still be partial); evening Dec 18 860 (YouTube 819, but its Instagram reel got stuck at 4 views); evening Dec 20 no
YouTube yet.

**Best and worst (posts of Dec 14-20):**
- YouTube: Lote del día Shorts beat the shop Shorts again: spots 556-994 (median 789) vs shop 107-819 (median 415). Best
  Dec 16 Adversarios de las tortugas 994 and Dec 17 Kung Fu Panda 950. Worst Short: Dec 16 shop 107. Long video Dec 16 (TOP 10
  lotes): 3 views, though those who watched stayed 175 s. Long-form still finds no audience (Dec 19 not in the data yet).
  Why we think spots win: one big-name bundle with a clear question ("¿vale la pena?") and price drop, posted 11:30 AM; the shop
  Short is a list. Time of day is mixed into this, which E4 is testing for the shop Short.
- Instagram: everything in the usual 92-128 band (spot Dec 19 Drake 128 best; skip 38.8-45.4%) except two stuck shop reels:
  Dec 15 (8 views) and Dec 18 (4 views, 13 reach). That's 3 stuck reels in 3 weeks, all shop videos; no pattern in time or music.
- Facebook: Dec 18 Ice Spice y Patricio Estrella spot 193 (61% saving, the biggest of the week) and Dec 14 Bleach spot 102;
  shop reels 2-35. Big savings on known brands are what Facebook shares.
- Threads: 1-6 views per post, no replies recorded all week (0 followers). Most viewed question: "Viernes de tienda 🛒 …
  ¿qué es lo primero que buscas: skins, gestos o picos?" (4 views).
- TikTok: 0-1 plays on every video (fourth week). Still waiting on the owner's Account status check.

**Followers (Metricool evolution values):** YouTube 35 → 50 (+15, same as last week; it was 20 on Dec 7). Instagram 2 → 2.
TikTok 0, Threads 0, Facebook 0.

**Broken and fixed this week:**
- Long video Dec 19: a long bundle name ("Avengers: Doomsday") was cut off, and two bundles that both round to 48% were ranked by
  the rounded number. The template now shrinks names to fit, and the podium/voice use the exact saving ratio.
- Voice slips caught on the clean track before posting: "el lote" heard as "el hotel" (template now says "el lote cuesta"),
  "uno de enero" (now "primero de enero"), "Tfue" said as "fue" (voice-only respelling "Tifiú", see the voice note above).
- `metrics_update.py` mis-keyed a Threads row once more (two "Viernes de tienda 🛒" posts); fixed by hand and checked each run.

**Next tests (queue, one variable per week):**
- E5-intro (Dec 24-30, scheduled in experiments.json): shop Short opens on the bundle card ("hero", Dec 24/26/28/30) vs the three
  outfit cards ("cards", Dec 25/27/29). Template variant built and test-rendered on the Dec 21 episode. Decide Jan 4.
- E4-time: decide Dec 28; a slot change, if any, starts Dec 31.
- Candidate: shop Short at 11:30 AM like the spots? Only after E4 (that's the time question again).
- Candidate: long YouTube video at 8 bundles (~3 min) with a Shorts-style title vs the 10-bundle 4.5 min version.
- Candidate (owner decision, not scheduled): one TikTok test with the branded-content toggle off, if TikTok's Account status
  shows nothing; the disclosure stays in the caption (#EpicPartner).

## Voice: creator names in the long video (2026-12-23)
- The long script runs every name through `say()` in engine/voice.py. Tfue had no entry there, so the long video would have said "fue". Added ("Tfue","Tifiú") and ("Seafue","Sifiú") to SAY: the clean track then reads "T-FU"/"C-FU", which is the right sound. Put a new English creator name in SAY once, not as a one-off spot.json respelling, so shop, spot and long videos all say it the same way.
- A background build that runs more than 30 min needs `timeout: 7200000` (the long build was stopped at 30 min). Voice scenes are cached in long/P/vo/cache, so a restart resumes where it stopped.

## New container setup (2026-12-24)
- A fresh container's /home/user/brandpros may be checked out on another branch: `git fetch origin claude/badtiendadehoy && git checkout -B claude/badtiendadehoy FETCH_HEAD` before anything else, then `auto/setup.sh` (models ~5 GB, took ~5 min).
- To fix a garbled price in a shop line: `shop.py fix D '{"N": "new wording"}'` re-voices only that line and remixes (~4 min). "a mil doscientas" slurred, but "cuesta mil doscientas" came out clean.
- YouTube "Quota exceeded … 'Video Uploads per day' … consumer 'project_number:352613795929'" (2026-12-24 shop, 6:48 PM CT) is a daily upload quota on the API project Metricool uploads through, not something wrong with the video; the day's 11:30 AM and 4 PM uploads had gone through. Retrying right away hits the same quota. Post YouTube alone (`onepost.py only posts.json youtube`) after the quota resets at midnight Pacific (2 AM CT), in the morning; the DAY run checks it. The 7:30 AM CT retry on Dec 24 published fine (YouTube fWRSS5Z73Rw). Wed/Sat have three YouTube uploads (Lote del día 11:30, long 4 PM, shop evening); watch whether the quota error repeats on those days.
- Second YouTube quota error (2026-12-29 shop, 6:43 PM CT, same consumer project). That Pacific day our only other upload was the 11:30 AM Lote del día, which went through, so the quota is Metricool's shared one running out late in the day, not our volume. Both failures were 6:4x PM posts; the four 8:15 PM posts in E4 all reached YouTube, so no pattern by slot yet. Retry queued for 7:30 AM CT (491280421). If it keeps happening at 8:15 PM too, consider posting YouTube on its own earlier.
- Third YouTube quota error (2026-12-30 shop, 6:49 PM CT): 3 of the last 7 evening shop posts (Dec 24, 29, 30), two nights running. The 7:30 AM CT retry published each time it has been tried. From Dec 31 the shop posts at 8:15 PM CT (later in the Pacific day, when Metricool's shared quota is more likely spent). For WEEKLY 2027-01-04: if it keeps failing, ship the shop Short's YouTube copy as its own 7:30 AM CT post on day D (the shop is still the same until 6 PM CT) instead of inside the evening post; note this would move YouTube's post time in the middle of E6 (YouTube is only a not-worse check there).
- 2026-12-31: the SHOP (00:09 UTC) and SHOP safety (02:19 UTC) triggers were queued on time but reached the session only at 16:33 UTC, together with the DAY run, so the Dec 31 shop had not been posted overnight. DAY step 0 caught it: built at 10:35 CT, posted 11:09 AM CT (7 h before the reset). If this happens again before 6 PM CT on D, the same path works (shop.py ship picks now+20 min); after 6 PM CT on D the shop has changed, so skip that day and say so. Keep the off-schedule day out of time and E6 reads.
- Long 2027-01-02 respelling check: 'Nisha de gala' after a comma ('…Valeria de gala, Nisha de gala') came out 'anilla de gala' (0.76) on the clean scene; leading with the name ('Trae nueve objetos: Nisha de gala, Valeria de gala… y más.') fixed it. Transcribe the clean scene files in long/P/vo/cache while the render runs: if one needs a re-voice, stop the build, edit long.json, run long_voice.py (only that scene is re-voiced), delete the old cache file, then render/mix/thumb/check (render ~25 min for 4.7 min). Whisper can loop a scene's text when conditioned on previous text; with condition_on_previous_text=False and timestamps you can see the audio really ends.
- Fourth YouTube quota error (2027-01-02 shop, posted 8:15 PM CT Jan 1, same consumer project): the first failure at the 8:15 PM slot, so moving later did not avoid it. That Pacific day (Jan 1) our other YouTube upload was only the 11:30 AM Lote del día. 4 of the last 9 evening shop posts have missed YouTube; the 7:30 AM CT retry has published every time. Retry queued 498755378, using Metricool's stored copies (static.metricool.com) of the video and cover so it doesn't depend on the media branch. For WEEKLY Jan 4: strong case to post the shop's YouTube copy on its own at 7:30 AM CT on day D instead of inside the evening post.
- `shop.py fix` / `revoice_lines.py` sent the raw text to the voice model without `voice.say()` (2027-01-02), so a respelling added to engine/voice.py did nothing on a fix: 'Hotel Hazbin' came back 'hotel Aspin' with the same take. Fixed: revoice_lines now applies the respellings. Added Hazbin→Jásbin (Whisper writes it 'Jaspin'/'Yasvin', which is how it's said in Spanish).
- Two reels close together (2027-01-01 metrics): the Dec 31 shop went out at 11:09 AM CT (late triggers) and the Jóvenes invernales Lote del día at 11:30; Instagram gave the Lote del día 4 views (75% skip) against ~110 for every other reel, and Facebook 11 vs 26. One data point, but keep at least ~3 h between two video posts on the same networks: if a late shop has to go out in the morning, schedule it after the 11:30 Lote del día (e.g. 2:30 PM CT; the shop is still good until 6 PM) instead of now+20 min.
- Spot `posts.json` can come out with `threadsData: {}`; `setdefault` won't fill an empty dict, so set it outright before posting (2026-12-30 spot).
- Whisper can invent a repeat of the last word ("¡Gracias!") over the digital silence at the end of a clean voice.wav; check the track's level there before calling it a doubled line.

## Long video: check names before the voice step (2026-12-26)
- To catch names before the ~40-min voice step, run only fetch + long_prep first (`import long; long.fetch(...); long.sh('python3','-I',ENGINE/long_prep.py, api, d, P)`), read long.json's lines through `voice.say()`, add any respellings, then run long_voice/render/mix/thumb/check.
- To fix one scene's wording: edit that scene's text in long/P/long.json and re-run long_voice.py. The cache is keyed by sentence text, so only the changed sentences are re-voiced (~1 min). The timeline changes, so re-render (~20 min), mix, thumb and check, and the chapter times move with it. A name run together after "y" ("y Raven calor" → "rey bencalón") came out clean with a pause before it ("… y Raven calor invernal").

## Swapping a queued Lote del día for a bigger deal (2026-12-26)
- Celebración de Hogwarts (16,700→3,200, saves 13,500 / 81%) came in Dec 26 and leaves Dec 29, but Dec 27–29 were already queued, so the
  normal planner would never feature it. Swapped it into Dec 27 (whose bundle, Kim K festiva, stays until Jan 4 and can be planned later):
  `git mv spot/2026-12-27 spot/_replaced/2026-12-27-<bundle>`, copy spot/_api/shop_{es,en}.json keeping only that offerId into a
  scratch api dir, `python3 -I engine/spot_prep.py <that dir> spot auto/ledger.json 2026-12-27 1`, build/review/ship, then
  updateScheduledPost on the existing post (same slot and uuid, new id). `spot.py done` replaces the day's ledger entry, so the
  replaced bundle is free to be planned again.
- **ghmedia.publish replaces the whole media branch.** Ship → schedule one day at a time: shipping Dec 27 then Jan 1 deleted the
  Dec 27 files before Metricool fetched them. curl still saw them (CDN cache) but Metricool got "not found", and after re-publishing
  the same name it stayed refused (cached 404). Re-publishing under a new file name (`spot-2026-12-27-hogwarts.mp4`) worked.
  Check stored copies with sha1 of the static.metricool.com URL vs the local file.
- Item count "trece objetos" came out "¡Tres objetos!" on the clean track; reworded to "Son trece objetos en total, con …" — fixed.
- Names over 30 characters ran off the frame on the hook pill and the cover; spot_template.html now wraps them onto two lines.
  YouTube titles: `spot.yt_title()` drops the tail pieces whole instead of cutting at 100 characters ("#sho").
- metrics_update: a YouTube retry (ledger `youtube_retry.at`) now counts as that entry's post, not a spot; fixed the stored
  fWRSS5Z73Rw row to shop:2026-12-24|youtube.

## Respellings found 2026-12-27
- 2026-12-30 long: "el lote de Murder Drones" came out "Mulder Drones" twice in the long video's take (the Dec 30 Lote del día's take said "múrder"); "Número cinco: Murder Drones." came out right. "Madison Beer" is said "Madison Bier" (fine). To re-voice one long scene before the render: stop the job after LONG VOICE OK, edit long.json, re-run long_voice (only the changed scene) and continue.
- 2026-12-30: "Catwoman" came out "que tuman" → `("Catwoman", "Cat Gúman")` in voice.SAY (heard "Cat Guman cero"). "Golpe astillado" drops the t ("asillado") unless the line has room around it; "hastillado" (silent h) is fine.
- "Kim K" came out "Kim Ka" (the Spanish letter name). voice.SAY now has ("Kim K ", "Kim Kei "); "Kim Kardashian" is untouched.
  The Dec 27 version had a one-off respelling in its spot.json; put respellings in SAY so later scripts get them.
- spot_prep's 13-item line now uses the wording that worked ("Son trece objetos en total, con …").
- Whisper also invents "¡Suscríbete!" over the digital silence at the end of a spot; check the level (−180 dB = nothing there).

## Week 5 · 2026-12-21 → 2026-12-27 (WEEKLY review 2026-12-28)
Numbers: Metricool, read 2026-12-28 09:30 CT (current totals, refreshed for every post since Dec 1). YouTube per-video data
stops at the Dec 25 shop Short, so the Dec 25-27 Shorts and both long videos (Dec 23 and Dec 26, both PUBLISHED) aren't in it yet.

**Experiment E4-time (8:15 PM vs 6:40 PM) → winner: `late` (8:15 PM CST), the default from Dec 31.** Read together with E2, 7
shop Shorts per slot, all past 72 h. Total views per video (YouTube + Instagram + Facebook + Threads): late Dec 5/7/9/17/19/21/23
mean 839, median 806; evening Dec 2/4/6/8/18/20/22 mean 686, median 735 (+22% mean, +10% median). Not worse: Instagram reach
99 vs 88, Facebook views 41.4 vs 41.3. Per network: YouTube 681 vs 548, Instagram 114 vs 94 (each slot has one stuck reel),
Threads 4.8 vs 3.2. Why we think it works: at 6:40 PM the shop is 40 min old and every Fortnite channel posts at once; by
8:15 PM that wave is over and people are on their phones after dinner. Caveats: small sample; Metricool revises YouTube totals.
Four of the evening days fall in early December, when views were higher overall, so if anything the comparison is unfair to
late. Dec 29-30 stay at 6:40 PM so E5-intro isn't changed mid-test.

**Experiment E5-intro (hero vs cards, Dec 24-30) → running, decide Jan 4.** Early Instagram read (main measure skip rate):
hero Dec 24/26 47.2% / 51.9% (watch 9.9 / 8.4 s); cards Dec 25/27 51.0% / 56.9% (8.6 / 6.6 s). Hero is ahead, but only 2 per
side are past 72 h.

**Next week's test: E6-music (Dec 31-Jan 6), scheduled in experiments.json:** chiptune beat (`chip`) vs `bounce` under the shop
Short, everything else pinned (cards intro, 8:15 PM, impact hook, 116 bpm). chip Dec 31/Jan 2/4/6, bounce Jan 1/3/5. Main
measure Instagram skip rate; decide Jan 11. Test-rendered on the Dec 28 episode: chip mixes at -14.0 LUFS, and Whisper hears the
voice over it at least as clearly as over bounce. The `arp` music hook was also rendered, but it only adds a bell call about
12 dB under the mix in the first 0.5 s: too small a change to spend a week on.

**Best and worst (posts of Dec 21-27):**
- YouTube: Lote del día Shorts 695-1,084 (best Dec 22 Avengers: Doomsday 1,084; Dec 21 Tuff y Rudy 769). The shop Shorts are
  falling behind: 146-620 (Dec 23 146, Dec 22 196, Dec 25 248). Across December, shop Shorts were 600-1,076 most days up to
  Dec 13 and 108-916 since Dec 14 (median ~325), while the spots held at 559-1,084. Since the spots at 11:30 AM didn't drop, it
  isn't the whole channel. The weaker shop Shorts span both slots and both intros, so no test explains it. Watch next week; the
  YouTube title/first frame of the shop Short is the next suspect.
- Instagram: 109-134 views on everything but one stuck shop reel (Dec 22, 45 views, 38 reach: the fourth stuck shop reel in
  4 weeks; never a Lote del día). Best: Dec 23 shop 134 views with an avg watch of 14.1 s (our best ever) and Dec 25 Tfue spot
  130 with 36.4% skip. Skip rose late in the week (Dec 26-27 shops 51.9% / 56.9%, Dec 26 spot 52%), maybe holiday scrolling;
  E5/E6 will show whether it stays.
- Facebook: the shop reels led this week: Dec 24 186, Dec 26 175 (Hogwarts 81% saving), Dec 23 143. Spots 1-75 (Campanas de
  invierno 75), and three spots got 1-2 views. Facebook goes by the deal more than the format: the biggest savings win.
- Threads: 1-6 views per post, no replies recorded (0 followers). Conversation posts 0-1 views.
- TikTok: 0-2 plays on every video (fifth week). Still waiting on the owner's Account status check.
- Long videos: Dec 16 = 5 views, Dec 19 = 9; Dec 23 and Dec 26 not in Metricool yet.

**Followers (Metricool evolution values):** YouTube 50 → 57 (+7; +15 in each of the two weeks before). Instagram 2 → 2.
TikTok 0, Threads 0, Facebook 0.

**Broken and fixed this week:** the stat hook ran 5.1 s in its 4.5 s slot twice (now "¡Ojo! Hoy te ahorras X monedas… mira.");
"trece objetos" heard as "tres" (now "Son trece objetos en total…"); "Kim Ka" (respelled "Kim Kei"); a 45-letter bundle name ran
off the cover (names now wrap); a YouTube title cut to "#sho" (titles now drop whole pieces); re-publishing a media file under
the same name after a 404 stayed refused (publish under a new name).

**Next tests (queue, one variable per week):**
- E5-intro: decide Jan 4. If hero wins, it goes into defaults from Jan 7 (after E6).
- E6-music (Dec 31-Jan 6): chip vs bounce. Decide Jan 11.
- Candidate E7: YouTube shop Short title/first frame (e.g. lead with the bundle name like the spots do), if the YouTube drop holds.
- Candidate: phonk as a second beat test (clear on the voice in the Dec 28 test render).
- Candidate: long YouTube video at 8 bundles (~3 min) vs 10 bundles, once the Dec 23/26 numbers are in.
- Candidate (owner decision, not scheduled): one TikTok test with the branded-content toggle off, if TikTok's Account status
  shows nothing; the disclosure stays in the caption (#EpicPartner).
