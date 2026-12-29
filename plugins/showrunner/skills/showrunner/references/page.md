# The page

It has two jobs: be worth remembering, and make the next step obvious. If they conflict, the next step wins.

## Shape

| Part | Job |
|---|---|
| First screen | Promise, one line on who and how, the action. All visible on a phone without scrolling |
| Proof strip | The strongest true thing, in a few words |
| Three problems | Their words, your fix, something that **shows** it |
| How it works | What happens after they press the button, with times |
| Proof | Real reviews or results; if none, who does the work |
| Questions | What people ask before saying yes, price included |
| Action | The same action, same words, and what happens next |

This is an order of argument, not a layout. Merge or drop parts that have nothing true to say. Vary how they look: three identical cards in a row is the clearest sign nobody made a decision.

A page that ads point to has no menu and no second offer.

## World: make it theirs

Build the look from things that belong to this business: what the hands touch, what the place looks like at the best hour, the labels, tools, paper, stitching, tiles, signage. Write down five real objects before choosing a colour. Pull the palette, type and textures from those.

Choose, on purpose:

- **Type:** one face with character for headlines, one quiet one for reading. Big size difference between them. Load at most two families, with `font-display: swap` and a sensible fallback
- **Colour:** one main colour used with conviction, one accent kept for the action, and neutrals tinted towards the main colour
- **Space:** vary it. Tight where things belong together, generous before something important

Defaults that make a page look machine-made. Use one only when the business gives you a reason:

- Purple-to-blue gradients, glowing blobs, glass cards
- Near-black with one neon accent; cream with a serif and terracotta
- Everything centred; three equal cards with an icon on top
- A small capital-letter label above every heading, or sections numbered 01, 02, 03
- Emoji used as icons
- Headlines like "Elevate your...", "Where X meets Y", "Not just X. It's Y."

If the user has a brand, their brand wins over all of this.

## Signature: one moment

Spend most of the effort here. Good ones make the visitor **do** or **see** something that explains the offer:

| Kind | Example |
|---|---|
| Reveal | Drag between the roof as it looks and the damp underneath |
| Build | Scrolling assembles the sandwich, one real ingredient at a time |
| Try it | Slide the number of rooms and watch the honest price range change |
| Time | Scroll through one evening, and the light changes from arrival to dessert |
| Listen | Press the string and hear this guitar |

**Give it a scene, not an ornament.** The first screen is where people decide if this is any good. Fill it: a street with the van on it, the bench at work, the table laid. Three depths at least (behind, middle, in front), the product large, and one thing already moving. Then let a later section go in close on a detail, so the page has a wide shot and a close-up. A single object on a flat colour looks like a placeholder however well it is drawn.

Draw it in a good halfway state in the HTML itself, so it looks right before any script runs. If the scene shows steps one at a time, all the steps must still be readable with motion or scripts off, as a plain list.

Then keep the rest still. A small fade on everything isn't polish, it is noise that hides the one good idea.

An interactive price or saving needs real rates from the brief. If there are none, choose another signature.

## Build

One `index.html` with its CSS and JavaScript in the page is the default: it opens anywhere and is easy to hand over. Use the project's own framework if there is one.

**The page works before the motion does.** Write the whole page as plain readable HTML, then add motion on top. Text hidden by CSS and waiting for a script to reveal it is blank for search engines, slow phones and anyone whose script fails. Add a `js` class from a script and hide things only under `.js`.

- Animate `transform` and `opacity`. Use `IntersectionObserver` or CSS scroll timelines, not a function on every scroll event
- Respect `prefers-reduced-motion`: show the finished state. The signature must still make sense as a still picture
- Don't take over the scroll wheel. Never trap people in a section
- Everything reachable by keyboard, with a visible focus ring. A drag control is a real `<input type="range">` underneath
- Body text at least 16px. Buttons at least 44px high. Text contrast at least 4.5 to 1, checked where text sits on a photo
- Every picture has `width`, `height` and useful `alt` text (empty `alt=""` if it is decoration). Lazy-load below the first screen, never in it
- Under about 1.5 MB for the first load. Video needs a poster image and must not be needed to understand the offer
- 3D only when turning the object around tells them something. Load it after the text, with a picture in its place first

**Pictures.** The user's real photos come first, then drawing with SVG, CSS or canvas, then generated or stock. Never present a generated person, place, product or result as real. If a photo is missing, the page must still look finished: draw something in its place, and put what to shoot, from where and at what time of day in `LAUNCH.md`. Visitors should never read notes meant for the owner.

Draw with care, since drawing carries most pages without photos. Give it texture, overlap, uneven edges, light from one side, and a few details only this trade would know. A picture makes claims as well: if it shows a wheel being straightened, that had better be part of the service. A flat icon in the middle of an empty space isn't an illustration.

**Form.** Ask only for what changes what you do next. Visible labels, correct input types, errors that say how to fix it, and a success message saying who will be in touch and when. A box agreeing to texts is separate, optional and never already ticked. Until the user connects it, the form must not pretend to have sent anything.

Make the next step real, not just drawn. Ask what they already use, or see it in their site: a calendar, booking tool, shop or inbox. Build the form so one setting connects it, write the setup steps in `LAUNCH.md` in plain words, and test it against a stand-in. If they have nothing, suggest the simplest free or cheap choice. Don't fill gaps with guessed opening times, areas or cancellation terms to make a booking system look complete: leave those settings blank for them.

**Small print that builds trust.** Include what applies, and look up the rule for the customer's country:

- Contact details collected: a privacy page saying what is kept and why
- Ad tracking: a consent choice before it loads, where the law asks for one
- Subscriptions: price, how often, and how to cancel, right beside the button
- Bookings or sales made at home or online: any cooling-off right

**Gaps.** A fact people need before saying yes, such as whether parts cost extra, shows as a bracketed blank so it can't be missed. An optional section with nothing in it yet, such as reviews, is left off the page and listed in `LAUNCH.md`.

## Marks the gate reads

- Put `data-cta` on every button or link that is the main action
- The headline is the only `<h1>` and matches `promise` in the brief
- Mark missing facts with square brackets, such as `[phone number]`
