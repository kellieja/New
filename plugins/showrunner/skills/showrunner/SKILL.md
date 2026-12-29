---
name: showrunner
description: Turn a business, an offer or a website link into a complete launch kit where every piece agrees - message, animated landing page, ads, social posts, lead follow-up, Google and AI search setup, and a checked handover. Use whenever the user wants to launch, relaunch or market something and needs more than one piece, says "build me a site and the ads for it", "do the whole campaign", "make this business look premium and get leads", asks why a website isn't bringing customers and wants it fixed, or wants a redesign concept to win a client. For a single piece only (just an ad, just an email), use that piece's own skill instead.
---

# Showrunner

A showrunner doesn't do every job on a TV series. They hold the one story every department works from, and they refuse to air an episode that isn't ready. Do that for a launch.

Launches made one piece at a time drift. The ad promises one thing, the page says another, the follow-up email mentions a price nobody agreed, and a made-up "500+ happy customers" slips in. Each piece looks fine alone. Together they lose the sale. Three things here prevent that:

1. **One brief.** Every fact, promise and button label lives in `brief.json`. Pieces take from it. Nothing is invented downstream.
2. **One memorable idea.** The kit has a single moment people would describe to a friend. Everything else stays quiet so it lands.
3. **One gate.** Scripts check the finished kit, then you look at it with your own eyes. It isn't done until both pass.

## Pick the job

| The user has | Job | Deliver |
|---|---|---|
| An offer or a new business | **Launch** | The full kit |
| A site that isn't bringing customers | **Rescue** | Diagnosis, the three fixes that matter most, and those fixes made |
| A business they want to win as a client | **Pitch** | Honest audit, one redesigned first screen, a one-page proposal |
| A need for one piece only | Not this skill | Hand over to the specialist in `references/specialists.md` |

Say which job you picked in one line and carry on. Make only the pieces that help: a plumber with no social following doesn't need a week of Reels. Say what you left out. The scripts don't mind missing pieces.

## The kit

```
<business>-kit/
  brief.json       the single source of truth
  site/index.html  the page, plus its assets
  ads.md           ads grouped by customer problem
  ads/             the finished ad pictures
  followup.md      what happens after someone enquires
  social.md        posts, only if they will really be posted
  search.md        Google and AI search setup
  LAUNCH.md        the handover: read this first
```

## 1. Brief

Gather before asking. Read the user's message, files and existing site first, then ask **one** round of questions, only for things that would change the work. If they can't answer or have said to just go, continue and mark guesses.

Copy `assets/brief.example.json` and fill it in. Read `references/strategy.md` while you do: it covers finding the three problems, fixing a weak offer, and writing the promise.

The part that matters most is `facts`. Each has the claim, where it came from, and whether it may be published:

- The user told you, or you saw it on their own site or a public page: publishable, with the source named
- You guessed it, or it is typical for the trade: `"publish": false`. It may shape your thinking but never appears in front of a customer
- Needed but missing, such as a phone number: goes in `blanks`, and appears in the work as `[phone number]`

**Never make up reviews, numbers, logos, awards, scarcity or deadlines, even if asked.** A claim someone wants "so it looks legit", or that contradicts what else they told you, isn't a fact just because they said it. Record it with `"publish": false` and the reason. Fake reviews are banned outright in the US (16 CFR Part 465) and unlawful in many other places, and it is the quickest way to lose the trust the kit is meant to build. Say what you left out, and use the true alternatives in `strategy.md`.

Proof comes only from `facts`, `offer`, `contact` and sourced customer words. The promise and the fixes are your own writing, so they need backing too. A problem you guessed at can shape the page, but never write it as a customer's quote.

## 2. Direction

Before any design or copy, write three lines into the brief:

- **Promise:** the page's headline. The result the customer ends up with, in words they would use
- **World:** the look, drawn from this business's own materials, place and tools, not from what websites usually look like
- **Signature:** finish the sentence "It's the site where ___". One moment, and it must help explain the offer

