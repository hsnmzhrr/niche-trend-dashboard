"""Niche Dashboard, step 2: analyze videos.csv and produce charts.

Usage:
    python analyze.py --input videos.csv --niche "personal finance"
"""

import argparse
import re
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

STOPWORDS = set("""a an and are as at be but by for from has have how i if in is it its of on or
that the this to was what when where which who why will with you your""".split())


def parse_duration(iso: str) -> float:
    """ISO 8601 duration (PT12M4S) -> minutes."""
    h = re.search(r"(\d+)H", iso)
    m = re.search(r"(\d+)M", iso)
    s = re.search(r"(\d+)S", iso)
    return (int(h.group(1)) if h else 0) * 60 + (int(m.group(1)) if m else 0) + (int(s.group(1)) if s else 0) / 60


def title_words(titles: pd.Series) -> Counter:
    words = Counter()
    for t in titles:
        for w in re.findall(r"[a-z']+", t.lower()):
            if w not in STOPWORDS and len(w) > 2:
                words[w] += 1
    return words


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", default="videos.csv")
    p.add_argument("--niche", default="niche")
    args = p.parse_args()

    df = pd.read_csv(args.input)
    df["minutes"] = df["duration"].apply(parse_duration)
    df["published"] = pd.to_datetime(df["published"])

    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    fig.suptitle(f"Niche analysis: {args.niche} (n={len(df)})", fontsize=14)

    # 1. View distribution (log scale, because YouTube views are power-law)
    axes[0, 0].hist(df["views"], bins=20, color="#1B2A4A")
    axes[0, 0].set_xscale("log")
    axes[0, 0].set_title("View distribution (log scale)")
    axes[0, 0].set_xlabel("views")

    # 2. Top title words
    top = title_words(df["title"]).most_common(12)
    axes[0, 1].barh([w for w, _ in reversed(top)], [c for _, c in reversed(top)], color="#1B2A4A")
    axes[0, 1].set_title("Most common title words")

    # 3. Duration vs views
    axes[1, 0].scatter(df["minutes"], df["views"], alpha=0.6, color="#1B2A4A")
    axes[1, 0].set_yscale("log")
    axes[1, 0].set_title("Duration vs views")
    axes[1, 0].set_xlabel("minutes")

    # 4. Publish year distribution
    df["published"].dt.year.value_counts().sort_index().plot(
        kind="bar", ax=axes[1, 1], color="#1B2A4A")
    axes[1, 1].set_title("Top videos by publish year")

    plt.tight_layout()
    out = f"dashboard_{args.niche.replace(' ', '_')}.png"
    plt.savefig(out, dpi=150)

    # Console summary
    print(f"\nNICHE: {args.niche}")
    print(f"Videos analyzed: {len(df)}")
    print(f"Median views: {df['views'].median():,.0f}")
    print(f"Median length: {df['minutes'].median():.1f} min")
    print(f"Unique channels in top {len(df)}: {df['channel'].nunique()}")
    print(f"Top title words: {', '.join(w for w, _ in top[:6])}")
    print(f"Chart -> {out}")


if __name__ == "__main__":
    main()
