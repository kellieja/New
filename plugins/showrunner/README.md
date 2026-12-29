# showrunner

**One brief in, a whole launch out, and every piece tells the same story.**

Tell Claude about a business. Showrunner writes the message, builds an animated landing page, makes the ads, plans what happens after someone enquires, sets up Google and AI search, and then checks its own work before you see it.

![A website, phone page and six ads made by showrunner for a made-up mobile bike repair business](media/example.png)

*Made in one go from one short message. The business is invented. Slide through the hour and Dan fixes the bike outside your door, while the mirror shows it still waiting at the shop on day 3.*

## Why it's different

Most skills make one thing well. Launches fail in the gaps: the ad says one thing, the page another, and a made-up "500+ happy customers" creeps in.

- **One brief runs everything.** Promise, offer, price, button words and facts live in one file. Every piece takes from it.
- **It won't invent proof.** A script compares each number, quote and claim with facts you gave. Made-up reviews, fake countdowns and mystery statistics fail the check, even when written in words.
- **One idea people remember.** Each page gets a single hands-on moment built from that business. If a rival could use it by swapping the logo, it gets thrown out.
- **It opens the page and looks.** Five visits: phone, small phone, desktop, motion turned off, scripts turned off.
- **It tells you what's missing.** You get a short list of what only you can supply before going live.

## Install

```bash
claude plugin install showrunner --marketplace kellieja/New
```

## Try it

> I run a mobile dog grooming van in Leeds, £45 a visit. Build me the website and the ads.

> Here's my site. Lots of visits, no enquiries. Find out why and fix it.

> I want to win this restaurant as a client. Make me a redesign concept and a proposal.

You get a folder. Open `LAUNCH.md` first.

## Good to know

- Nothing is published, sent or spent without your yes.
- It works with no other plugins. If you have specialist design, ad or search skills, it can use them and then checks their work too.
- The claims check needs Python 3. The page check needs Node and Playwright, and is skipped with a note if they're missing.
- The checks catch a lot, not everything. Words inside pictures, and whether a fact you gave is true, still need your eyes.
- It doesn't promise sales or rankings, and it isn't legal advice.

## For developers

```bash
python3 -m unittest discover -s plugins/showrunner/tests
```

Test requests are in `skills/showrunner/evals/`.

## Credits

Written from scratch, after studying a large collection of design, marketing and search skills. Ideas that shaped it came from [scroll-craft](https://github.com/nateherkai/scroll-craft) by Nate Herk (one signature moment per page), [Marketing Skills](https://github.com/coreyhaines31/marketingskills) by Corey Haines (check the offer before the copy), [Impeccable](https://github.com/pbakaus/impeccable) (avoiding the machine-made look), and the landing page and follow-up methods of Jack Roberts and Nick Saraev.
