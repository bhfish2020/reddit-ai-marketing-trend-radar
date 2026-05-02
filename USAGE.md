# Usage

## 1. Install dependencies

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

## 2. Configure credentials

Copy `.env.example` to `.env` and add Reddit-approved API credentials:

```bash
cp .env.example .env
```

Required values:

- `REDDIT_CLIENT_ID`
- `REDDIT_CLIENT_SECRET`
- `REDDIT_USER_AGENT`

Do not commit `.env` or any secrets.

## 3. Run read-only trend check

```bash
python trend_radar.py
```

The script prints public post links and metadata for private review. It is not intended to copy Reddit content into public posts.

## Operating rules

- Use approved Reddit API credentials only.
- Respect Reddit rate limits.
- Keep usage low-volume.
- Do not post, comment, vote, or message users.
- Do not build user profiles.
- Do not infer sensitive traits.
- Do not use Reddit data to train AI or ML models.
- Do not resell or redistribute Reddit data.
- Use findings only as broad trend signals for original content.
