from flask import Blueprint, request, jsonify
from app.services.news_service import news_service
from app.services.sentiment_service import analyze_sentiment
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
news_bp = Blueprint('news', __name__)

# In-memory storage for news articles
news_cache = []
last_updated = None


@news_bp.route('/', methods=['GET'])
def get_news():
    """Get news with optional filters."""
    category = request.args.get('category')
    sentiment = request.args.get('sentiment')
    
    articles = news_cache.copy()
    
    if category:
        articles = [a for a in articles if a.get("category") == category]
    
    if sentiment:
        articles = [a for a in articles if a.get("sentiment") == sentiment]
    
    return jsonify(articles)


@news_bp.route('/<news_id>', methods=['GET'])
def get_news_by_id(news_id):
    """Get a specific article by ID."""
    article = next((a for a in news_cache if a.get("id") == news_id), None)
    if not article:
        return jsonify({"error": "Article not found"}), 404
    return jsonify(article)


@news_bp.route('/latest/list', methods=['GET'])
def get_latest_news():
    """Get latest news articles - fetches fresh general news if cache is empty."""
    global news_cache, last_updated
    limit = int(request.args.get('limit', 20))
    limit = min(max(limit, 1), 100)  # Clamp between 1 and 100
    
    # If cache is empty, fetch fresh data
    if not news_cache:
        logger.info("Cache empty, fetching fresh news")
        try:
            import asyncio
            raw_articles = asyncio.run(news_service.fetch_news(category="general", limit=limit))
            
            processed_articles = []
            for raw_article in raw_articles:
                normalized = news_service.normalize_article(raw_article)
                
                # Analyze sentiment
                text_to_analyze = normalized.get("content") or normalized.get("description") or normalized.get("title")
                sentiment_result = analyze_sentiment(text_to_analyze)
                if sentiment_result:
                    normalized["sentiment"] = sentiment_result["label"]
                    normalized["sentiment_score"] = sentiment_result["score"]
                
                processed_articles.append(normalized)
            
            # Update cache
            news_cache = processed_articles
            last_updated = datetime.now()
            logger.info(f"Fetched {len(processed_articles)} articles for empty cache")
            
            return jsonify(news_cache[:limit])
        except Exception as e:
            logger.error(f"Error fetching fresh news: {e}")
            return jsonify({"error": "Failed to fetch news", "details": str(e)}), 500
    
    articles = news_cache[:limit]
    return jsonify(articles)


@news_bp.route('/search/results', methods=['GET'])
def search_news():
    """Search news by query."""
    global news_cache, last_updated
    q = request.args.get('q', '')
    category = request.args.get('category')
    sentiment = request.args.get('sentiment')
    limit = int(request.args.get('limit', 20))
    limit = min(max(limit, 1), 100)
    
    if len(q) < 2:
        return jsonify({"error": "Query must be at least 2 characters"}), 400
    
    query_lower = q.lower()
    
    # 1. Search existing cache
    local_articles = [
        a for a in news_cache
        if query_lower in a.get("title", "").lower()
        or query_lower in a.get("description", "").lower()
    ]
    if category:
        local_articles = [a for a in local_articles if a.get("category") == category]
    
    # 2. If we found results in cache, return them to avoid API hits
    if len(local_articles) > 0:
        logger.info(f"Search for '{q}' found {len(local_articles)} results in cache")
        if sentiment:
            local_articles = [a for a in local_articles if a.get("sentiment") == sentiment]
        return jsonify(local_articles[:limit])
        
    # 3. Otherwise, fetch from GNews Search API
    logger.info(f"Search for '{q}' not in cache, fetching from API")
    try:
        import asyncio
        raw_articles = asyncio.run(news_service.fetch_news(query=q, category=category, limit=limit))
        
        processed_articles = []
        for raw_article in raw_articles:
            normalized = news_service.normalize_article(raw_article)
            
            # Analyze sentiment
            text_to_analyze = normalized.get("content") or normalized.get("description") or normalized.get("title")
            sentiment_result = analyze_sentiment(text_to_analyze)
            if sentiment_result:
                normalized["sentiment"] = sentiment_result["label"]
                normalized["sentiment_score"] = sentiment_result["score"]
            
            processed_articles.append(normalized)
            
        # Deduplicate the fetched articles specifically for this response
        req_seen_urls = set()
        req_unique = []
        for article in processed_articles:
            if article.get("url") and article["url"] not in req_seen_urls:
                req_seen_urls.add(article["url"])
                req_unique.append(article)
                
        # Update global cache
        seen_urls = {a.get("url") for a in news_cache if a.get("url")}
        new_unique = []
        for article in req_unique:
            if article.get("url") and article["url"] not in seen_urls:
                seen_urls.add(article["url"])
                new_unique.append(article)
                
        # Prepend new unique articles to cache and cap at 200
        news_cache = (new_unique + news_cache)[:200]
        last_updated = datetime.now()
        
        if sentiment:
            req_unique = [a for a in req_unique if a.get("sentiment") == sentiment]
            
        return jsonify(req_unique[:limit])
        
    except Exception as e:
        logger.error(f"Error searching news for {q}: {e}")
        return jsonify({"error": "Failed to search news", "details": str(e)}), 500


