"""Returns reddit post data fed through spaCy and VADER."""

import spacy
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from nltk.corpus import stopwords
import re
from reddit_client import initialize_reddit_client, get_posts

nlp = spacy.load("en_core_web_md")
vader = SentimentIntensityAnalyzer()

def normalize(text: str) -> str:
    """Removes links and whitespace from Reddit data."""
    if not text:
        return ""
    
    text = re.sub(r'\[.*?\]\s*\(.*?\)|\s?https?://\S+|\s?www\.\S+',
    '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    text = text.lower()
    
    return text

window_size = 8

def get_window_sentiment(doc: spacy.tokens.Doc,
    ent: spacy.tokens.Span,
    analyzer: SentimentIntensityAnalyzer
) -> float:
    """Gets VADER sentiment from text surrounding entity."""
    start = max(0, ent.start - window_size)
    end = min(len(doc), ent.end + window_size)
    window_span = doc[start:end]
    window_text = window_span.text
    sentiment_scores = analyzer.polarity_scores(window_text)["compound"]
    return sentiment_scores

english_stopwords = set(stopwords.words('english'))

def process_posts() -> list:
    """Checks and returns ORG entities and tokens that could be tickers with sentiment scores."""
    reddit = initialize_reddit_client()
    posts: list[dict] = get_posts(reddit)
    
    processed_posts: list[dict] = []
    
    for post in posts:
        title = post.get("title", '')
        selftext = post.get("selftext", '')
        
        clean_title = normalize(title)
        clean_selftext = normalize(selftext)
        clean_full_text = f"{clean_title} {clean_selftext}"
        
        doc = nlp(clean_full_text)
        
        tickers_to_check: list[dict] = []
        
        for token in doc:
            token_text = token.text
            
            if (re.fullmatch(r'^[A-Z]{2,5}$', token_text) and
                token_text.lower() not in english_stopwords):
                token_span = doc[token.i: token.i + 1]
                local_sentiment = get_window_sentiment(doc, token_span, vader)
                
                tickers_to_check.append({
                    "text": token_text,
                    "label": "possible_ticker",
                    "local_sentiment": local_sentiment,
                })
            
        for ent in doc.ents:
            if ent.label_ == "ORG":
                local_sentiment = get_window_sentiment(doc, ent, vader)
                
                tickers_to_check.append({
                    "text": ent.text,
                    "label": ent.label_,
                    "local_sentiment": local_sentiment,
                })

        processed_posts.append({
            "title": title,
            "entities": tickers_to_check,
        })
    return processed_posts