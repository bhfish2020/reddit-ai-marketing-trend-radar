"""Read-only Reddit AI marketing trend radar.

This script is intentionally minimal. It reads public subreddit posts through
Reddit-approved API credentials and prints broad trend candidates for private
content planning.

It does not post, comment, vote, message users, moderate communities, build user
profiles, or train AI/ML models.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterable

import praw
from dotenv import load_dotenv

DEFAULT_SUBREDDITS = [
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

KEYWORDS = [
    "ai",
    "chatgpt",
    "automation",
    "seo",
    "ads",
    "marketing",
    "content",
    "agency",
    "lead gen",
    "sales",
    "workflow",
]


@dataclass(frozen=True)
class TrendCandidate:
    subreddit: str
    title: str
    url: str
    score: int
    comments: int
    created_utc: str

    @property
    def simple_score(self) -> int:
        """Simple ranking signal for private review, not user profiling."""
        return int(self.score) + int(self.comments) * 3


def get_reddit() -> praw.Reddit:
    load_dotenv()
    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    user_agent = os.getenv("REDDIT_USER_AGENT")

    missing = [
        name
        for name, value in {
            "REDDIT_CLIENT_ID": client_id,
            "REDDIT_CLIENT_SECRET": client_secret,
            "REDDIT_USER_AGENT": user_agent,
        }.items()
        if not value
    ]
    if missing:
        raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")

    return praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent,
    )


def relevant(title: str) -> bool:
    lower = title.lower()
    return any(keyword in lower for keyword in KEYWORDS)


def collect_candidates(
    reddit: praw.Reddit,
    subreddits: Iterable[str] = DEFAULT_SUBREDDITS,
    limit_per_feed: int = 10,
) -> list[TrendCandidate]:
    candidates: list[TrendCandidate] = []

    for subreddit_name in subreddits:
        subreddit = reddit.subreddit(subreddit_name)
        feeds = [
            subreddit.hot(limit=limit_per_feed),
            subreddit.rising(limit=limit_per_feed),
            subreddit.top(time_filter="week", limit=limit_per_feed),
        ]
        for feed in feeds:
            for post in feed:
                if getattr(post, "stickied", False):
                    continue
                if not relevant(post.title):
                    continue
                created = datetime.fromtimestamp(post.created_utc, tz=timezone.utc).isoformat()
                candidates.append(
                    TrendCandidate(
                        subreddit=subreddit_name,
                        title=post.title,
                        url=f"https://www.reddit.com{post.permalink}",
                        score=int(post.score),
                        comments=int(post.num_comments),
                        created_utc=created,
                    )
                )

    deduped: dict[str, TrendCandidate] = {}
    for item in candidates:
        deduped[item.url] = item

    return sorted(deduped.values(), key=lambda item: item.simple_score, reverse=True)


def main() -> None:
    reddit = get_reddit()
    candidates = collect_candidates(reddit)

    print("Read-only AI marketing trend candidates")
    print("No Reddit content should be copied verbatim into public content. Use these as broad signals only.\n")

    for item in candidates[:25]:
        print(f"[{item.subreddit}] score={item.score} comments={item.comments}")
        print(item.title)
        print(item.url)
        print()


if __name__ == "__main__":
    main()
