#!/usr/bin/env python3
"""
SocialLinkr Enhanced Web Application
Next-generation social media link analytics platform
"""

from flask import Flask, render_template, request, jsonify, send_file
import re
import json
import io
import csv
import requests
from urllib.parse import urlparse
from datetime import datetime, timedelta
from collections import Counter
import os
import sqlite3
import hashlib
from textblob import TextBlob
import threading
from functools import wraps

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['SECRET_KEY'] = 'your-secret-key-here'

class EnhancedSocialLinkr:
    def __init__(self):
        self.version = "2.1"
        self.supported_platforms = ['twitter', 'instagram', 'linkedin', 'tiktok', 'youtube', 'facebook']
        self.init_database()
        self.link_cache = {}
        
    def init_database(self):
        """Initialize SQLite database for analytics storage"""
        conn = sqlite3.connect('sociallinkr.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content_hash TEXT UNIQUE,
                platform TEXT,
                total_links INTEGER,
                unique_links INTEGER,
                categories TEXT,
                risk_level TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                analysis_data TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT,
                domain TEXT,
                category TEXT,
                status_code INTEGER,
                response_time REAL,
                last_checked TIMESTAMP,
                analysis_id INTEGER,
                FOREIGN KEY (analysis_id) REFERENCES analyses (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def extract_links_enhanced(self, text, platform='twitter'):
        """Enhanced link extraction with better patterns"""
        patterns = {
            'twitter': [
                r'https?://(?:www\.)?(?:twitter\.com|x\.com)/[A-Za-z0-9_]+(?:/status/[0-9]+)?',
                r't\.co/[A-Za-z0-9]+',
                r'https?://[^\s<>"\{\}\|\\\^`\[\]]+',
            ],
            'instagram': [
                r'https?://(?:www\.)?instagram\.com/(?:p/|reel/|tv/)?[A-Za-z0-9_.]+/?',
                r'https?://(?:www\.)?instagr\.am/[A-Za-z0-9_]+',
                r'https?://[^\s<>"\{\}\|\\\^`\[\]]+',
            ],
            'linkedin': [
                r'https?://(?:www\.)?linkedin\.com/(?:in/|company/|pulse/)[A-Za-z0-9-]+/?',
                r'https?://(?:www\.)?lnkd\.in/[A-Za-z0-9]+',
                r'https?://[^\s<>"\{\}\|\\\^`\[\]]+',
            ],
            'tiktok': [
                r'https?://(?:www\.)?tiktok\.com/@[A-Za-z0-9_.]+/video/[0-9]+',
                r'https?://(?:vm\.)?tiktok\.com/[A-Za-z0-9]+',
                r'https?://[^\s<>"\{\}\|\\\^`\[\]]+',
            ],
            'youtube': [
                r'https?://(?:www\.)?(?:youtube\.com/watch\?v=|youtu\.be/)[A-Za-z0-9_-]+',
                r'https?://(?:www\.)?youtube\.com/(?:channel/|c/|user/)[A-Za-z0-9_-]+',
                r'https?://[^\s<>"\{\}\|\\\^`\[\]]+',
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
    
    def categorize_link_enhanced(self, url):
        """Enhanced categorization with more categories and better detection"""
        try:
            domain = urlparse(url).netloc.lower()
            path = urlparse(url).path.lower()
        except:
            domain = url.lower()
            path = ''
        
        categories = {
            'social': {
                'domains': ['twitter.com', 'x.com', 'instagram.com', 'facebook.com', 'linkedin.com', 'tiktok.com', 'youtube.com', 'youtu.be', 'snapchat.com', 'discord.gg', 'reddit.com', 'pinterest.com', 'tumblr.com'],
                'keywords': ['social', 'follow', 'like', 'share']
            },
            'ecommerce': {
                'domains': ['amazon.com', 'amzn.to', 'shopify.com', 'etsy.com', 'ebay.com', 'walmart.com', 'target.com', 'bestbuy.com'],
                'keywords': ['shop', 'buy', 'cart', 'store', 'product', 'deal', 'sale']
            },
            'news': {
                'domains': ['cnn.com', 'bbc.com', 'reuters.com', 'nytimes.com', 'washingtonpost.com', 'npr.org', 'bloomberg.com', 'techcrunch.com', 'theverge.com', 'wired.com'],
                'keywords': ['news', 'article', 'breaking', 'report']
            },
            'tech': {
                'domains': ['github.com', 'stackoverflow.com', 'medium.com', 'dev.to', 'hackernews.com', 'producthunt.com', 'techcrunch.com'],
                'keywords': ['tech', 'code', 'programming', 'software', 'api', 'developer']
            },
            'shortener': {
                'domains': ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'ow.ly', 'short.link', 'rebrand.ly', 'is.gd', 'buff.ly'],
                'keywords': []
            },
            'streaming': {
                'domains': ['twitch.tv', 'spotify.com', 'soundcloud.com', 'netflix.com', 'hulu.com', 'disney.com', 'youtube.com'],
                'keywords': ['stream', 'watch', 'listen', 'music', 'video']
            },
            'business': {
                'domains': ['crunchbase.com', 'angel.co', 'ycombinator.com', 'techstars.com', 'linkedin.com'],
                'keywords': ['startup', 'business', 'company', 'funding', 'investment']
            },
            'education': {
                'domains': ['coursera.org', 'udemy.com', 'edx.org', 'khanacademy.org', 'skillshare.com', 'pluralsight.com'],
                'keywords': ['course', 'learn', 'education', 'tutorial', 'training']
            },
            'finance': {
                'domains': ['paypal.com', 'stripe.com', 'coinbase.com', 'robinhood.com', 'mint.com', 'venmo.com'],
                'keywords': ['pay', 'money', 'finance', 'crypto', 'investment', 'bank']
            },
            'affiliate': {
                'domains': ['amzn.to', 'bit.ly', 'geni.us', 'linktr.ee'],
                'keywords': ['ref=', 'affiliate', 'promo', 'discount', 'coupon']
            }
        }
        
        # Check domain matches
        for category, data in categories.items():
            if any(d in domain for d in data['domains']):
                return category
        
        # Check keyword matches in URL
        full_url = url.lower()
        for category, data in categories.items():
            if any(keyword in full_url for keyword in data['keywords']):
                return category
        
        return 'other'
    
    def check_link_status(self, url):
        """Check if link is accessible and get response time"""
        try:
            start_time = datetime.now()
            response = requests.head(url, timeout=5, allow_redirects=True)
            end_time = datetime.now()
            response_time = (end_time - start_time).total_seconds()
            
            return {
                'status_code': response.status_code,
                'response_time': response_time,
                'accessible': response.status_code < 400,
                'redirected': len(response.history) > 0,
                'final_url': response.url
            }
        except Exception as e:
            return {
                'status_code': 0,
                'response_time': 0,
                'accessible': False,
                'error': str(e)
            }
    
    def analyze_sentiment(self, text):
        """Analyze sentiment of the content containing links"""
        try:
            blob = TextBlob(text)
            sentiment = blob.sentiment
            
            if sentiment.polarity > 0.1:
                sentiment_label = 'positive'
            elif sentiment.polarity < -0.1:
                sentiment_label = 'negative'
            else:
                sentiment_label = 'neutral'
            
            return {
                'polarity': sentiment.polarity,
                'subjectivity': sentiment.subjectivity,
                'label': sentiment_label
            }
        except:
            return {
                'polarity': 0,
                'subjectivity': 0,
                'label': 'neutral'
            }
    
    def analyze_links_enhanced(self, links, text='', platform='twitter'):
        """Comprehensive enhanced analysis"""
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
            'engagement_potential': {},
            'link_health': {},
            'sentiment_analysis': self.analyze_sentiment(text) if text else None
        }
        
        # Analyze each link
        link_statuses = []
        for link in links:
            category = self.categorize_link_enhanced(link)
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
            
            # Check link status (in background for performance)
            status = self.check_link_status(link)
            link_statuses.append(status)
        
        # Calculate percentages
        for category, count in analysis['categories'].items():
            analysis['categories'][category] = {
                'count': count,
                'percentage': round((count / analysis['total_links']) * 100, 1)
            }
        
        # Get top domains
        analysis['top_domains'] = sorted(analysis['domains'].items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Enhanced risk analysis
        shortener_count = analysis['categories'].get('shortener', {}).get('count', 0)
        affiliate_count = analysis['categories'].get('affiliate', {}).get('count', 0)
        
        risk_score = 0
        if shortener_count > 0:
            risk_score += (shortener_count / analysis['total_links']) * 40
        if affiliate_count > 0:
            risk_score += (affiliate_count / analysis['total_links']) * 20
        
        analysis['risk_analysis'] = {
            'shortener_ratio': round((shortener_count / analysis['total_links']) * 100, 1),
            'affiliate_ratio': round((affiliate_count / analysis['total_links']) * 100, 1),
            'risk_score': round(risk_score, 1),
            'risk_level': 'high' if risk_score > 30 else 'medium' if risk_score > 10 else 'low'
        }
        
        # Link health analysis
        accessible_links = sum(1 for status in link_statuses if status.get('accessible', False))
        avg_response_time = sum(status.get('response_time', 0) for status in link_statuses) / len(link_statuses)
        
        analysis['link_health'] = {
            'accessible_count': accessible_links,
            'accessibility_rate': round((accessible_links / len(links)) * 100, 1),
            'average_response_time': round(avg_response_time, 2),
            'broken_links': len(links) - accessible_links
        }
        
        # Engagement potential scoring
        social_count = analysis['categories'].get('social', {}).get('count', 0)
        engagement_score = 0
        
        if social_count > 0:
            engagement_score += (social_count / analysis['total_links']) * 30
        if analysis['sentiment_analysis'] and analysis['sentiment_analysis']['label'] == 'positive':
            engagement_score += 20
        if analysis['link_health']['accessibility_rate'] > 90:
            engagement_score += 15
        
        analysis['engagement_potential'] = {
            'score': round(engagement_score, 1),
            'level': 'high' if engagement_score > 40 else 'medium' if engagement_score > 20 else 'low'
        }
        
        # Store in database
        self.store_analysis(analysis, text, platform)
        
        return analysis
    
    def store_analysis(self, analysis, content, platform):
        """Store analysis in database for historical tracking"""
        try:
            content_hash = hashlib.md5(content.encode()).hexdigest()
            
            conn = sqlite3.connect('sociallinkr.db')
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO analyses 
                (content_hash, platform, total_links, unique_links, categories, risk_level, analysis_data)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                content_hash,
                platform,
                analysis['total_links'],
                analysis['unique_links'],
                json.dumps(analysis['categories']),
                analysis['risk_analysis']['risk_level'],
                json.dumps(analysis)
            ))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Database error: {e}")

# Initialize the enhanced engine
engine = EnhancedSocialLinkr()

@app.route('/')
def index():
    return render_template('enhanced_index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        text = data.get('text', '')
        platform = data.get('platform', 'twitter')
        
        if not text.strip():
            return jsonify({'error': 'No content provided'}), 400
        
        # Extract and analyze links
        links = engine.extract_links_enhanced(text, platform)
        analysis = engine.analyze_links_enhanced(links, text, platform)
        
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
            links = engine.extract_links_enhanced(post, platform)
            analysis = engine.analyze_links_enhanced(links, post, platform)
            
            results.append({
                'post_id': i + 1,
                'links': links,
                'analysis': analysis
            })
            
            all_links.extend(links)
        
        # Overall analysis
        overall_text = ' '.join(posts)
        overall_analysis = engine.analyze_links_enhanced(all_links, overall_text, platform)
        
        return jsonify({
            'success': True,
            'individual_results': results,
            'overall_analysis': overall_analysis,
            'total_posts': len(posts)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analytics')
def analytics():
    """Get historical analytics data"""
    try:
        conn = sqlite3.connect('sociallinkr.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT platform, COUNT(*) as count, AVG(total_links) as avg_links,
                   risk_level, created_at
            FROM analyses 
            WHERE created_at >= datetime('now', '-30 days')
            GROUP BY platform, risk_level
            ORDER BY created_at DESC
        ''')
        
        results = cursor.fetchall()
        conn.close()
        
        analytics_data = []
        for row in results:
            analytics_data.append({
                'platform': row[0],
                'count': row[1],
                'avg_links': round(row[2], 1),
                'risk_level': row[3],
                'date': row[4]
            })
        
        return jsonify({
            'success': True,
            'analytics': analytics_data
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
