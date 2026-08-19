import React from 'react';
import { Link } from 'react-router-dom';
import { ExternalLink, Clock } from 'lucide-react';

const NewsCard = ({ article }) => {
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

  const getSentimentIcon = (sentiment) => {
    switch (sentiment) {
      case 'positive':
        return '🟢';
      case 'negative':
        return '🔴';
      default:
        return '⚪';
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'Unknown';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  };

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow">
      {article.image_url && (
        <img
          src={article.image_url}
          alt={article.title}
          className="w-full h-48 object-cover"
          onError={(e) => {
            e.target.style.display = 'none';
          }}
        />
      )}
      <div className="p-5">
        <div className="flex items-center justify-between mb-3">
          <span className="text-sm text-blue-600 font-medium capitalize">{article.category}</span>
          {article.sentiment && (
            <span className={`px-2 py-1 rounded-full text-xs font-medium ${getSentimentColor(article.sentiment)}`}>
              {getSentimentIcon(article.sentiment)} {article.sentiment}
            </span>
          )}
        </div>
        
        <h3 className="text-lg font-semibold text-gray-900 mb-2 line-clamp-2 hover:text-blue-600 transition-colors">
          <Link to={`/news/${article.id}`}>{article.title}</Link>
        </h3>
        
        {article.description && (
          <p className="text-gray-600 text-sm mb-3 line-clamp-2">{article.description}</p>
        )}
        
        <div className="flex items-center justify-between text-sm text-gray-500 mb-4">
          <span className="flex items-center">
            <Clock className="h-4 w-4 mr-1" />
            {formatDate(article.published_at)}
          </span>
          <span>{article.source}</span>
        </div>
        
        <div className="flex items-center justify-between">
          <Link
            to={`/news/${article.id}`}
            className="text-blue-600 hover:text-blue-700 font-medium text-sm flex items-center"
          >
            Read More
            <ExternalLink className="h-4 w-4 ml-1" />
          </Link>
        </div>
        
        {article.sentiment_score && (
          <div className="mt-3 pt-3 border-t border-gray-100">
            <div className="text-xs text-gray-500">
              Confidence: {(article.sentiment_score * 100).toFixed(0)}%
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default NewsCard;
