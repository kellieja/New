---
name: lead-to-booking
description: Turn ad clicks and enquiries into booked customers - find where people drop out between click, enquiry, conversation, booking and sale, fix the worst step first, and join the landing page to the follow-up. Use when the user says they get clicks or leads but no bookings or sales, asks what should happen after someone clicks an ad or fills in a form, or wants the whole path from ad to customer planned.
---

# Lead to Booking

An ad only buys a click. This skill plans everything between the click and the booking, and finds where it leaks.

It joins up other skills, so load the one each step needs:

| Step | Skill |
|---|---|
| Ads and budget | `meta-ads-plan` |
| The page | `landing-page-plan` |
| Reply and follow-up | `lead-follow-up` |

If the user wants only the page or only the follow-up, go straight to that skill.

**Never publish, message a real person or change spending without the user's clear yes.** **[ours]** marks a rule of thumb.

## 1. Draw the path and count

Ask for the last 30 days, or the longest period where nothing big changed:

| Step | Count | Share of the step before |
|---|---|---|
| Clicks or visits | | |
| Enquiries | | |
| Spoken to | | |
| Booked | | |
| Turned up | | |
| Bought | | |

Also ask: ad spend, profit left per sale before ads, time to first reply, number of tries per lead, who is free to answer, and how many more jobs a week they can take. If they can't answer, go ahead with stated guesses.

**Are the ads paying?** Sales x profit per sale, minus ad spend. If it is a loss, work out how many enquiries pay for one sale: profit per sale / cost per enquiry. Fewer enquiries than that so far, and no sale, is not yet a verdict on the ads. Well past it, with the later steps working, use `meta-ads-plan` before anything else.

Skip steps that don't exist. If a number isn't tracked, write "not known"; **don't fill it with an industry average.** Tracking that step may be the first fix.

## 2. Find the leak

Don't just pick the lowest percentage: few clicks become enquiries for anyone. For each step, work out the extra profit if it improved by a believable amount and every later step stayed the same. The biggest one the user can fix is the leak.

**A later step is zero or not known?** That sum gives nothing useful. Fix the earliest step that is clearly weak, find out what happened to the people already in hand, and give any example with the missing share marked as made up.

| What you see | Likely cause | Go to |
|---|---|---|
| Clicks but few enquiries | Page doesn't match the ad, weak offer, long form, slow on phones | `landing-page-plan` |
| Enquiries but few conversations | Slow reply, one try, unknown number | `lead-follow-up` |
| Conversations but few bookings | Wrong people, price surprise, no clear next step | Ads and page wording first, then the call |
| Booked but don't turn up | Too long a wait, no reminders | Step 4 |
| Turn up but don't buy | Offer, price or sales talk | Say so plainly. A page or automation won't fix this |
| No enquiries at all | Broken form or tracking | Send a test entry before anything else |

- Fewer than about 100 visits, or 10 people entering any later step: too early to judge that step **[ours]**. At 10 to 30, call it a hint. Say so, and check the basics.
- When two steps are worth about the same, fix the later one first **[ours]**. Those people are already paid for, and it is usually cheaper and quicker.
- Show the value of the fix with their own numbers: enquiries x spoken to x booked x turned up x bought x profit, with one share changed. Leave out no step from the table. Call it an example, not a forecast.

## 3. Choose the path

The two methods behind this skill disagree. Nick Saraev finds that asking for a calendar booking up front loses many home service leads, so he calls them at once. Jack Roberts asks a few questions, then shows a calendar. Both fit, for different businesses:

| Business | Path |
|---|---|
| Local or urgent service | Short form, instant text, call in five minutes, book on the call |
| Consultant, agency, high price | Questions, useful free thing, calendar. Follow up with those who don't book |
| Small crew, often out on jobs | Short form, instant reply giving two honest call times, calendar link as the second choice |
| Low-priced product | Straight to checkout; no call |

If unsure, use the one that matches how their best customers already buy. Change one path at a time so you can tell what worked.

**Can they keep up?** If they are already full, say so before planning more leads.

**Old leads waiting?** That is often the quickest money. Use the old leads part of `lead-follow-up`.

## 4. Protect the booking

- Offer times soon. The longer the wait, the more people cool off
- Confirm at once: when, where, who, how long, what to have ready
- Remind the day before and an hour or two before, with an easy way to move it **[ours]**. Wording is in `messages.md` in `lead-follow-up`
- No-show: call within ten minutes, then offer one new time

## 5. Test the whole path

Before spending on ads, the user or Claude goes through it as a customer, with the user's own phone and email:

1. Click the ad preview, on a phone. Does the page match it?
2. Send the form. Time the first message
3. Miss the call. Does the next step happen?
4. Book. Do the confirmation and reminder arrive?
5. Reply STOP on a second test. Does everything stop?
6. Is each step counted in the table from step 1?

## 6. Hand over

1. **The leak:** which step, the numbers, how sure you are
2. **The path:** one line per step, with who does it and how soon
3. **Today, by hand**, then **this week, to set up**
4. **Written pieces:** page or messages, from the other skills
5. **Check again:** the date, and the number that should move
6. **What was guessed or not known**

Keep it to one page before the written pieces. Don't promise results.

---

Built from [Jack Roberts](https://www.youtube.com/@Itssssss_Jack)' landing page method and [Nick Saraev](https://www.youtube.com/@nicksaraev)'s speed-to-lead method, checked 2026-12-28. The videos are credited in `landing-page-plan` and `lead-follow-up`.
