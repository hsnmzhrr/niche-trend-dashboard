"""Niche Dashboard, step 1: pull top videos for a niche from the YouTube Data API.

Setup:
    1. Get a free API key: https://console.cloud.google.com -> enable "YouTube Data API v3"
    2. export YOUTUBE_API_KEY=your_key

Usage:
    python fetch.py --query "personal finance" --max 50
"""

import argparse
import csv
import os
import sys

import requests

SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"


def api_key():
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        sys.exit("Set YOUTUBE_API_KEY first. Free at console.cloud.google.com (YouTube Data API v3).")
    return key


def search_videos(query: str, max_results: int, key: str) -> list[str]:
    """Search for videos, return video IDs. Paginates in blocks of 50."""
    ids, page_token = [], None
    while len(ids) < max_results:
        params = {
            "part": "id", "q": query, "type": "video", "order": "viewCount",
            "maxResults": min(50, max_results - len(ids)), "key": key,
            "relevanceLanguage": "en",
        }
        if page_token:
            params["pageToken"] = page_token
        r = requests.get(SEARCH_URL, params=params, timeout=30)
        r.raise_for_status()
        data = r.json()
        ids += [item["id"]["videoId"] for item in data.get("items", [])]
        page_token = data.get("nextPageToken")
        if not page_token:
            break
    return ids[:max_results]


def video_stats(video_ids: list[str], key: str) -> list[dict]:
    """Fetch title, channel, stats, duration, publish date for each video."""
    rows = []
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i + 50]
        r = requests.get(VIDEOS_URL, params={
            "part": "snippet,statistics,contentDetails",
            "id": ",".join(batch), "key": key,
        }, timeout=30)
        r.raise_for_status()
        for item in r.json().get("items", []):
            sn, st = item["snippet"], item.get("statistics", {})
            rows.append({
                "video_id": item["id"],
                "title": sn["title"],
                "channel": sn["channelTitle"],
                "published": sn["publishedAt"][:10],
                "duration": item["contentDetails"]["duration"],  # ISO 8601, e.g. PT12M4S
                "views": int(st.get("viewCount", 0)),
                "likes": int(st.get("likeCount", 0)),
                "comments": int(st.get("commentCount", 0)),
            })
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--query", required=True, help='Niche search query, e.g. "personal finance"')
    p.add_argument("--max", type=int, default=50, help="Number of videos to pull")
    p.add_argument("--out", default="videos.csv")
    args = p.parse_args()

    key = api_key()
    print(f"Searching top {args.max} videos for: {args.query}")
    ids = search_videos(args.query, args.max, key)
    rows = video_stats(ids, key)

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} videos -> {args.out}")


if __name__ == "__main__":
    main()