@news_bp.route('/category/<category>', methods=['GET'])
def get_news_by_category(category):
    """Get news by category - fetches fresh data from API."""
    limit = int(request.args.get('limit', 20))
    limit = min(max(limit, 1), 100)  # Clamp between 1 and 100
    
    logger.info(f"Fetching category: {category}")
    
    try:
        # Fetch fresh articles for this specific category
        import asyncio
        raw_articles = asyncio.run(news_service.fetch_news(category=category, limit=limit))
        
        if not raw_articles:
            logger.warning(f"No articles returned for category: {category}")
            return jsonify([])
        
        processed_articles = []
        for raw_article in raw_articles:
            normalized = news_service.normalize_article(raw_article)
            
            # Analyze sentiment for each article
            text_to_analyze = normalized.get("content") or normalized.get("description") or normalized.get("title")
            sentiment_result = analyze_sentiment(text_to_analyze)
            if sentiment_result:
                normalized["sentiment"] = sentiment_result["label"]
                normalized["sentiment_score"] = sentiment_result["score"]
            
            processed_articles.append(normalized)
        
        # Remove duplicates by URL
        seen_urls = set()
        unique_articles = []
        for article in processed_articles:
            if article.get("url") and article["url"] not in seen_urls:
                seen_urls.add(article["url"])
                unique_articles.append(article)
        
        logger.info(f"Returning {len(unique_articles[:limit])} articles for category: {category}")
        return jsonify(unique_articles[:limit])
    except Exception as e:
        logger.error(f"Error fetching category {category}: {e}")
        return jsonify({"error": "Failed to fetch articles for this category", "details": str(e)}), 500


@news_bp.route('/refresh', methods=['POST'])
def refresh_news():
    """Refresh news from API - fetches general/top news."""
    global news_cache, last_updated
    
    logger.info("Refreshing news...")
    
    try:
        # Fetch new articles (general/top news)
        import asyncio
        limit = int(request.args.get('limit', 20))
        limit = min(max(limit, 1), 100)
        raw_articles = asyncio.run(news_service.fetch_news(category="general", limit=limit))
        
        processed_articles = []
        for raw_article in raw_articles:
            normalized = news_service.normalize_article(raw_article)
            
            # Check if article already exists
            existing = next((a for a in news_cache if a.get("url") == normalized["url"]), None)
            if existing:
                continue
            
            # Analyze sentiment
            text_to_analyze = normalized.get("content") or normalized.get("description") or normalized.get("title")
            sentiment_result = analyze_sentiment(text_to_analyze)
            if sentiment_result:
                normalized["sentiment"] = sentiment_result["label"]
                normalized["sentiment_score"] = sentiment_result["score"]
            
            processed_articles.append(normalized)
        
        # Add new articles to the beginning of cache
        news_cache = processed_articles + news_cache
        
        # Keep only the most recent 100 articles
        news_cache = news_cache[:100]
        
        last_updated = datetime.now()
        logger.info(f"Refreshed {len(processed_articles)} new articles. Total: {len(news_cache)}")
        
        return jsonify(processed_articles)
    except Exception as e:
        logger.error(f"Error refreshing news: {e}")
        return jsonify({"error": "Failed to refresh news", "details": str(e)}), 500


@news_bp.route('/status/last-updated', methods=['GET'])
def get_last_updated():
    """Get the last update timestamp."""
    return jsonify({
        "last_updated": last_updated.isoformat() if last_updated else None,
        "total_articles": len(news_cache)
    })
