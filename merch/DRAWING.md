# Spot Sam sticker drawing: how to run it (NOT live until Greg approves the rules)
1. Entries: everyone who typed SAM in the live chat while Sam was on screen (D1 database `ons-play`, table `sam`, voter starts with `yt:`). One entry per account however many spots. Never add entries for likes, subscriptions or money.
2. On the 1st, run this in the Cloudflare dashboard (D1 > ons-play > Console), with the month's start and end (Eastern) in epoch milliseconds:
   `SELECT voter, MAX(name) name FROM sam WHERE voter LIKE 'yt:%' AND t>=START AND t<END GROUP BY voter ORDER BY RANDOM() LIMIT 9;`
   First 3 = winners, next 6 = alternates in order. Run it once and save the result.
3. Announce the 3 display names on the stream. A winner emails support@nagoh.us within 14 days; reply with a code word to type in live chat from the winning account. Then they email a US mailing address. Never ask for an address in chat.
4. Mail the sticker, then delete the address (30 days at most).
Before launch: check that chat spots really reach the table (`samkey` on the server), publish the rules at live.ournightsky.us/stickers, set `STICKERS_ON=true` in index.src.html, rebuild.
