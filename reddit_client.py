"""Fetching subreddit's posts' title and body text."""

import os
import praw

def initialize_reddit_client() -> praw.Reddit:
    """Initialize the PRAW client using environment variables."""
    return praw.Reddit(
        client_id=os.getenv("REDDIT_CLIENT_ID"),
        client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
        user_agent=os.getenv("REDDIT_USER_AGENT"),
    )

def get_posts(
    reddit_client: praw.Reddit,
    subreddit: str = "wallstreetbets+stocks+investing+options",
    limit: int = 200,
    time_filter: str = "week"
) -> list[dict]:
    """Fetch top posts of the week from indicated subreddit(s)."""
    sub = reddit_client.subreddit(subreddit)
    
    posts = []

    for post in sub.top(time_filter=time_filter, limit=limit):
        if not post.is_self:
            continue
        
        title = post.title or ""
        selftext = post.selftext or ""
        
        if (len(selftext.split()) < 2) and (len(title.split()) < 2):
            continue
        
        post_data = {
            "post_id": post.id,
            "title": title,
            "selftext": selftext,
            "source_subreddit": str(post.subreddit.display_name),
            "score": int(post.score),
        }
        posts.append(post_data)

    return posts