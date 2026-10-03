from typing import List, Optional
from datetime import datetime
import httpx
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class GNewsProvider:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.base_url = "https://gnews.io/api/v4"
    
    async def fetch_news(self, category: Optional[str] = None, query: Optional[str] = None, limit: int = 20) -> List[dict]:
        if not self.api_key:
            logger.warning("No GNews API key configured, using demo data")
            return self._get_demo_news(category, query)
        
        # Map categories to search queries for unsupported categories
        category_queries = {
            "ai": "artificial intelligence OR AI OR generative AI OR machine learning",
            "india": "India OR Indian",
            "medical": "health OR medicine OR medical OR healthcare OR disease OR clinical",
            "environment": "environment OR climate OR sustainability OR green"
        }
        
        # Determine if we should use search instead of topic
        use_search = category in category_queries
        actual_query = category_queries.get(category.lower(), query) if use_search else query
        actual_category = None if use_search else category
        
        try:
            url = f"{self.base_url}/search" if (actual_query or use_search) else f"{self.base_url}/top-headlines"
            params = {
                "apikey": self.api_key,
                "lang": "en",
                "max": 10
            }
            
            if actual_category and not use_search:
                params["category"] = self._map_category(actual_category)
            if actual_query:
                params["q"] = actual_query
            
            articles = []
            pages_to_fetch = max(1, (limit + 9) // 10)
            
            async with httpx.AsyncClient(verify=False) as client:
                for page in range(1, pages_to_fetch + 1):
                    if page > 1:
                        import asyncio
                        await asyncio.sleep(1.1)
                    params["page"] = page
                    response = await client.get(url, params=params)
                    if response.status_code == 200:
                        data = response.json()
                        page_articles = data.get("articles", [])
                        for article in page_articles:
                            # Pass the original category for proper categorization
                            articles.append(self._normalize_article(article, category))
                        
                        if len(page_articles) < 10:
                            break # No more pages available
                    else:
                        logger.error(f"GNews API error: {response.status_code}")
                        if page == 1:
                            return self._get_demo_news(category, query)
                        break
                        
                logger.info(f"Fetched {len(articles)} articles from GNews for category: {category}")
                return articles
        except Exception as e:
            import traceback
            logger.error(f"Error fetching from GNews: {e}\n{traceback.format_exc()}")
            if 'articles' not in locals() or not articles:
                return self._get_demo_news(category, query)
            return articles
    
    def _map_category(self, category: str) -> str:
        category_map = {
            "technology": "technology",
            "tech": "technology",
            "business": "business",
            "science": "science",
            "health": "health",
            "medical": "health",
            "sports": "sports",
            "entertainment": "entertainment",
            "world": "world",
            "general": "general",
            "top": "general"
        }
        return category_map.get(category.lower(), "general")
    
    def _normalize_article(self, article: dict, category: Optional[str] = None) -> dict:
        return {
            "title": article.get("title", ""),
            "description": article.get("description", ""),
            "content": article.get("content", ""),
            "url": article.get("url", ""),
            "source": article.get("source", {}).get("name", "Unknown"),
            "author": article.get("author"),
            "image_url": article.get("image"),
            "category": category or "general",
            "published_at": self._parse_date(article.get("publishedAt"))
        }
    
    def _parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        if not date_str:
            return datetime.now()
        try:
            # GNews returns ISO format
            return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        except:
            return datetime.now()
    
    def _get_demo_news(self, category: Optional[str] = None, query: Optional[str] = None) -> List[dict]:
        demo_articles = [
            {
                "title": "AI Revolution Continues as New Models Break Performance Records",
                "description": "Latest artificial intelligence models demonstrate unprecedented capabilities in reasoning and problem-solving tasks.",
                "content": "The artificial intelligence landscape continues to evolve rapidly with new models achieving remarkable breakthroughs. Researchers report significant improvements in areas such as natural language understanding, mathematical reasoning, and creative generation.",
                "url": "https://example.com/ai-revolution",
                "source": {"name": "Tech News Daily"},
                "author": "Sarah Johnson",
                "image": "https://images.unsplash.com/photo-1677442136019-21780ecad995?w=800",
                "publishedAt": datetime.now().isoformat()
            },
            {
                "title": "Global Climate Summit Reaches Historic Agreement on Carbon Emissions",
                "description": "World leaders commit to ambitious new targets for reducing greenhouse gas emissions by 2030.",
                "content": "In a landmark decision, representatives from over 190 countries have agreed to accelerate their efforts to combat climate change. The new agreement sets binding targets for carbon emission reductions.",
                "url": "https://example.com/climate-summit",
                "source": {"name": "World Environment Report"},
                "author": "Michael Chen",
                "image": "https://images.unsplash.com/photo-1569163139599-0f4517e36f51?w=800",
                "publishedAt": datetime.now().isoformat()
            },
            {
                "title": "Stock Markets Reach New Highs Amid Economic Optimism",
                "description": "Major indices surge as investors respond positively to strong employment data and corporate earnings.",
                "content": "Financial markets have reached record levels this week, driven by better-than-expected economic indicators. The latest jobs report showed robust employment growth.",
                "url": "https://example.com/stock-markets",
                "source": {"name": "Financial Times"},
                "author": "Emily Roberts",
                "image": "https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=800",
                "publishedAt": datetime.now().isoformat()
            },
            {
                "title": "Breakthrough in Renewable Energy Storage Technology Announced",
                "description": "Scientists develop new battery technology that could revolutionize how we store and use renewable energy.",
                "content": "A team of researchers has announced a significant breakthrough in battery technology that could address one of the biggest challenges in renewable energy adoption.",
                "url": "https://example.com/renewable-energy",
                "source": {"name": "Science Today"},
                "author": "Dr. James Wilson",
                "image": "https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800",
                "publishedAt": datetime.now().isoformat()
            },
            {
                "title": "Major Healthcare Reform Bill Passes Senate",
                "description": "Comprehensive legislation aimed at improving healthcare access and reducing costs receives bipartisan support.",
                "content": "The Senate has passed a major healthcare reform bill that aims to expand coverage, reduce prescription drug prices, and improve mental health services.",
                "url": "https://example.com/healthcare-reform",
                "source": {"name": "Health Policy Weekly"},
                "author": "Lisa Martinez",
                "image": "https://images.unsplash.com/photo-1504813184591-01572f98c85f?w=800",
                "publishedAt": datetime.now().isoformat()
            },
            {
                "title": "Space Exploration Milestone: Mars Mission Returns First Samples",
                "description": "Historic achievement as spacecraft successfully returns soil and rock samples from the Martian surface.",
                "content": "In a historic first, a spacecraft has successfully returned to Earth carrying samples collected from the Martian surface. Scientists are eager to analyze these samples.",
                "url": "https://example.com/mars-mission",
                "source": {"name": "Space News Network"},
                "author": "Robert Kim",
                "image": "https://images.unsplash.com/photo-1614728894747-a83421e2b9c9?w=800",
                "publishedAt": datetime.now().isoformat()
            },
            {
                "title": "New Study Reveals Benefits of Mediterranean Diet for Heart Health",
                "description": "Comprehensive research confirms significant cardiovascular benefits from traditional Mediterranean eating patterns.",
                "content": "A large-scale study has provided strong evidence supporting the cardiovascular benefits of the Mediterranean diet. Researchers found significant health improvements.",
                "url": "https://example.com/mediterranean-diet",
                "source": {"name": "Medical Research Journal"},
                "author": "Dr. Amanda Foster",
                "image": "https://images.unsplash.com/photo-1498837167922-ddd27525d352?w=800",
                "publishedAt": datetime.now().isoformat()
            },
            {
                "title": "Cybersecurity Threats Rise as Remote Work Continues",
                "description": "Security experts warn of increasing cyber attacks targeting remote workers and distributed teams.",
                "content": "Cybersecurity experts are reporting a significant increase in attacks targeting remote work infrastructure. Security professionals recommend enhanced training.",
                "url": "https://example.com/cybersecurity-threats",
                "source": {"name": "Cyber Defense Weekly"},
                "author": "Kevin Thompson",
                "image": "https://images.unsplash.com/photo-1550751827-4bd374c3f58b?w=800",
                "publishedAt": datetime.now().isoformat()
            },
            {
                "title": "India Launches Ambitious Digital Infrastructure Initiative",
                "description": "Government announces massive investment in digital connectivity and technology hubs across the nation.",
                "content": "India has unveiled a comprehensive digital infrastructure initiative aimed at transforming the country's technological landscape. The program includes investments in broadband, data centers, and tech education.",
                "url": "https://example.com/india-digital",
                "source": {"name": "India Tech News"},
                "author": "Priya Sharma",
                "image": "https://images.unsplash.com/photo-1527430253228-e93688616381?w=800",
                "publishedAt": datetime.now().isoformat()
            },
            {
                "title": "Cricket World Cup Final Breaks Viewership Records",
                "description": "Historic match attracts unprecedented global audience as India competes for championship title.",
                "content": "The Cricket World Cup final has set new viewership records worldwide, with millions tuning in to watch the thrilling match between India and their rivals.",
                "url": "https://example.com/cricket-world-cup",
                "source": {"name": "Sports Daily"},
                "author": "Rajesh Kumar",
                "image": "https://images.unsplash.com/photo-1531415074968-036ba1b575da?w=800",
                "publishedAt": datetime.now().isoformat()
            },
            {
                "title": "Bollywood Film Wins International Award at Cannes",
                "description": "Indian cinema receives global recognition as groundbreaking film wins prestigious award.",
                "content": "A Bollywood film has made history by winning a major award at the Cannes Film Festival, highlighting the growing international appeal of Indian cinema.",
                "url": "https://example.com/bollywood-cannes",
                "source": {"name": "Entertainment Weekly"},
                "author": "Anita Desai",
                "image": "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=800",
                "publishedAt": datetime.now().isoformat()
            }
        ]
        
        # Filter by category if provided
        if category:
            category_lower = category.lower()
            category_keywords = {
                "ai": ["ai", "artificial intelligence", "machine learning"],
                "technology": ["technology", "software", "cybersecurity", "digital"],
                "tech": ["technology", "software", "cybersecurity", "digital"],
                "business": ["business", "stock", "market", "economic", "finance"],
                "science": ["science", "research", "space", "renewable", "energy"],
                "health": ["health", "medical", "healthcare", "diet"],
                "medical": ["health", "medical", "healthcare", "diet"],
                "sports": ["sports", "cricket", "football"],
                "entertainment": ["entertainment", "film", "cinema", "movie"],
                "world": ["global", "world", "climate", "summit"],
                "india": ["india", "indian", "bollywood"],
                "environment": ["environment", "climate", "sustainability", "green"],
                "general": []
            }
            
            keywords = category_keywords.get(category_lower, [])
            if keywords:
                filtered = [a for a in demo_articles if any(kw in a["title"].lower() or kw in a["description"].lower() for kw in keywords)]
                return [self._normalize_article(a, category) for a in (filtered if filtered else demo_articles[:3])]
            return [self._normalize_article(a, category) for a in demo_articles]
        
        # Filter by query if provided
        if query:
            query_lower = query.lower()
            filtered = [a for a in demo_articles if query_lower in a["title"].lower() or query_lower in a["description"].lower()]
            return [self._normalize_article(a, category) for a in (filtered if filtered else demo_articles)]
        
        return [self._normalize_article(a, category) for a in demo_articles]


class NewsService:
    def __init__(self):
        self.provider = GNewsProvider(settings.GNEWS_API_KEY)
    
    async def fetch_news(self, category: Optional[str] = None, query: Optional[str] = None, limit: int = 20) -> List[dict]:
        articles = await self.provider.fetch_news(category, query, limit)
        return articles
    
    def normalize_article(self, article: dict) -> dict:
        return {
            "id": str(hash(article.get("url", ""))),
            "title": article.get("title", ""),
            "description": article.get("description", ""),
            "content": article.get("content", ""),
            "url": article.get("url", ""),
            "source": article.get("source", "Unknown"),
            "author": article.get("author"),
            "image_url": article.get("image_url"),
            "category": article.get("category", "general"),
            "published_at": article.get("published_at"),
            "created_at": datetime.now()
        }


news_service = NewsService()