Test the signature: if a competitor could use it by swapping the logo, it isn't one. A roofer whose page "has smooth scroll animations" has nothing. A roofer whose page lets you drag the rain across the roof and see where it gets in has a signature.

If the user is around and hasn't handed you creative control, show them these three lines before building. It is the cheapest moment to change course.

## 3. Make the pieces

Order matters, because each piece leans on the one before:

1. **Page.** Read `references/page.md`.
2. **Ads and social.** Read `references/campaign.md`.
3. **Follow-up.** Same file. Reply speed often matters more than the ad.
4. **Search.** Read `references/search.md`. Fold it into the page's real HTML.

Check `references/specialists.md` for skills already installed that go deeper on a piece. Use one where it clearly helps, and hand it the brief so its output matches. This skill works fully without any of them.

## 4. Gate

```bash
python3 <skill>/scripts/gate.py <kit>          # do the pieces agree, and is every claim backed?
node <skill>/scripts/look.mjs <kit>            # does the page work? screenshots go in <kit>/looks/
```

`gate.py` needs only Python. `look.mjs` needs Playwright; if it's missing, check the page in any browser you have and say in the handover which checks weren't run.

- **FAIL:** fix it. If you believe the check is wrong, say so in the handover rather than quietly ignoring it. Don't add a fact to the brief just to make a check pass: a fact needs a real source.
- **BLANK:** something only the user can supply. List it for them.
- **WARN:** decide, and fix it if it's right.

The scripts don't use the page or read words inside pictures. So work the signature by touch and by keyboard, send the form empty, wrong and right, and read every ad picture against the brief.

Then **open the screenshots**, phone first. Scripts can't tell you the page is dull. Ask:

- In five seconds, what is sold, to whom, and what do I do next?
- Would you stop scrolling for this first screen? If it's an object on a plain colour, build the scene around it
- Is the signature the strongest thing on the page, or is something else shouting?
- Cover the logo. Could this be any other business in the trade? If so, the world is too generic: fix that first.
- Read all the copy aloud, once. Cut what a person wouldn't say.

Fix what you find and run the gate again. Two or three rounds is normal.

## 5. Hand over

Write `LAUNCH.md`, one page, for someone who has never seen the kit:

1. **What this is:** the promise and the idea, in two sentences
2. **Before it goes live:** every blank and unproven claim, as a checklist
3. **Do today, do this week:** who does what
4. **How you'll know:** the one number to watch, when to look, and what to do if it is low
5. **What was checked, and what wasn't**

In your reply, lead with the page and the blanks. Keep it short; the kit holds the detail.

**Never publish, send, post, spend, buy a domain or connect a live form without the user's clear yes to that exact action.** A yes to one isn't a yes to the rest. Don't promise sales, rankings or a conversion rate.

## Rescue

1. Capture what's there: read the page, screenshot it, and collect any numbers the user has for visits, enquiries and sales.
2. Find the biggest leak, working back from the sale. A slow reply to enquiries wastes everything before it, so check that before redesigning anything. With under about 100 visits, say it's too early to judge the page.
3. Fill in the brief from what the site really says. Mark claims you can't back up, including the site's own.
4. Name the three fixes in order, each with the evidence and why it comes first. Then make them. Keep what works: their name, their real photos, anything customers already recognise.

If the site isn't the problem, say so, even though they asked for a new one.

## Pitch

For winning a client, using only what is public:

1. Audit the prospect's site. Three findings, each with a screenshot or a quoted line, each tied to lost customers. Include one thing they do well, because it is fair and it earns attention.
2. Redesign the first screen only, using their real words and facts. Mark it "Unofficial concept" on the page and add `noindex`. Don't put it at a public address that could be mistaken for theirs.
3. One-page proposal: the problem, the idea, what they'd get, and the price as a blank unless the user gave one.

Don't guess at their traffic or revenue. "Your booking button is missing on phones" is stronger than any made-up figure.
