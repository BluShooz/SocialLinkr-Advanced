# SocialLinkr-Advanced Deployment Guide

## 🚀 Live Deployments

### Vercel (Production)
- **URL**: https://social-linkr-advanced-bvt77k4t8-jon-smiths-projects-a3dfc292.vercel.app
- **Status**: ✅ Live and Functional
- **Features**: Full Flask application with all analytics features
- **Deployment**: Automatic from main branch

### GitHub Pages
- **URL**: https://blushooz.github.io/SocialLinkr-Advanced/
- **Status**: ⏳ Building (may take several minutes)
- **Configuration**: Deploy from main branch, root folder

## 🛠️ Local Development

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Setup Instructions
1. Clone the repository:
   ```bash
   git clone https://github.com/BluShooz/SocialLinkr-Advanced.git
   cd SocialLinkr-Advanced
   ```

2. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:
   ```bash
   python app.py
   ```

5. Open your browser and navigate to: http://127.0.0.1:5000

## 📋 Features

- **Multi-Platform Analysis**: Twitter/X, Facebook, Instagram, LinkedIn, TikTok
- **Sentiment Analysis**: Advanced AI-powered content analysis
- **Risk Assessment**: Comprehensive social media risk evaluation
- **Beautiful Dashboard**: Modern UI with Chart.js visualizations
- **Bulk Analysis**: Process multiple posts simultaneously

## 🔧 Technical Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: TailwindCSS
- **Charts**: Chart.js
- **Deployment**: Vercel, GitHub Pages

## 📝 Deployment Configuration

### Vercel Configuration
The project includes a `vercel.json` file for seamless Vercel deployment:
- Configured for Python Flask applications
- Automatic builds from GitHub repository
- Environment variables support

### GitHub Pages Configuration
- Source: Deploy from main branch
- Folder: / (root)
- Custom domain: Not configured

---

*Last updated: September 22, 2025*

**Need help?** Check the README.md or open an issue on GitHub.              
