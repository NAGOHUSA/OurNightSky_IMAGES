# Our Night Sky supporters relay

Shows Buy Me a Coffee supporters on the 24/7 stream ("☕ Thank you, Sarah!") and runs paid **"Dedicate tonight's sky"** banners that Greg approves first.

```
Buy Me a Coffee ──webhook──> Cloudflare Worker (this folder, free plan) ──/feed──> stream page (polls every 30 s)
                                     └── /admin?key=…  Greg approves or edits dedications from his phone
```

What appears on screen:
- **Thank-you card** (bottom left, 9 s): supporter's first name only, never the amount, email or note. Anonymous supporters show as "a friend". Names pass the same family-friendly filter as chat.
- **Dedication banner** (under the title, sky screens only): only after Greg approves it, and for 24 hours (`DEDICATE_HOURS`).
- Supports that arrived while the stream was off are not replayed after 6 hours.

## Set up (about 10 minutes)
1. **Cloudflare → Workers & Pages → Create → Worker**, name it `ons-supporters`, paste `worker.js`, Deploy. (Or with the CLI: `npx wrangler deploy` in this folder.)
2. **Storage → KV → Create namespace** `SUP`. In the Worker: **Settings → Bindings → KV namespace**, variable name `SUP`.
3. Worker **Settings → Variables and secrets**: add secret `ADMIN_KEY` (any long phrase, used to open the approval page). Plain-text vars `DEDICATE_WORD` = `dedicat` and `DEDICATE_HOURS` = `24` are optional.
4. **Buy Me a Coffee → Integrations → Webhooks → New webhook**. URL: `https://ons-supporters.<your-subdomain>.workers.dev/bmc`. Events: donation.created, extra_purchase.created, membership.started, recurring_donation.started. Copy its **signing secret** into a Worker secret named `BMC_SECRET`. Then send a test event.
5. In OBS, add `&sup=https://ons-supporters.<your-subdomain>.workers.dev` to the end of the Browser source URL, then Refresh.
6. Bookmark `https://ons-supporters.<your-subdomain>.workers.dev/admin?key=YOUR_ADMIN_KEY` on your phone. That page is where you approve dedications.

## Buy Me a Coffee setup
**Extra (shop item): "Dedicate tonight's sky"**, suggested $15
- Description: *Light up tonight's live sky for someone you love. Your words appear on the Our Night Sky 24/7 stream for 24 hours, for a birthday, an anniversary, a memorial, or just because. Every dedication is read by a person before it goes on screen.*
- Question to buyer: *Who is tonight's sky for? One short line, for example "For Mom, on her 70th birthday"*
- The title must contain "Dedicate" (that is how the relay recognizes it).

**Memberships (suggested)**
| Level | Price | Perks |
|---|---|---|
| Stargazer | $3/mo | On-screen welcome on the stream · name in the monthly thank-you post · a monthly phone wallpaper from Greg's astrophotography |
| Star Keeper | $7/mo | Everything above · full-resolution downloads of new photos · early access to new videos · a behind-the-scenes post each month |
| Night Watch | $15/mo | Everything above · one free sky dedication each month · 15% off merch |

Keep the wording "support" or "tip", not "donation" (Our Night Sky is not a registered nonprofit, so gifts are not tax-deductible). No raffles or giveaways tied to payment.

Design and support by Nagoh Creative.
