from textblob import TextBlob
import logging
from typing import Optional, Dict

logger = logging.getLogger(__name__)


def analyze_sentiment(text: str) -> Optional[Dict[str, any]]:
    """Analyze sentiment using TextBlob - simple and lightweight."""
    if not text or not text.strip():
        logger.warning("Empty text provided for sentiment analysis")
        return None
    
    # Truncate text if too long (TextBlob can be slow on very long text)
    if len(text) > 5000:
        text = text[:5000]
    
    try:
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        
        # Map polarity to sentiment label
        # polarity ranges from -1 (negative) to 1 (positive)
        if polarity > 0.1:
            label = "positive"
        elif polarity < -0.1:
            label = "negative"
        else:
            label = "neutral"
        
        # Convert polarity to confidence score (0-1)
        score = abs(polarity)
        
        logger.debug(f"Sentiment analyzed: {label} (polarity: {polarity:.3f})")
        
        return {
            "label": label,
            "score": round(score, 4)
        }
    except Exception as e:
        logger.error(f"Error during sentiment analysis: {e}")
        return None
