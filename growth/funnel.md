# The funnel

```
Post (Instagram, TikTok, Pinterest)  ->  /get?src=ig|tt|pin  ->  download, or leave an email
Search (Google, ChatGPT)             ->  a guide page        ->  the same call-to-action block
App                                  ->  the weekly card, doctor PDF and caregiver card get shared
```

## Stages
The site's call to action is decided in one place: `web/funnel.js` (`CALI.stage`).

| Stage | When | Big button | Email form says | End slide says |
|---|---|---|---|---|
| `list` | Not downloadable yet (now) | none | "Cali Care is almost ready. Leave your email…" | "Free, for iPhone." / "Get Cali Care · Link in bio" |
| `testflight` | Owner made a public TestFlight link | "Try it free on iPhone (TestFlight)" | "Or get one email when it's in the App Store." | same |
| `appstore` | It's on the App Store | "Download on the App Store" | same as above | "Free on the App Store." |

Moving stages:
- **To `appstore`:** each weekly run looks for Cali Care by CursorKittens LLC on apps.apple.com (web search). When it's there, set `stage: "appstore"` and `appstore` to the link in `web/funnel.js`, change the end slide's lede to "Made by a parent of a child with eczema. Free on the App Store.", and tell the owner it's time to send the one email to the list (below).
- **To `testflight`:** only when the owner puts a public TestFlight link in `growth/owner.md`.

## Links
- Bio link on every profile: `https://calicare.vercel.app/get?src=ig` (Instagram), `?src=tt` (TikTok), `?src=pin` (Pinterest).
- Pins link to the page that matches the pin, with `?src=pin`.
- Never put personal data in a link.

## The list
- Table `public.waitlist` (Supabase project `calicare`, `sbzuoqxgtbpobnrqqmhw`): email, source, page, created_at, notified_at, removed_at. Anyone can add an email; nobody can read it through the public API.
- The promise on the site is **one email when it's ready, nothing else.** Keep it. No newsletters, no drip.
- The agent never sends email (there's no email service yet, and it would go out as the owner). When the stage changes, the agent writes the email in `growth/launch-email.md`, and the weekly summary tells the owner how many people are waiting. The owner sends it (Gmail, BCC), then the agent marks them: `update public.waitlist set notified_at = now() where notified_at is null and removed_at is null;` only after the owner says it went out (`growth/owner.md`).
- Removal requests come to the owner's email. The owner adds them to `growth/owner.md`; the agent sets `removed_at`.

## What we measure (no tracking on the site, on purpose)
The privacy policy says the website has no cookies, ads or analytics. We keep that. What we can see:
- **List sign-ups** by source and page, from Supabase:
  `select source, page, count(*) from public.waitlist where removed_at is null group by 1, 2 order by 3 desc;`
- **Post results** from Buffer: reach, likes, comments, shares, saves, link clicks per post.
- **App Store** downloads and ratings, once it's live (App Store page; App Store Connect if the owner adds access later).

## Free Supabase pauses after a quiet week
The `calicare` project was paused on December 4, 2026 and restored by the growth setup. On the free plan it pauses again after about a week with no activity, and then sign-ups fail. Each weekly run reads the list (that counts as activity) and checks the project is `ACTIVE_HEALTHY`; if it's paused, restore it and say so in the summary. Once the app is live, the owner should consider the paid plan.
