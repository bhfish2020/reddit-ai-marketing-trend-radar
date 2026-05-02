# Reddit AI Marketing Trend Radar

Private, read-only trend research utility for finding broad AI marketing discussion patterns in public Reddit communities.

This repository exists to document the source code and operating rules for a low-volume Reddit Data API app request.

## Purpose

The tool helps identify high-level trends, repeated questions, and common pain points in public discussions about:

- AI marketing
- SEO
- paid ads
- content marketing
- SaaS
- small business growth
- business automation

The output is private trend notes and original educational content ideas. It is not a Reddit bot that posts, comments, votes, messages users, or moderates communities.

## What the tool reads

The tool is designed to read only limited public data from selected subreddits:

- post title
- post URL / permalink
- subreddit name
- score
- comment count
- timestamp
- limited public comment context when needed to understand the discussion

## What the tool does not do

The tool does not:

- post to Reddit
- comment on Reddit
- vote on Reddit
- send messages
- moderate communities
- collect private data
- build user profiles
- infer sensitive user traits
- resell, license, or redistribute Reddit data
- train AI, machine learning, or large language models on Reddit data
- republish Reddit posts or comments verbatim
- bypass API limits or use scraping to avoid Reddit controls

## Intended use

The tool groups public discussions into broad trend summaries, such as:

- small businesses asking how to use AI for local SEO
- marketers worrying that AI-generated content sounds generic
- founders comparing AI tools for ads, content, and automation
- agencies looking for better ways to repurpose content

These summaries are then used to create original off-platform commentary and educational content. Reddit posts and comments are not copied into public content.

## Target communities

Initial subreddits may include:

- r/marketing
- r/digital_marketing
- r/SEO
- r/PPC
- r/socialmedia
- r/Entrepreneur
- r/SaaS
- r/smallbusiness
- r/artificial
- r/ChatGPT
- r/LocalLLaMA

## Compliance approach

The app is designed to be:

- read-only
- low-volume
- transparent about its purpose
- respectful of Reddit API rate limits
- limited to public data
- focused on broad trend analysis, not individual users

All Reddit API access should use Reddit-approved credentials and comply with Reddit's Developer Terms, Data API Terms, Responsible Builder Policy, and applicable documentation.

## No-credential RSS fallback

While waiting for Reddit Data API approval, this repository also includes `rss_trend_pull.py`, a no-login public RSS trend puller.

It reads public Reddit RSS feeds such as:

- `https://www.reddit.com/r/SEO/top/.rss?t=week`
- `https://www.reddit.com/r/marketing/hot/.rss`
- `https://www.reddit.com/r/ChatGPT/rising/.rss`

This fallback is intended only for broad trend discovery and original content planning. It does not bypass authentication for restricted API endpoints and does not scrape private data.

Run:

```bash
python3 rss_trend_pull.py
```

Output lands in `output/YYYY-MM-DD-trend-pull.md`.

## Status

Early approval-request repository. The first API implementation is intentionally minimal and read-only. The RSS fallback is usable immediately for daily idea pulls.
