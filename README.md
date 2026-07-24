# Niche Trend Dashboard

Pulls the top-performing videos for a YouTube niche via the YouTube Data API v3 and generates a four-chart analysis of how that niche actually behaves: view distribution, winning vocabulary, length-to-performance relationship, and whether the niche is evergreen or trend-driven.

Built to answer a practical question before committing to a content niche: is there room in it, or is it a closed shop?

## Setup

```bash
pip install requests pandas matplotlib
```

Needs a free YouTube Data API v3 key. This comes from Google Cloud Console, not AI Studio:

1. Go to console.cloud.google.com and create or select a project
2. APIs & Services → Library → search "YouTube Data API v3" → Enable
3. APIs & Services → Credentials → Create credentials → API key

The code reads the key from the environment at runtime, never from a file:

```bash
export YOUTUBE_API_KEY=your_key_here        # macOS/Linux
$env:YOUTUBE_API_KEY = "your_key_here"      # Windows PowerShell
```

Free quota is 10,000 units per day. Each `search` call costs 100 units, so a 50-video pull is inexpensive, but the quota is the reason the tool is split into two scripts.

## Two scripts, deliberately

`fetch.py` spends API quota and writes `videos.csv`. `analyze.py` reads that CSV and is free to re-run as often as you like. Separating them means iterating on the analysis never costs quota, and a saved CSV stays reproducible after the underlying rankings change.

```bash
python fetch.py --query "personal finance" --max 50
python analyze.py --niche "personal finance"
```

`fetch.py` hits two endpoints. `search` returns video IDs for the query sorted by view count. `videos` takes those IDs, batched 50 at a time (the API's per-request limit), and returns title, channel, view count, duration, and publish date. Pagination follows `nextPageToken` until the requested count is reached.

Durations arrive as ISO 8601 strings (`PT12M4S`). `parse_duration()` converts them to decimal minutes.

## The four charts

| Chart | Question it answers |
|---|---|
| View histogram, log scale | What does the performance distribution actually look like |
| Title word frequency, stopwords stripped | What vocabulary wins in this niche |
| Duration vs views scatter | Does this niche reward long or short |
| Publish year bars | Evergreen niche or trend-driven |

The view histogram is on a log scale because YouTube views follow a power law. One video at 8M alongside forty at 50K renders as a single bar and dust on a linear axis.

## Example result: personal finance

Real run, 50 videos:

- Median views: 3,729,683
- Median length: 9.2 minutes
- **Unique channels in the top 50: 35**
- Top title words: money, finance, financial, personal (plus `shorts` and `personalfinance`, which are tag fragments — see Limitations)

The channel count is the most useful single number the tool produces, and it is printed in the console summary rather than charted. 35 distinct channels holding the top 50 means the niche is fragmented and a new entrant has room. A niche where 8 channels hold the top 50 is a closed shop, and no amount of production quality changes that.

## Design decisions

- **Official API, not scraping.** The API returns clean structured data and stays within YouTube's terms. Scraping would have been faster to write and worse in every other respect.
- **CSV as the interface between the two scripts.** Human-inspectable, diffable, and reusable by any other tool.

## Limitations (honest ones)

- Title word frequency does not strip hashtag fragments. The personal finance run surfaced `shorts` and `personalfinance` as top words, which are tags rather than vocabulary. The stopword list handles common English words only.
- Ranked by view count alone. A video with 5M views over eight years and one with 5M in a month are treated identically, though the publish-year chart partly compensates.
- Single-query snapshot. Rankings shift, so `videos.csv` is a record of one point in time rather than a live view.
- The API returns the top results for a search query, which is not the same as the top videos in a niche. Query wording affects what comes back.
