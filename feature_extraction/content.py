import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urlparse, urljoin
import time

def extract_content_features(url):
    """
    Extract content-based features from a URL by fetching and analyzing the webpage.
    Returns a dictionary of features.
    """
    features = {
        'has_title': 0,
        'title_length': 0,
        'has_favicon': 0,
        'has_description': 0,
        'description_length': 0,
        'has_viewport': 0,
        'has_bootstrap': 0,
        'has_custom_css': 0,
        'external_css_count': 0,
        'internal_css_count': 0,
        'external_js_count': 0,
        'internal_js_count': 0,
        'iframe_count': 0,
        'missing_media_count': 0,
        'forms_count': 0,
        'password_forms_count': 0,
        'hidden_elements_count': 0,
        'popup_count': 0,
        'submit_button_count': 0,
        'image_count': 0,
        'css_total_length': 0,
        'js_total_length': 0,
        'has_social_media': 0,
        'has_right_click_disabled': 0,
        'has_hidden_fields': 0,
        'has_submit_button': 0,
        'has_password_field': 0,
        'has_hidden_fields_password': 0,
        'bank_mentions': 0,
        'pay_mentions': 0,
        'crypto_mentions': 0,
        'has_login_form': 0,
        'has_hidden_fields_login': 0,
        'has_submit_button_login': 0
    }
    
    try:
        # Add headers to mimic a real browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Fetch the webpage with timeout
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Title features
        title_tag = soup.find('title')
        if title_tag and title_tag.text:
            features['has_title'] = 1
            features['title_length'] = len(title_tag.text.strip())
        
        # Favicon
        favicon = soup.find('link', rel='icon') or soup.find('link', rel='shortcut icon')
        if favicon:
            features['has_favicon'] = 1
        
        # Meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            features['has_description'] = 1
            features['description_length'] = len(meta_desc.get('content').strip())
        
        # Viewport meta tag
        viewport = soup.find('meta', attrs={'name': 'viewport'})
        if viewport:
            features['has_viewport'] = 1
        
        # CSS and JS files
        css_links = soup.find_all('link', rel='stylesheet')
        for link in css_links:
            href = link.get('href')
            if href:
                if href.startswith('http') and not urlparse(href).netloc == urlparse(url).netloc:
                    features['external_css_count'] += 1
                else:
                    features['internal_css_count'] += 1
        
        # Count CSS content length
        style_tags = soup.find_all('style')
        for style in style_tags:
            if style.string:
                features['css_total_length'] += len(style.string)
        
        # JavaScript files
        js_scripts = soup.find_all('script', src=True)
        for script in js_scripts:
            src = script.get('src')
            if src:
                if src.startswith('http') and not urlparse(src).netloc == urlparse(url).netloc:
                    features['external_js_count'] += 1
                else:
                    features['internal_js_count'] += 1
        
        # Count JS content length
        inline_scripts = soup.find_all('script', lambda tag: not tag.get('src'))
        for script in inline_scripts:
            if script.string:
                features['js_total_length'] += len(script.string)
        
        # Iframes
        iframes = soup.find_all('iframe')
        features['iframe_count'] = len(iframes)
        
        # Forms
        forms = soup.find_all('form')
        features['forms_count'] = len(forms)
        
        # Password forms
        for form in forms:
            if form.find('input', {'type': 'password'}):
                features['password_forms_count'] += 1
                features['has_login_form'] = 1
        
        # Hidden elements
        hidden_elements = soup.find_all(style=re.compile(r'display\s*:\s*none|visibility\s*:\s*hidden'))
        features['hidden_elements_count'] = len(hidden_elements)
        
        # Popups (elements with onclick containing alert, prompt, confirm, or window.open)
        popup_elements = soup.find_all(onclick=re.compile(r'alert|prompt|confirm|window\.open', re.I))
        features['popup_count'] = len(popup_elements)
        
        # Submit buttons
        submit_buttons = soup.find_all('input', {'type': 'submit'}) + soup.find_all('button', string=re.compile(r'Submit|Login|Sign in', re.I))
        features['submit_button_count'] = len(submit_buttons)
        features['has_submit_button'] = 1 if features['submit_button_count'] > 0 else 0
        
        # Images
        images = soup.find_all('img')
        features['image_count'] = len(images)
        
        # Missing media (images with broken links)
        for img in images:
            src = img.get('src')
            if src and not (src.startswith('http') or src.startswith('data:')):
                features['missing_media_count'] += 1
        
        # Right-click disabled
        if soup.find_all(oncontextmenu="return false"):
            features['has_right_click_disabled'] = 1
        
        # Hidden fields
        hidden_inputs = soup.find_all('input', {'type': 'hidden'})
        features['has_hidden_fields'] = 1 if len(hidden_inputs) > 0 else 0
        features['has_hidden_fields_login'] = 1 if any(hidden_input for hidden_input in hidden_inputs 
                                                      if hidden_input.get('name') and any(word in hidden_input.get('name').lower() 
                                                                                      for word in ['user', 'email', 'login', 'password', 'pass'])) else 0
        features['has_hidden_fields_password'] = 1 if any(hidden_input for hidden_input in hidden_inputs 
                                                         if hidden_input.get('type') == 'password') else 0
        
        # Password fields
        password_fields = soup.find_all('input', {'type': 'password'})
        features['has_password_field'] = 1 if len(password_fields) > 0 else 0
        
        # Social media mentions
        social_domains = ['facebook.com', 'twitter.com', 'instagram.com', 'linkedin.com', 'youtube.com', 'pinterest.com']
        social_count = 0
        for link in soup.find_all('a', href=True):
            href = link['href'].lower()
            if any(domain in href for domain in social_domains):
                social_count += 1
        features['has_social_media'] = 1 if social_count > 0 else 0
        
        # Financial/bank mentions
        text_content = soup.get_text().lower()
        bank_terms = ['bank', 'account', 'login', 'sign in', 'secure', 'verify', 'update', 'confirm']
        pay_terms = ['pay', 'payment', 'credit card', 'debit card', 'visa', 'mastercard', 'paypal', 'checkout']
        crypto_terms = ['bitcoin', 'btc', 'ethereum', 'eth', 'crypto', 'wallet', 'exchange']
        
        features['bank_mentions'] = sum(text_content.count(term) for term in bank_terms)
        features['pay_mentions'] = sum(text_content.count(term) for term in pay_terms)
        features['crypto_mentions'] = sum(text_content.count(term) for term in crypto_terms)
        
        # Special case: hidden fields with login/password in name + submit button
        if features['has_hidden_fields_login'] and features['has_submit_button']:
            features['has_hidden_fields_login'] = 1
            features['has_submit_button_login'] = 1
            
    except Exception as e:
        # If we can't fetch or parse the content, return default features
        pass
    
    return features

if __name__ == "__main__":
    # Test the function
    test_url = "http://www.example.com"
    print(f"Testing content features for {test_url}")
    print(extract_content_features(test_url))