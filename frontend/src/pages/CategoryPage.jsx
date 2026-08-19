import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { newsAPI } from '../services/api';
import NewsCard from '../components/NewsCard';
import { Tag, RefreshCw } from 'lucide-react';

const CategoryPage = () => {
  const { category } = useParams();
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    fetchCategoryNews();
    
    // Auto-refresh every 90 seconds for category pages (longer interval to avoid API rate limits)
    const interval = setInterval(() => {
      fetchCategoryNews();
    }, 90000);

    return () => clearInterval(interval);
  }, [category]);

  const fetchCategoryNews = async () => {
    try {
      // Only show loading state on initial load, not on auto-refresh
      if (articles.length === 0) {
        setLoading(true);
      }
      setRefreshing(true);
      setError(null);
      const response = await newsAPI.getNewsByCategory(category, { limit: 20 });
      
      // Handle API error response
      if (response.data && response.data.error) {
        setError(response.data.error);
        setArticles([]);
      } else {
        setArticles(response.data || []);
      }
    } catch (err) {
      setError('Failed to load articles for this category. Please try again later.');
      console.error('Error fetching category news:', err);
      setArticles([]);
    } finally {
      setLoading(false);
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
        <button onClick={fetchCategoryNews} className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
          Try Again
        </button>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center space-x-2">
            <Tag className="h-8 w-8 text-blue-600" />
            <h1 className="text-3xl font-bold text-gray-900 capitalize">{category}</h1>
          </div>
          <button
            onClick={fetchCategoryNews}
            disabled={refreshing}
            className="flex items-center space-x-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors disabled:opacity-50"
          >
            <RefreshCw className={`h-5 w-5 ${refreshing ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
        </div>
        <p className="text-gray-600">Latest news in {category}</p>
      </div>

      {articles.length === 0 ? (
        <div className="text-center py-12">
          <p className="text-gray-600 mb-4">No articles available in this category yet.</p>
          <button onClick={fetchCategoryNews} className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
            Refresh
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {articles.map((article) => (
            <NewsCard key={article.id} article={article} />
          ))}
        </div>
      )}
    </div>
  );
};

export default CategoryPage;
