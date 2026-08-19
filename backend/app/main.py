from flask import Flask, jsonify
from flask_cors import CORS
from app.api.news import news_bp
from app.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# CORS configuration
CORS(app, resources={r"/api/*": {"origins": [settings.FRONTEND_URL, "http://localhost:5173", "http://localhost:3000"]}})

# Register blueprints
app.register_blueprint(news_bp, url_prefix='/api/news')


@app.route('/')
def root():
    return jsonify({
        "message": "News Portal API",
        "version": "2.0.0",
        "docs": "/docs"
    })


@app.route('/health')
def health_check():
    return jsonify({"status": "healthy"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
