#!/usr/bin/env python3
"""
SocialLinkr Web Application
A powerful social media link analysis platform
"""

from flask import Flask, render_template, request, jsonify, send_file
import re
import json
import io
import csv
from urllib.parse import urlparse
from datetime import datetime
from collections import Counter
import os

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

class SocialLinkrEngine:
    def __init__(self):
        self.version = "2.0"
        self.supported_platforms = ['twitter', 'facebook', 'instagram', 'linkedin', 'tiktok']
        
    def extract_links(self, text, platform='twitter'):
        """Enhanced link extraction with platform-specific patterns"""
        patterns = {
            'twitter': [
                r'https?://[^\s<>"\{\}\|\\\^`\[\]]+',
                r't\.co/[A-Za-z0-9]+',
                r'twitter\.com/[A-Za-z0-9_]+',
                r'x\.com/[A-Za-z0-9_]+'
            ],
            'facebook': [
                r'https?://[^\s<>"\{\}\|\\\^`\[\]]+',
                r'facebook\.com/[A-Za-z0-9_.]+',
                r'fb\.me/[A-Za-z0-9_]+'
            ],
            'instagram': [
                r'https?://[^\s<>"\{\}\|\\\^`\[\]]+',
                r'instagram\.com/[A-Za-z0-9_.]+',
                r'instagr\.am/[A-Za-z0-9_]+'
            ],
            'linkedin': [
                r'https?://[^\s<>"\{\}\|\\\^`\[\]]+',
                r'linkedin\.com/in/[A-Za-z0-9-]+',
                r'lnkd\.in/[A-Za-z0-9]+'
            ],
            'general': [
                r'https?://[^\s<>"\{\}\|\\\^`\[\]]+',
                r'www\.[^\s<>"\{\}\|\\\^`\[\]]+',
            ]
        }
        
        platform_patterns = patterns.get(platform, patterns['general'])
        urls = []
        
        for pattern in platform_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            urls.extend(matches)
        
        # Clean and normalize URLs
        cleaned_urls = []
        for url in urls:
            if not url.startswith(('http://', 'https://')):
                if url.startswith('www.'):
                    url = 'https://' + url
                else:
                    url = 'https://' + url
            cleaned_urls.append(url)
        
        return list(set(cleaned_urls))
    
    def categorize_link(self, url):
        """Enhanced categorization with more categories"""
        try:
            domain = urlparse(url).netloc.lower()
        except:
            domain = url.lower()
        
        categories = {
            'social': ['twitter.com', 'x.com', 'instagram.com', 'facebook.com', 'linkedin.com', 'tiktok.com', 'youtube.com', 'youtu.be', 'snapchat.com', 'discord.gg', 'reddit.com'],
            'ecommerce': ['amazon.com', 'amzn.to', 'shopify.com', 'etsy.com', 'ebay.com', 'shop.', 'store.', 'buy.', 'cart.'],
            'news': ['cnn.com', 'bbc.com', 'reuters.com', 'nytimes.com', 'washingtonpost.com', 'npr.org', 'bloomberg.com', 'techcrunch.com', 'theverge.com'],
            'tech': ['github.com', 'stackoverflow.com', 'medium.com', 'dev.to', 'hackernews.com', 'producthunt.com'],
            'shortener': ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'ow.ly', 'short.link', 'rebrand.ly'],
            'streaming': ['twitch.tv', 'spotify.com', 'soundcloud.com', 'netflix.com', 'hulu.com', 'disney.com'],
            'business': ['crunchbase.com', 'angel.co', 'ycombinator.com', 'techstars.com'],
            'education': ['coursera.org', 'udemy.com', 'edx.org', 'khanacademy.org', 'skillshare.com'],
            'finance': ['paypal.com', 'stripe.com', 'coinbase.com', 'robinhood.com', 'mint.com']
        }
        
        for category, domains in categories.items():
            if any(d in domain for d in domains):
                return category
        return 'other'
    
    def analyze_links(self, links, platform='twitter'):
        """Comprehensive analysis with enhanced metrics"""
        if not links:
            return {'error': 'No links found'}
        
        analysis = {
            'platform': platform,
            'timestamp': datetime.now().isoformat(),
            'total_links': len(links),
            'unique_links': len(set(links)),
            'categories': {},
            'domains': {},
            'links_by_category': {},
            'top_domains': [],
            'risk_analysis': {},
            'engagement_potential': {}
        }
        
        # Analyze each link
        for link in links:
            category = self.categorize_link(link)
            analysis['categories'][category] = analysis['categories'].get(category, 0) + 1
            
            if category not in analysis['links_by_category']:
                analysis['links_by_category'][category] = []
            analysis['links_by_category'][category].append(link)
            
            # Domain analysis
            try:
                domain = urlparse(link).netloc or link
                analysis['domains'][domain] = analysis['domains'].get(domain, 0) + 1
            except:
                analysis['domains']['unknown'] = analysis['domains'].get('unknown', 0) + 1
        
        # Calculate percentages
        for category, count in analysis['categories'].items():
            analysis['categories'][category] = {
                'count': count,
                'percentage': round((count / analysis['total_links']) * 100, 1)
            }
        
        # Get top domains
        analysis['top_domains'] = sorted(analysis['domains'].items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Risk analysis
        shortener_count = analysis['categories'].get('shortener', {}).get('count', 0)
        analysis['risk_analysis'] = {
            'shortener_ratio': round((shortener_count / analysis['total_links']) * 100, 1),
            'risk_level': 'high' if shortener_count > analysis['total_links'] * 0.5 else 'medium' if shortener_count > 0 else 'low'
        }
        
        return analysis

# Initialize the engine
engine = SocialLinkrEngine()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        text = data.get('text', '')
        platform = data.get('platform', 'twitter')
        
        if not text.strip():
            return jsonify({'error': 'No content provided'}), 400
        
        # Extract and analyze links
        links = engine.extract_links(text, platform)
        analysis = engine.analyze_links(links, platform)
        
        return jsonify({
            'success': True,
            'links': links,
            'analysis': analysis
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/bulk-analyze', methods=['POST'])
def bulk_analyze():
    try:
        data = request.get_json()
        posts = data.get('posts', [])
        platform = data.get('platform', 'twitter')
        
        if not posts:
            return jsonify({'error': 'No posts provided'}), 400
        
        results = []
        all_links = []
        
        for i, post in enumerate(posts):
            links = engine.extract_links(post, platform)
            analysis = engine.analyze_links(links, platform)
            
            results.append({
                'post_id': i + 1,
                'links': links,
                'analysis': analysis
            })
            
            all_links.extend(links)
        
        # Overall analysis
        overall_analysis = engine.analyze_links(all_links, platform)
        
        return jsonify({
            'success': True,
            'individual_results': results,
            'overall_analysis': overall_analysis,
            'total_posts': len(posts)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/export/<format>')
def export_data(format):
    # This would be populated by the frontend with the latest analysis
    # For now, return a sample
    if format == 'csv':
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['Link', 'Category', 'Domain'])
        # Add sample data
        writer.writerow(['https://example.com', 'other', 'example.com'])
        
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name='sociallinkr_export.csv'
        )
    
    return jsonify({'error': 'Format not supported'}), 400

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
