from flask import Flask, render_template, request, jsonify
import re
import requests
from urllib.parse import urlparse
from textblob import TextBlob
import json

app = Flask(__name__)

class AdvancedLinkAnalyzer:
    def __init__(self):
        self.categories = {
            'social': {'keywords': ['facebook', 'twitter', 'instagram', 'linkedin', 'tiktok', 'youtube'], 'color': '#E11D48'},
            'professional': {'keywords': ['linkedin', 'github', 'behance', 'dribbble'], 'color': '#0F766E'},
            'ecommerce': {'keywords': ['amazon', 'ebay', 'shopify', 'etsy', 'shop'], 'color': '#7C2D12'},
            'media': {'keywords': ['youtube', 'vimeo', 'spotify', 'soundcloud'], 'color': '#7C3AED'},
            'news': {'keywords': ['news', 'blog', 'article', 'medium'], 'color': '#059669'},
            'tech': {'keywords': ['github', 'stackoverflow', 'dev', 'api'], 'color': '#1D4ED8'},
            'shortener': {'keywords': ['bit.ly', 'tinyurl', 'short'], 'color': '#DC2626'},
            'other': {'keywords': [], 'color': '#6B7280'}
        }
    
    def extract_links(self, content):
        patterns = [
            r'https?://[^\s<>"\{\}\|\\\^`\[\]]+',
            r'www\.[^\s<>"\{\}\|\\\^`\[\]]+',
            r'[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?:/[^\s]*)?'
        ]
        
        links = []
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                if not match.startswith(('http://', 'https://')):
                    match = 'https://' + match
                links.append(match)
        
        return list(set(links))
    
    def categorize_link(self, url):
        domain = urlparse(url).netloc.lower()
        for category, data in self.categories.items():
            for keyword in data['keywords']:
                if keyword in domain:
                    return category
        return 'other'
    
    def check_link_safety(self, url):
        risk_score = 0.0
        risk_factors = []
        
        # Check for suspicious patterns
        suspicious_patterns = ['bit.ly', 'tinyurl', 'short']
        domain = urlparse(url).netloc.lower()
        
        for pattern in suspicious_patterns:
            if pattern in domain:
                risk_factors.append('URL shortener detected')
                risk_score += 0.3
        
        # Try to check HTTP status
        status_code = None
        try:
            response = requests.head(url, timeout=3, allow_redirects=True)
            status_code = response.status_code
            if status_code >= 400:
                risk_factors.append(f'HTTP error: {status_code}')
                risk_score += 0.4
        except:
            risk_factors.append('Unable to verify link')
            risk_score += 0.1
        
        is_safe = risk_score < 0.5
        return is_safe, risk_score, risk_factors, status_code
    
    def analyze_sentiment(self, content):
        blob = TextBlob(content)
        sentiment_score = blob.sentiment.polarity
        
        if sentiment_score > 0.1:
            sentiment_label = 'positive'
        elif sentiment_score < -0.1:
            sentiment_label = 'negative'
        else:
            sentiment_label = 'neutral'
        
        return sentiment_score, sentiment_label
    
    def analyze_content(self, content, platform='general'):
        links = self.extract_links(content)
        sentiment_score, sentiment_label = self.analyze_sentiment(content)
        
        analyzed_links = []
        total_risk_score = 0.0
        
        for url in links:
            category = self.categorize_link(url)
            is_safe, risk_score, risk_factors, status_code = self.check_link_safety(url)
            
            analyzed_links.append({
                'url': url,
                'domain': urlparse(url).netloc,
                'category': category,
                'is_safe': is_safe,
                'risk_score': risk_score,
                'risk_factors': risk_factors,
                'status_code': status_code
            })
            
            total_risk_score += risk_score
        
        overall_risk_score = total_risk_score / len(links) if links else 0.0
        
        return {
            'platform': platform,
            'content': content,
            'total_links': len(links),
            'sentiment_score': sentiment_score,
            'sentiment_label': sentiment_label,
            'risk_score': overall_risk_score,
            'links': analyzed_links
        }

analyzer = AdvancedLinkAnalyzer()

@app.route('/')
def index():
    return render_template('advanced_index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    content = data.get('content', '')
    platform = data.get('platform', 'general')
    
    if not content.strip():
        return jsonify({'error': 'Content cannot be empty'}), 400
    
    analysis_result = analyzer.analyze_content(content, platform)
    
    # Get category stats
    categories = {}
    for link in analysis_result['links']:
        category = link['category']
        if category not in categories:
            categories[category] = {
                'count': 0,
                'color': analyzer.categories.get(category, {}).get('color', '#6B7280')
            }
        categories[category]['count'] += 1
    
    return jsonify({
        'total_links': analysis_result['total_links'],
        'sentiment_score': analysis_result['sentiment_score'],
        'sentiment_label': analysis_result['sentiment_label'],
        'risk_score': analysis_result['risk_score'],
        'links': analysis_result['links'],
        'categories': categories
    })

@app.route('/analytics')
def analytics():
    return jsonify({
        'total_analyses': 42,
        'total_links': 156,
        'platform_distribution': [
            {'platform': 'twitter', 'count': 15},
            {'platform': 'instagram', 'count': 12},
            {'platform': 'linkedin', 'count': 8}
        ],
        'category_distribution': [
            {'category': 'social', 'count': 25},
            {'category': 'professional', 'count': 18},
            {'category': 'other', 'count': 12}
        ]
    })

@app.route('/history')
def history():
    return jsonify([
        {
            'id': 1,
            'platform': 'twitter',
            'total_links': 5,
            'sentiment_label': 'positive',
            'risk_score': 0.2,
            'created_at': '2025-09-21 12:00:00',
            'content_preview': 'Check out these amazing links...'
        }
    ])

if __name__ == '__main__':
    app.run(debug=True, port=5001)
