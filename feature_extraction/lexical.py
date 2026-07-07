import re
from urllib.parse import urlparse

def extract_lexical_features(url):
    """
    Extract lexical features from a URL.
    Returns a dictionary of features.
    """
    features = {}
    
    # Parse the URL
    try:
        parsed = urlparse(url)
        domain = parsed.netloc
        path = parsed.path
    except:
        # If parsing fails, return default features
        return {
            'url_length': 0,
            'domain_length': 0,
            'path_length': 0,
            'count_dot': 0,
            'count_hyphen': 0,
            'count_at': 0,
            'count_question': 0,
            'count_and': 0,
            'count_or': 0,
            'count_eq': 0,
            'count_underscore': 0,
            'count_tilde': 0,
            'count_percent': 0,
            'count_slash': 0,
            'count_star': 0,
            'count_colon': 0,
            'count_comma': 0,
            'count_semicolon': 0,
            'count_dollar': 0,
            'count_space': 0,
            'count_www': 0,
            'count_com': 0,
            'count_http': 0,
            'count_https': 0,
            'count_digits': 0,
            'count_letters': 0,
            'count_dir': 0,
            'embed_domain': 0
        }
    
    # URL length
    features['url_length'] = len(url)
    
    # Domain length
    features['domain_length'] = len(domain)
    
    # Path length
    features['path_length'] = len(path)
    
    # Count special characters
    features['count_dot'] = url.count('.')
    features['count_hyphen'] = url.count('-')
    features['count_at'] = url.count('@')
    features['count_question'] = url.count('?')
    features['count_and'] = url.count('&')
    features['count_or'] = url.count('|')
    features['count_eq'] = url.count('=')
    features['count_underscore'] = url.count('_')
    features['count_tilde'] = url.count('~')
    features['count_percent'] = url.count('%')
    features['count_slash'] = url.count('/')
    features['count_star'] = url.count('*')
    features['count_colon'] = url.count(':')
    features['count_comma'] = url.count(',')
    features['count_semicolon'] = url.count(';')
    features['count_dollar'] = url.count('$')
    features['count_space'] = url.count(' ')
    
    # Count specific strings
    features['count_www'] = url.count('www')
    features['count_com'] = url.count('.com')
    features['count_http'] = url.count('http')
    features['count_https'] = url.count('https')
    
    # Count digits and letters
    features['count_digits'] = sum(c.isdigit() for c in url)
    features['count_letters'] = sum(c.isalpha() for c in url)
    
    # Count directories in path
    features['count_dir'] = path.count('/')
    
    # Check if domain is in path (possible obfuscation)
    features['embed_domain'] = 1 if domain and domain in path else 0
    
    return features

if __name__ == "__main__":
    # Test the function
    test_url = "http://www.example.com/path?query=value"
    print(extract_lexical_features(test_url))