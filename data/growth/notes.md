# Growth notes (nightly marketing agent)

## 12/21/2026
- Report scores source: neither reachable. data/growth/history.csv and data/growth/reports/ are not in the repo, and /mnt/project-files/growth/ is not mounted in this cloud run. Site-click (utm) numbers not used yet.
- Measured: Buffer list_posts (sent, last 14 days) = 0 posts on all five channels; aggregated metrics 7d and 28d = 0 posts / 0 reactions / 0 comments. Account created 12/20/2026, so there is nothing to compare yet. 15 posts are scheduled for 12/22–12/23 at 10:30 AM and 5:30 PM ET (other threads).
- Plan for 12/22/2026: theme "Last-minute golf gifts"; opening "Last-Minute Golf Gifts: Today's Best Markdowns"; times kept at 08:00 / 12:30; "send this to" share prompt in the short caption; keyword tags #golfdeals #golfgifts.
- Research: Instagram Reels rank mainly on sends per reach and watch time (SocialPilot, 12/18/2026); TikTok rewards search keywords in captions and on-screen text, 3–5 hashtags (Buffer TikTok guide); X link posts get very low reach without Premium (Buffer, 10/14/2025); YouTube Shorts favor fresh uploads (Search Engine Journal, 12/2025). Coming up: after-Christmas sales 12/26; TaylorMade has no new driver in 2027 (Golf Digest, 05/15/2026); new 2027 drivers on tour (Golf Monthly); PGA Tour 2027 opens at The American Express 01/18–01/24/2027, then The Sentry at Torrey Pines (pgatour.com).
- Sources: socialpilot.co/blog/instagram-reels-algorithm; buffer.com/library/tiktok-algorithm; buffer.com/resources/links-on-x; searchenginejournal.com/youtube-shorts-algorithm-may-now-favor-fresh-over-evergreen/562661; golfdigest.com/story/taylormade-wont-introduce-a-new-driver-in-2027-moving-to-two-year-product-cycle; golfmonthly.com/news/new-drivers-2027-what-we-know-and-who-is-using-them; pgatour.com/article/news/latest/2026/08/26/pga-tour-announces-2027-schedule-through-tour-championship
- Note for the report thread: if it commits history.csv and reports/ under data/growth/, this job can join site clicks to posts.

### DJ to-do
- Reply to every comment in the first hour after the 8:00 AM carousel and 12:30 PM short; a brand-new account needs that early engagement signal most.
- Share the 12:30 PM Reel to your Instagram Story with a link sticker to the site, since Instagram ranks on sends and Story shares.
- Check the bio link on Instagram and TikTok goes to the site with a tag (e.g. ?utm_source=instagram&utm_medium=bio) so the reports can count bio clicks.

## 12/22/2026
- Report scores source: neither reachable (no data/growth/history.csv or data/growth/reports/ in the repo; /mnt/project-files/growth/ not mounted in this cloud run). Site clicks by utm not used; Buffer reports 0 link clicks on Facebook and X.
- Measured (Buffer, first day with sent posts): 21 sent posts; aggregate 7d = 17 posts, 10 reactions, 0 comments, 0.86% engagement (28d the same). Top: YouTube "Winter golf: what Hi-Vis dreams about when it snows" 637 views (6b2adc7da7f3c175858bf64e), YouTube "Golf gift fail: Hi-Vis expected a new driver" 456 views, TikTok 8:00 AM carousel 63 views / 1 share. Instagram, Facebook and X: 0-4 views per post. YouTube 8:30 AM deal walkthrough: no valid number (Buffer read it 2 min after posting; post later deleted). 8:00 PM posts have no metrics yet.
- Problem: the 8:00 PM YouTube post on 12/22 failed with Buffer's daily posting limit. Buffer caps YouTube Shorts at 3 per channel per 24 h on paid plans (1 on Free). 12/23 has 4 YouTube posts scheduled (9:00 AM, 12:00 PM, 2:30 PM short, 8:00 PM), but the morning job skips YouTube for the 2:30 PM deals Short when 3 are already scheduled (correction, website thread).
- Plan for 12/23/2026: theme "Golf gift ideas two days before Christmas"; opening "Golf Gift Ideas on Sale Today, Two Days Before Christmas"; times kept at 08:00 / 14:30; removed "send this to" from the short caption (engagement bait); #golfgifts on all platforms.
- Research: YouTube Shorts lean on freshness (under ~30 days) and search; clear keywords and a year in titles help (TunePocket, 12/09/2025, unconfirmed by YouTube). TikTok photo carousels get more saves and keep gaining views for 5-7 days; 5-6 slides and keyword text on slides do best (TT Calculator, 02/2026). Coming: after-Christmas sales from 12/26; Tour Edge Exotics HB / Max 2.0 / Lite irons on pre-order, in stores 01/15/2027 (Plugged In Golf, 12/15/2026).
- SEO suggestion: YouTube titles that start with a search phrase ("Golf gift fail", "Winter golf") got views; deal-list titles did not. Suggest Short titles like "Golf gifts under $50 for 12/23/2026" or "Golf deals today: ..." with the brand named.
- Sources: support.buffer.com/articles/daily-posting-limits-kJ0JtpsdvD; tunepocket.com/youtube-shorts-algorithm-update-focus-on-freshness-and-search; ttcalculator.net/guides/growth/tiktok-photo-carousel-engagement; pluggedingolf.com/golf-news-december-15-2026

### DJ to-do
- Decide which YouTube post to drop or move on 12/23: Buffer allows only 3 YouTube Shorts a day, the morning job keeps the deals Short off YouTube when 3 are already scheduled, and the 8:00 PM one already failed on 12/22. YouTube is where the views are, so the Hi-Vis story Shorts should keep their slots.
- Make more Hi-Vis story Shorts like "Winter golf" and "Golf gift fail" (they got 637 and 456 views; the deal walkthrough has no valid number to compare).
- Share the 8:00 AM carousel and the 2:30 PM Reel to your Instagram Story; Instagram and Facebook reach is near zero on the new account.
