# Daily website batch: the standard (same quality as the Tulsa 18)

Run in THIS chat session (it has git push to gabrielruben-1/sites, Composio Gmail, Firecrawl, local QA). Never send emails: drafts only. Jibi reads and sends.

Target per run: 10-15 new businesses in ONE city. City order: Wichita KS, Oklahoma City OK, Omaha NE, Little Rock AR, Des Moines IA, Knoxville TN, Chattanooga TN, Boise ID, Spokane WA, Fort Wayne IN, Lubbock TX, Shreveport LA, Springfield MO, Lexington KY, then other US cities of 100k-700k. Track which cities are done in /home/claude/v4/CITIES.md.

## 1. Find leads (Firecrawl)
- firecrawl-maps businesses/search "<trade> in <City ST>" for trades: roofing, lawn care, landscaping, pest control, electrician, HVAC, auto repair, fence, concrete, painting. Keep: rating >= 4.5, 20+ reviews, has a website.
- Scrape each website (branding, images, markdown). Keep ONLY if (a) a public email on the site and (b) a specific, visible, true problem (stale copyright year, placeholder/template text, broken images, duplicated text, leftover cart, wrong links, no pinch-zoom, typos in name, very dated).
- Skip anyone already contacted: search Gmail drafts + sent for the email (Composio GMAIL_FETCH_EMAILS / list drafts) and the repo for an existing slug.

## 2. Data per business (all18.json format, see _tools/tulsa18.json)
- slug, trade, name, short, kind, city, headline (their tagline if good), sub, phone (or none -> email mode), email, addr, hours, ink+acc (from their logo/brand; check logo by eye), rating + reviews_n (Google; badge hidden automatically if < 8 reviews or < 4.5), services (4-8, real), why (3-4 real facts), towns (real), faq + steps only from facts on their own site.
- Reviews: firecrawl-maps businesses/reviews count 40 -> use the selection code in this file's sibling /home/claude/v4/pick_quotes.py logic (5 different real-named reviewers, 1 verbatim sentence each, no negatives).
- Photos: put candidates in preview/photos.json and LOOK at them with preview/view.html?g=slugs in the built-in browser. Use their own photos for hero/gallery/spotlight only after seeing them. Logo: only use one you've seen. If the browser is unavailable, use stock hero + text wordmark (never unseen images).
- Hero video for roof/auto/paint if no good own hero (URLs in _tools/tulsa18.json).

## 3. Build + QA + publish
- `python3 /home/claude/sites/gen7.py <city>.json out` ; QA: `python3 /home/claude/qa/qa.py` (edit OUT path) must print OK for every site.
- Copy to repo /home/claude/gh-sites/<slug>/index.html, commit as Gabriel Ruben, push, wait ~2 min, verify live with Firecrawl scrape maxAge 0 (look for 'fitMark').

## 4. Drafts (Composio GMAIL_CREATE_EMAIL_DRAFT, is_html false, include_signature false)
Subject: quick idea for <Business>'s site
Body (plain text, link exactly https://gabrielruben-1.github.io/sites/<slug>/):
Hi <first name or there>,

Came across your site while looking at <trade> in <City>. <1-2 sentences: the specific true problem and why it costs customers.>

I put together a quick sample of how it could look: https://gabrielruben-1.github.io/sites/<slug>/

Let me know if you'd be interested. If not, no worries at all.

Kind regards,
Gabriel Ruben

Strada Comunale di Pecetto 311/5, 10134 Torino, Italy · Not interested? Just reply "no thanks."

Then raw-decode one draft to confirm the link is clean (no google.com/url).

## 5. Report to Jibi (SendUserMessage): city, count, 3 best links, anything skipped and why.
Then schedule the next run with send_later for the next morning ~08:15 Europe/Madrid.

## Added Dec 22
- Real photos first: pull each business's own job photos from its website through the browser (HARV snippet: fetch homepage + gallery/project/about pages, keep images >=600px), look at every one, then set hero/gallery/gallery_caps/quote_img. Never use a photo whose content clashes with the headline (e.g. snow plows on a lawn site).
- gen7: accordion gallery (4-8 photos), exploded roof scene for roofers, hero cursor depth.
- After making drafts, label each in Gmail: Label_3 "1. Send first" (best 5), Label_4 "2. Send second", Label_5 "3. Wait". Tell Jibi the tiers.
