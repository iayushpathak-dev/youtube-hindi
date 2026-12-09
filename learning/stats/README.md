# Channel numbers (input for the mm-analyst agent)

Every few days, drop a fresh export here. Either:

- **YouTube Studio → Analytics → Advanced mode → Export current view → CSV**, saved as `studio-YYYY-MM-DD.csv`, or
- copy `TEMPLATE.csv` to `manual-YYYY-MM-DD.csv` and fill one row per video from YouTube Studio → Content → the video → Analytics (48h after publish).

Also note the totals the monetization tracker needs (Studio → Earn shows them): subscribers, public watch hours (last 365 days), Shorts views (last 90 days). Add them as a row with `episode_id` = `CHANNEL_TOTAL`.

Numbers are dated snapshots. The analyst never guesses a number that is not here.
