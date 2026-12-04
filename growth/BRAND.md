# Brand rules for everything the growth agent makes

Every post, pin, video and web page should look like it came from the same small
magazine as the app: linen paper, ink, one serif, hairline rules, a strict left edge.
DESIGN.md is the source; this page is how it applies to marketing. If something here
disagrees with DESIGN.md or CLAUDE.md, those win.

## The one rule
Never design a post from scratch. Every post is a `post.json` filled into the kit
(`growth/kit/kit.html`) and rendered with `growth/tools/render.py`. You write words;
the kit decides how they look. `growth/tools/check.py` must say `ok` before anything
is rendered or posted. If an idea doesn't fit a template, drop the idea, not the rule.

## The kit
- **Templates (five, no more):**
  - `cover`: kicker (optional), headline, lede, ink drawing.
  - `ledger`: headline and 2–5 ruled rows, each with an optional short note on the right.
  - `screen`: headline, a real app screen in an ink phone, one-line caption.
  - `quote`: one honest sentence from a parent's point of view, plus a drawing.
  - `end`: the last slide of every carousel. Same words every time unless the funnel stage changes.
- **Sizes, made automatically from one spec:** carousel 1080×1350, video 1080×1920, pin 1000×1500, link preview 1200×630.
- **Colors:** only `web/tokens.css`. Day: linen `#F6EEE2`, ink `#261C14`, muted `#67584A`, hairline `#DECDB6`. Night: `#201712`, `#F2E5D6`, `#BBA792`, `#3B2C22`. Use night only for night-time posts.
- **Type:** Newsreader only (Display for the wordmark and headlines, Text for everything else). Headlines left-aligned, medium weight, sentence case.
- **Masthead:** "Cali Care" left, "No. N" right, one ink rule. Number posts in order across all platforms; never reuse a number.
- **Footer:** "Cali Care · Not medical advice" and the page count.
- **Drawings:** only the app's six ink drawings: sun, moon, flower, sprout, lamp, tree. One per post, same one on the cover and the end slide.
- **App screens:** only `today-day.jpg`, `today-night.jpg`, `progress-week.jpg`. Never `plan-day.jpg` or `todo-day.jpg`: they show supplements from a real plan.
- **Video:** the slides, 3.6 seconds each, 0.6-second fades, the drawing draws itself in once. No music, no voice, no zooms, no text animation.

## Never
- Emoji, exclamation marks, all-caps words, hashtags in the image, stickers, arrows.
- Gradients, purple, red, glows, shadows, badges, pills, icons in colored squares.
- Stock photos, AI images, photos of children or skin, before-and-after anything.
- Any font other than Newsreader. (Inter and the others in DESIGN.md §2 are banned.)

## Voice
Plain, warm, short. Like a parent who's been through it, talking to another parent at
the end of a long day. Say the specific thing. "Worth watching," never "cause."

Good: "It's 2 AM, they're scratching, and you're meant to write it down."
Good: "Appointments go fast. These are worth having with you."
Not us: "Take control of your child's eczema journey!" "Unlock powerful insights." "Say goodbye to flares."

## What we never say (product principles)
- No medical claims: nothing heals, cures, treats, calms, soothes or reduces anything.
- No treatment opinions: never steroids vs. natural, never TSW, never a product, supplement, diet or routine as advice. We organize the family's own plan.
- No streaks, guilt or "you missed."
- No numbers about other families, studies or outcomes.
- EczemaWise only in `switching` posts and the /eczemawise page; respectful, factual, never knocking NEA.

## Pillars (every post has one)
| Pillar | What it's about | Theme |
|---|---|---|
| night | The 2 AM shift; one-tap logging | night |
| visit | Getting ready for appointments; the one-page summary | day |
| plan | Turning any provider's plan into a daily checklist | day |
| caregivers | Partners, grandparents, sitters, daycare handoffs | day |
| parent | Honest, kind lines for a tired parent; no product talk until the end slide | day |
| app | One feature, shown on a real screen | day or night |
| switching | EczemaWise closing (until Dec 18, 2026; after that, "if you used to use it") | day |

## Captions
- 60–150 words. First line works alone (it's all most people see).
- Says the specific thing, ends with "Link in bio." on Instagram and TikTok.
- 3–5 hashtags from: eczema, eczemaparents, eczemakids, eczemababy, eczemamom, atopicdermatitis, eczemalife. Never tsw, steroid, cure or heal tags.
- Pins: title says what the pin is ("What to bring to your child's eczema appointment"); description in two plain sentences; link to the matching page.
