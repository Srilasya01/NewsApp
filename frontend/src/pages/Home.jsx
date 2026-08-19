import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { newsAPI } from '../services/api';
import NewsCard from '../components/NewsCard';
import { TrendingUp, RefreshCw, Clock } from 'lucide-react';

const Home = () => {
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [refreshing, setRefreshing] = useState(false);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [timeSinceUpdate, setTimeSinceUpdate] = useState('');

  useEffect(() => {
    fetchLatestNews();
    
    // Auto-refresh every 60 seconds
    const interval = setInterval(() => {
      fetchLatestNews();
    }, 60000);
    
    // Update time since update every second
    const timeInterval = setInterval(() => {
      updateTimeSinceUpdate();
    }, 1000);

    return () => {
      clearInterval(interval);
      clearInterval(timeInterval);
    };
  }, []);

  const updateTimeSinceUpdate = () => {
    if (lastUpdated) {
      const seconds = Math.floor((new Date() - new Date(lastUpdated)) / 1000);
      if (seconds < 60) {
        setTimeSinceUpdate(`${seconds} seconds ago`);
      } else {
        const minutes = Math.floor(seconds / 60);
        setTimeSinceUpdate(`${minutes} minute${minutes > 1 ? 's' : ''} ago`);
      }
    }
  };

  const fetchLatestNews = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await newsAPI.getLatestNews({ limit: 20 });
      setArticles(response.data);
      setLastUpdated(new Date().toISOString());
      updateTimeSinceUpdate();
    } catch (err) {
      setError('Failed to load news. Please try again later.');
      console.error('Error fetching news:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    try {
      const response = await newsAPI.refreshNews();
      if (response.data.length > 0) {
        setArticles((prev) => [...response.data, ...prev].slice(0, 20));
      }
      setLastUpdated(new Date().toISOString());
      updateTimeSinceUpdate();
    } catch (err) {
      console.error('Error refreshing news:', err);
    } finally {
      setRefreshing(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <p className="text-red-600 mb-4">{error}</p>
        <button onClick={fetchLatestNews} className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
          Try Again
        </button>
      </div>
    );
  }

  return (
    <div>
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Latest News</h1>
            <p className="text-gray-600">Stay updated with the latest news and AI-powered insights</p>
          </div>
          <button
            onClick={handleRefresh}
            disabled={refreshing}
            className="flex items-center space-x-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors disabled:opacity-50"
          >
            <RefreshCw className={`h-5 w-5 ${refreshing ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
        </div>
        
        {/* Last Updated */}
        {lastUpdated && (
          <div className="flex items-center text-sm text-gray-500">
            <Clock className="h-4 w-4 mr-1" />
            <span>Last updated: {timeSinceUpdate}</span>
          </div>
        )}
      </div>

      {/* News Grid */}
      {articles.length === 0 ? (
        <div className="text-center py-12">
          <p className="text-gray-600 mb-4">No articles available yet.</p>
          <button onClick={handleRefresh} className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
            Load News
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {articles.map((article) => (
            <NewsCard key={article.id} article={article} />
          ))}
        </div>
      )}

      {/* Trending Section */}
      <div className="mt-12">
        <div className="flex items-center space-x-2 mb-6">
          <TrendingUp className="h-6 w-6 text-blue-600" />
          <h2 className="text-2xl font-bold text-gray-900">Trending Topics</h2>
        </div>
        <div className="flex flex-wrap gap-3">
          {['Technology', 'AI', 'Climate', 'Business', 'Health', 'Science'].map((topic) => (
            <Link
              key={topic}
              to={`/search?q=${encodeURIComponent(topic)}`}
              className="px-4 py-2 bg-white border border-gray-200 rounded-full text-gray-700 hover:bg-blue-50 hover:border-blue-300 hover:text-blue-600 transition-colors"
            >
              {topic}
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Home;
