"""Daily AI marketing idea puller from public Reddit RSS feeds.

No Reddit API credentials required. This reads public RSS feeds, extracts
high-level trend signals, and writes a Markdown brief for original content
planning. Do not copy Reddit posts/comments verbatim into public content.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
import textwrap
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

SUBREDDITS = [
    "marketing",
    "digital_marketing",
    "SEO",
    "PPC",
    "socialmedia",
    "Entrepreneur",
    "SaaS",
    "smallbusiness",
    "artificial",
    "ChatGPT",
    "LocalLLaMA",
]

AI_MARKETING_KEYWORDS = {
    "ai": 8,
    "chatgpt": 10,
    "automation": 8,
    "seo": 8,
    "content": 6,
    "marketing": 6,
    "ads": 7,
    "ppc": 7,
    "agency": 6,
    "lead": 5,
    "sales": 5,
    "workflow": 6,
    "tool": 5,
    "google": 5,
    "search": 5,
    "llm": 8,
    "mcp": 7,
    "brand": 5,
    "email": 5,
    "local": 4,
}

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "what", "how", "are",
    "you", "your", "have", "has", "was", "but", "not", "can", "all", "use",
    "using", "they", "their", "about", "into", "why", "when", "where", "who",
    "will", "would", "should", "could", "any", "new", "get", "got", "out",
    "more", "most", "just", "been", "like", "than", "then", "them", "our",
}

ATOM = "{http://www.w3.org/2005/Atom}"


@dataclass
class Post:
    subreddit: str
    feed: str
    title: str
    url: str
    published: str
    summary: str
    score: int


def clean_text(value: str) -> str:
    value = re.sub(r"<[^>]+>", " ", value or "")
    value = html.unescape(value)
    value = re.sub(r"\s+", " ", value).strip()
    return value


def fetch_feed(subreddit: str, feed: str, timeout: int = 20) -> str:
    url = f"https://www.reddit.com/r/{subreddit}/{feed}/.rss"
    if feed == "top":
        url += "?t=week"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "reddit-ai-marketing-trend-radar-rss/0.1"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def parse_feed(subreddit: str, feed: str, xml_text: str) -> list[Post]:
    root = ET.fromstring(xml_text)
    posts: list[Post] = []
    for entry in root.findall(f"{ATOM}entry"):
        title = clean_text(entry.findtext(f"{ATOM}title") or "")
        summary = clean_text(entry.findtext(f"{ATOM}content") or entry.findtext(f"{ATOM}summary") or "")
        published = clean_text(entry.findtext(f"{ATOM}updated") or entry.findtext(f"{ATOM}published") or "")
        link = ""
        for link_el in entry.findall(f"{ATOM}link"):
            href = link_el.attrib.get("href", "")
            if "reddit.com/r/" in href:
                link = href
                break
        if not link:
            link = entry.findtext(f"{ATOM}id") or ""
        title_lower = title.lower()
        score = sum(weight for key, weight in AI_MARKETING_KEYWORDS.items() if key in title_lower)
        # feed bonus: rising/hot are timely, top is validation
        score += {"rising": 5, "hot": 4, "top": 3}.get(feed, 0)
        if score <= 0:
            # keep a little broader for marketing/SaaS subs
            score = {"marketing": 2, "SEO": 2, "SaaS": 2, "smallbusiness": 2}.get(subreddit, 0)
        if title and link:
            posts.append(Post(subreddit, feed, title, link, published, summary[:350], score))
    return posts


def pull_posts(limit_per_feed: int = 12) -> list[Post]:
    seen: set[str] = set()
    posts: list[Post] = []
    for sub in SUBREDDITS:
        for feed in ("hot", "rising", "top"):
            try:
                parsed = parse_feed(sub, feed, fetch_feed(sub, feed))[:limit_per_feed]
            except Exception as exc:
                print(f"WARN: failed {sub}/{feed}: {exc}", file=sys.stderr)
                continue
            for post in parsed:
                if post.url in seen:
                    continue
                seen.add(post.url)
                posts.append(post)
    return sorted(posts, key=lambda p: p.score, reverse=True)


def phrase_counts(posts: list[Post]) -> list[tuple[str, int]]:
    words: list[str] = []
    for p in posts:
        for w in re.findall(r"[a-zA-Z][a-zA-Z0-9+.-]{2,}", p.title.lower()):
            if w not in STOPWORDS:
                words.append(w)
    return Counter(words).most_common(25)


def angle_for(post: Post) -> str:
    t = post.title.lower()
    if "seo" in t or "google" in t or "search" in t:
        return "AI marketing angle: explain what this means for search visibility, brand trust, or local SEO."
    if "content" in t or "blog" in t or "copy" in t:
        return "AI marketing angle: show why output quality depends on strategy, not just generation."
    if "ads" in t or "ppc" in t or "lead" in t:
        return "AI marketing angle: connect automation to real pipeline quality and follow-up."
    if "tool" in t or "mcp" in t or "workflow" in t or "automation" in t:
        return "AI marketing angle: turn the tool discussion into a practical workflow breakdown."
    if "chatgpt" in t or "ai" in t or "llm" in t:
        return "AI marketing angle: separate hype from useful business implementation."
    return "AI marketing angle: turn the discussion into a practical founder/operator lesson."


def carousel_hook(post: Post) -> str:
    t = post.title.rstrip("?.!")
    if len(t) > 86:
        t = t[:83].rstrip() + "..."
    return f"The AI marketing lesson hidden in: “{t}”"


def write_markdown(posts: list[Post], out: Path) -> None:
    today = datetime.now().strftime("%Y-%m-%d")
    top = posts[:20]
    keywords = phrase_counts(posts)
    by_sub = defaultdict(int)
    for p in posts:
        by_sub[p.subreddit] += 1

    lines = [
        f"# AI Marketing Trend Pull — {today}",
        "",
        "Source: public Reddit RSS feeds. Use as trend signal only; do not copy Reddit posts/comments verbatim.",
        "",
        "## Fast read",
        f"- Posts scanned: {len(posts)}",
        "- Best use today: pick 1 trend, add Brannon's take, generate a 5-slide carousel.",
        "- Locked personal brand palette: #F7FFF7 / #343434 / #FFA400 / #009FFD / #1E91D6",
        "",
        "## Repeated words / signals",
        ", ".join(f"{w} ({c})" for w, c in keywords[:18]),
        "",
        "## Top carousel candidates",
    ]

    for i, p in enumerate(top[:12], 1):
        lines += [
            "",
            f"### {i}. {p.title}",
            f"- Subreddit/feed: r/{p.subreddit} / {p.feed}",
            f"- Relevance score: {p.score}",
            f"- Link: {p.url}",
            f"- Carousel hook: {carousel_hook(p)}",
            f"- {angle_for(p)}",
        ]

    lines += [
        "",
        "## Subreddit coverage",
    ]
    for sub, count in sorted(by_sub.items(), key=lambda item: item[1], reverse=True):
        lines.append(f"- r/{sub}: {count} posts")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=f"output/{datetime.now().strftime('%Y-%m-%d')}-trend-pull.md")
    parser.add_argument("--limit-per-feed", type=int, default=12)
    args = parser.parse_args()

    posts = pull_posts(limit_per_feed=args.limit_per_feed)
    out = Path(args.out)
    write_markdown(posts, out)
    print(out)


if __name__ == "__main__":
    main()
