import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { newsAPI } from '../services/api';
import { ExternalLink, Calendar, User, ArrowLeft } from 'lucide-react';

const NewsDetail = () => {
  const { id } = useParams();
  const [article, setArticle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchArticle();
  }, [id]);

  const fetchArticle = async () => {
    try {
      setLoading(true);
      const response = await newsAPI.getNewsById(id);
      setArticle(response.data);
    } catch (err) {
      setError('Failed to load article. It may have been removed.');
      console.error('Error fetching article:', err);
    } finally {
      setLoading(false);
    }
  };


  const getSentimentColor = (sentiment) => {
    switch (sentiment) {
      case 'positive':
        return 'bg-green-100 text-green-800';
      case 'negative':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'Unknown';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
      weekday: 'long',
      year: 'numeric', 
      month: 'long', 
      day: 'numeric' 
    });
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error || !article) {
    return (
      <div className="text-center py-12">
        <p className="text-red-600 mb-4">{error || 'Article not found'}</p>
        <Link to="/" className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
          Back to Home
        </Link>
      </div>
    );
  }

  return (
    <div>
      <Link to="/" className="inline-flex items-center text-gray-600 hover:text-blue-600 mb-6">
        <ArrowLeft className="h-4 w-4 mr-2" />
        Back to Home
      </Link>

      <article className="bg-white rounded-lg shadow-md overflow-hidden">
        {article.image_url && (
          <img
            src={article.image_url}
            alt={article.title}
            className="w-full h-96 object-cover"
          />
        )}

        <div className="p-8">
          {/* Header */}
          <div className="mb-6">
            <div className="flex items-center justify-between mb-4">
              <span className="text-blue-600 font-medium capitalize">{article.category}</span>
              {article.sentiment && (
                <span className={`px-3 py-1 rounded-full text-sm font-medium ${getSentimentColor(article.sentiment)}`}>
                  {article.sentiment}
                </span>
              )}
            </div>
            <h1 className="text-3xl font-bold text-gray-900 mb-4">{article.title}</h1>
            
            <div className="flex items-center space-x-4 text-sm text-gray-600">
              <span className="flex items-center">
                <User className="h-4 w-4 mr-1" />
                {article.author || article.source}
              </span>
              <span className="flex items-center">
                <Calendar className="h-4 w-4 mr-1" />
                {formatDate(article.published_at)}
              </span>
              <span>{article.source}</span>
            </div>
          </div>

          {/* Content */}
          {article.content && (
            <div className="prose max-w-none mb-8">
              <p className="text-gray-700 leading-relaxed whitespace-pre-line">{article.content}</p>
            </div>
          )}

          {/* Original Link */}
          <a
            href={article.url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center text-blue-600 hover:text-blue-700 font-medium mb-8"
          >
            Read original article
            <ExternalLink className="h-4 w-4 ml-2" />
          </a>

          {/* Sentiment Display */}
          {article.sentiment && (
            <div className="bg-gray-50 rounded-lg p-4 mb-6">
              <h3 className="font-semibold text-gray-800 mb-2">Sentiment Analysis</h3>
              <div className="flex items-center justify-between">
                <span className={`px-3 py-1 rounded-full text-sm font-medium ${getSentimentColor(article.sentiment)}`}>
                  {article.sentiment.charAt(0).toUpperCase() + article.sentiment.slice(1)}
                </span>
                {article.sentiment_score && (
                  <span className="text-sm text-gray-600">
                    Confidence: {(article.sentiment_score * 100).toFixed(0)}%
                  </span>
                )}
              </div>
            </div>
          )}
        </div>
      </article>
    </div>
  );
};

export default NewsDetail;
