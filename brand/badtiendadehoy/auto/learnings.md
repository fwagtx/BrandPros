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
