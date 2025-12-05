"""Analysis module for processing Reddit posts and ranking stock tickers."""

from spacy_processor import process_posts
from fmp_client import matching_possible_tickers


def get_ranked_tickers():
    posts = process_posts()
    scores = {}
    info = {}

    for post in posts:
        entities = post.get("entities", [])
        for ent in entities:
            name = ent.get("text")
            if not name:
                continue

            match = matching_possible_tickers(name)
            if not match:
                continue

            symbol = match["ticker"]
            sentiment = ent.get("local_sentiment", 0.0)

            scores[symbol] = scores.get(symbol, 0.0) + 1.0 + sentiment
            info[symbol] = match

    ranked = []
    for symbol in scores:
        ranked.append(
            {
                "symbol": symbol,
                "info": info.get(symbol),
                "score": scores[symbol],
            }
        )

    ranked.sort(key=lambda item: item["score"], reverse=True)
    return ranked