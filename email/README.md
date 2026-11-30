# Sideline Picks email list

Short emails, about twice a month (weekly from late November to December 20), each built around one idea with 3 or 4 picks.

## The one rule that matters: no Amazon links in emails

Amazon's Associates Program Operating Agreement does not allow Special Links (our tagged links) in emails, newsletters or other offline or downloadable content. Breaking it can close the Associates account. So every product in an email links to **its page on this site** (`/picks/<slug>.html` or a gift guide), and those pages hold the tagged "Check price on Amazon" buttons. The build check (`tests/test_build.py`) fails if any draft in this folder contains a link to Amazon.

Also keep out of emails: prices, star ratings, and Amazon product photos (Amazon only allows those live from its API). Use our own pin art or lifestyle photos from `/pins/`.

## How sign-ups are collected

The form on the site posts to **Netlify Forms** (form name `newsletter`), so it works before an email provider is chosen. Fields: `email`, `shopping_for` (optional), `source` (the page they signed up on). Spam is caught by a honeypot field.

One-time setup in Netlify: **Site configuration → Forms → Enable form detection**, then redeploy. Sign-ups appear under **Forms → newsletter** and can be exported as CSV.

To send sign-ups straight to a provider instead, put its form endpoint in `config.json` → `newsletter.form_action` and its name in `newsletter.provider` (the privacy policy picks that up), then rebuild. Until then, import the Netlify CSV into the provider.

## Recommended provider: MailerLite (free plan)

| | MailerLite Free | Kit Free |
|---|---|---|
| Subscribers | 250 | 10,000 |
| Emails per month | 2,500 | Unlimited broadcasts |
| Welcome sequence (automation) | Yes, 3 automations of up to 5 steps | No (paid plans only) |
| Branding | MailerLite logo in emails | Kit branding |

MailerLite fits now because the welcome sequence below needs an automation. Moving to Kit's free plan makes sense later if the list passes 250 and the welcome sequence can be dropped or the paid plan is worth it.

Every email must include the physical mailing address (CAN-SPAM) and an unsubscribe link; both providers add these in the footer once the account address is set. A P.O. box works for the address.

## Links

All site links carry UTM tags so Netlify or analytics can show which email drove the click: `?utm_source=newsletter&utm_medium=email&utm_campaign=<file name>`.

## Files

| File | Send | Type |
|---|---|---|
| welcome-1.md | Right after sign-up | Automation |
| welcome-2.md | 3 days later | Automation |
| 01-stocking-stuffers.md | Thu Dec 3 | Campaign |
| 02-pickleball.md | Tue Dec 8 | Campaign |
| 03-golfer.md | Fri Dec 11 | Campaign |
| 04-cold-weather-fans.md | Tue Dec 15 | Campaign |
| 05-new-year-home-gym.md | Mon Dec 28 | Campaign |

Shipping cutoffs change every year, so check Amazon's holiday delivery dates before sending the December 15 email and adjust the "order by" line.
