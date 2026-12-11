# Watchlist

The Cloudflare Pages site starts from a compact embedded title snapshot, checks `watchlist-index.json` periodically, renders up to 60 titles per page, and fetches detail groups only when a title is opened. The Roku companion copies a title for official Roku Search; it is not a Roku channel and does not auto-launch streaming apps.

## Refreshing the site

After replacing the public `watchlist.json` snapshot, run `python3 scripts/split-watchlist.py` and deploy the index and details together. If the Cloudflare Pages project uses Git integration, set its build command to that script to regenerate files automatically on deployments. No private viewing-history file should ever be added to this public repository. The page only reads an imported file locally for the current tab. Unanswered titles stay Unknown.
