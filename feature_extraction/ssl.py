import ssl
import socket
from urllib.parse import urlparse
from datetime import datetime
import certifi

def extract_ssl_features(url):
    """
    Extract SSL/TLS features from a URL.
    Returns a dictionary of features.
    """
    features = {
        'has_ssl': 0,
        'ssl_valid': 0,
        'ssl_issuer': '',
        'ssl_subject': '',
        'ssl_version': '',
        'ssl_days_to_expire': 0,
        'ssl_days_since_issued': 0,
        'ssl_self_signed': 0,
        'ssl_san_count': 0
    }
    
    try:
        # Parse URL to get hostname
        parsed = urlparse(url)
        hostname = parsed.hostname
        
        if not hostname:
            return features
            
        # Remove port if present in hostname (though urlparse should handle this)
        if ':' in hostname:
            hostname = hostname.split(':')[0]
        
        # Create SSL context
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        
        # Connect and get certificate
        with socket.create_connection((hostname, 443), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                
                # Basic SSL info
                features['has_ssl'] = 1
                features['ssl_valid'] = 1  # If we got here, cert is valid for connection
                
                # Issuer
                issuer = dict(x[0] for x in cert.get('issuer', []))
                features['ssl_issuer'] = issuer.get('organizationName', '')
                
                # Subject
                subject = dict(x[0] for x in cert.get('subject', []))
                features['ssl_subject'] = subject.get('commonName', '')
                
                # SSL version
                features['ssl_version'] = ssock.version()
                
                # Validity dates
                not_after = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
                not_before = datetime.strptime(cert['notBefore'], '%b %d %H:%M:%S %Y %Z')
                now = datetime.now()
                
                features['ssl_days_to_expire'] = max(0, (not_after - now).days)
                features['ssl_days_since_issued'] = max(0, (now - not_before).days)
                
                # Check if self-signed
                features['ssl_self_signed'] = 1 if issuer.get('organizationName') == subject.get('organizationName') else 0
                
                # Subject Alternative Names count
                san_list = cert.get('subjectAltName', [])
                features['ssl_san_count'] = len(san_list)
                
    except Exception:
        # If anything goes wrong (connection failed, no SSL, etc.), return default features
        pass
    
    return features

if __name__ == "__main__":
    # Test the function
    test_url = "https://www.google.com"
    print(f"Testing SSL features for {test_url}")
    print(extract_ssl_features(test_url))