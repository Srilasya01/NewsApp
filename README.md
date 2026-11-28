# News Portal MVP

A simplified news website with live news, categorization, search, sentiment analysis, and automatic updates via polling.


🔗 **Live Demo:** https://news-app-sand-eight.vercel.app

> Note: the backend runs on a free tier, so the first load may take ~30-60 seconds.

## Features

- **Live News Display**: Fetches news from GNews API with fallback to demo data
- **Categories**: Browse news by category (Top, World, Business, Technology, Science, Health, Sports, Entertainment)
- **Search**: Search news articles by title and description
- **Sentiment Analysis**: AI-powered sentiment analysis using TextBlob (lightweight and fast)
- **Auto-Refresh**: Automatic polling every 60 seconds with "Last Updated" display
- **Manual Refresh**: Refresh button to manually fetch new articles
- **Responsive Design**: Mobile-friendly UI with Tailwind CSS
- **Article Details**: View full article content with sentiment badges

## Tech Stack

### Backend
- **Flask 3.0.0**: Web framework
- **Flask-CORS**: CORS support
- **httpx**: HTTP client for API requests
- **TextBlob**: Lightweight sentiment analysis
- **Python-dotenv**: Environment variable management

### Frontend
- **React**: UI framework
- **Vite**: Build tool
- **React Router**: Navigation
- **Axios**: HTTP client
- **Tailwind CSS**: Styling
- **Lucide React**: Icons
## Project Structure

```
NewsApp/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── news.py          # News API endpoints
│   │   ├── services/
│   │   │   ├── news_service.py  # GNews integration
│   │   │   └── sentiment_service.py  # TextBlob sentiment analysis
│   │   ├── config.py            # Configuration
│   │   └── main.py              # Flask app entry point
│   ├── requirements.txt         # Python dependencies
│   └── .env.example            # Environment variables template
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Navbar.jsx       # Navigation bar
│   │   │   └── NewsCard.jsx    # News article card
│   │   ├── pages/
│   │   │   ├── Home.jsx         # Home page with latest news
│   │   │   ├── Search.jsx       # Search page
│   │   │   ├── CategoryPage.jsx # Category page
│   │   │   └── NewsDetail.jsx  # Article detail page
│   │   ├── services/
│   │   │   └── api.js          # API service
│   │   └── App.jsx              # Main app component
│   ├── package.json            # Node dependencies
│   └── vite.config.js          # Vite configuration
└── README.md
```

## Environment Variables

Create a `.env` file in the `backend` directory:

```env
GNEWS_API_KEY=your_gnews_api_key_here
FRONTEND_URL=http://localhost:5173
```

**Note**: The app will work without an API key using demo data. Get a free GNews API key from https://gnews.io/

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv .venv
```

3. Activate the virtual environment:
```bash
.venv\Scripts\activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Create a `.env` file (copy from `.env.example` and add your API key):
```bash
copy .env.example .env
```

6. Start the backend server:
```bash
python -m app.main
```

The backend will run on `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will run on `http://localhost:5173`

## API Endpoints

### News Endpoints

- `GET /api/news/` - Get all news with optional filters
  - Query params: `category`, `sentiment`
- `GET /api/news/<id>` - Get specific article by ID
- `GET /api/news/latest/list` - Get latest news
  - Query params: `limit` (default: 20, max: 100)
- `GET /api/news/search/results` - Search news
  - Query params: `q` (required), `category`
- `GET /api/news/category/<category>` - Get news by category
  - Query params: `limit` (default: 20, max: 100)
- `POST /api/news/refresh` - Refresh/fetch new articles
- `GET /api/news/status/last-updated` - Get last update timestamp

### Health Check

- `GET /health` - Health check endpoint

## Usage

1. Start both backend and frontend servers as described above
2. Open your browser to `http://localhost:5173`
3. The app will automatically load demo news or fetch from GNews if API key is configured
4. Use the navigation to browse categories or search for specific topics
5. Click on any article to view details and sentiment analysis
6. The news auto-refreshes every 60 seconds, or use the Refresh button

## Features Implemented

✅ Live news display with GNews API integration
✅ Category-based browsing
✅ Search functionality
✅ Sentiment analysis with TextBlob
✅ 60-second auto-refresh polling
✅ Manual refresh button
✅ Last updated timestamp display
✅ Responsive design
✅ Article detail pages
✅ Loading and error states
✅ Demo data fallback when no API key

## Simplifications Made

- Removed MongoDB, Redis, and other database dependencies (uses in-memory storage)
- Removed authentication and user management
- Removed bookmarking functionality
- Removed analytics and trending pages
- Replaced heavy Hugging Face models with lightweight TextBlob
- Replaced WebSocket real-time updates with simple polling
- Switched from FastAPI to Flask for better Python 3.13 compatibility
- Removed complex AI summarization features

## Limitations

- In-memory storage means data is lost on server restart
- No user authentication or personalization
- No bookmarking or saved articles
- Limited to 100 most recent articles in memory
- Demo data is static and limited
- Sentiment analysis is basic (TextBlob) compared to advanced models

## Troubleshooting

### Backend won't start
- Ensure Python 3.13 is installed
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify the `.env` file exists in the backend directory

### Frontend won't connect to backend
- Ensure backend is running on `http://localhost:8000`
- Check CORS configuration in `backend/app/main.py`
- Verify `FRONTEND_URL` in `.env` matches your frontend URL

### No news articles showing
- Check if GNews API key is configured in `.env`
- Without API key, the app uses demo data
- Try clicking the "Refresh" button
- Check browser console for errors

## License

MIT License
