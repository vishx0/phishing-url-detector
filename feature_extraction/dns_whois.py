import socket
import whois
import urllib.parse
from datetime import datetime
import time
import struct

def extract_dns_whois_features(url):
    """
    Extract DNS and WHOIS features from a URL.
    Returns a dictionary of features.
    """
    features = {
        'domain_age_days': 0,
        'domain_registration_length': 0,
        'has_dns_record': 0,
        'dns_ttl': 0,
        'has_ssl_certificate': 0,
        'ssl_valid_days': 0,
        'ip_address': 0,  # Will store as integer
        'country': '',
        'is_ip_in_url': 0,
        'has_whois_info': 0,
        'registrar_known': 0,
        'updated_days_ago': 0
    }
    
    try:
        # Extract domain from URL
        parsed = urllib.parse.urlparse(url)
        domain = parsed.netloc
        
        # Remove port if present
        if ':' in domain:
            domain = domain.split(':')[0]
        
        # Remove www prefix for WHOIS lookup
        if domain.startswith('www.'):
            domain = domain[4:]
        
        # Check if domain is an IP address
        try:
            socket.inet_aton(domain)
            features['is_ip_in_url'] = 1
            # Convert IP address to integer
            features['ip_address'] = struct.unpack("!I", socket.inet_aton(domain))[0]
            # For IP addresses, we can't get WHOIS info easily
            return features
        except socket.error:
            pass  # Not an IP address, continue with domain lookup
        
        # Get DNS records
        try:
            ip_address = socket.gethostbyname(domain)
            features['has_dns_record'] = 1
            # Convert IP address to integer
            features['ip_address'] = struct.unpack("!I", socket.inet_aton(ip_address))[0]
            
            # Try to get TTL (this is approximate and may not work on all systems)
            try:
                # This is a simplified approach - real TTL lookup requires DNS query tools
                features['dns_ttl'] = 3600  # Default assumption
            except:
                features['dns_ttl'] = 0
        except socket.gaierror:
            features['has_dns_record'] = 0
        
        # Get WHOIS information
        try:
            w = whois.whois(domain)
            features['has_whois_info'] = 1
            
            # Domain creation date
            if w.creation_date:
                if isinstance(w.creation_date, list):
                    creation_date = w.creation_date[0]
                else:
                    creation_date = w.creation_date
                
                if isinstance(creation_date, datetime):
                    domain_age = (datetime.now() - creation_date).days
                    features['domain_age_days'] = max(0, domain_age)
                    
                    # Registration length (if we have expiration date)
                    if w.expiration_date:
                        if isinstance(w.expiration_date, list):
                            expiration_date = w.expiration_date[0]
                        else:
                            expiration_date = w.expiration_date
                        
                        if isinstance(expiration_date, datetime):
                            reg_length = (expiration_date - creation_date).days
                            features['domain_registration_length'] = max(0, reg_length)
                            
                            # Days since last update
                            if w.updated_date:
                                if isinstance(w.updated_date, list):
                                    updated_date = w.updated_date[0]
                                else:
                                    updated_date = w.updated_date
                                
                                if isinstance(updated_date, datetime):
                                    days_since_update = (datetime.now() - updated_date).days
                                    features['updated_days_ago'] = max(0, days_since_update)
            
            # Known registrars (legitimate ones)
            known_registrars = [
                'GoDaddy', 'Namecheap', 'Google', 'Cloudflare', 'Amazon', 
                'MarkMonitor', 'ENOM', 'Tucows', 'Network Solutions', 
                'Registrar of Domains', 'Public Interest Registry'
            ]
            
            if w.registrar:
                registrar_str = str(w.registrar).lower()
                features['registrar_known'] = 1 if any(reg.lower() in registrar_str for reg in known_registrars) else 0
                
        except Exception:
            # WHOIS lookup failed (rate limited, private domain, etc.)
            features['has_whois_info'] = 0
            
    except Exception:
        # If anything goes wrong, return default features
        pass
    
    return features

if __name__ == "__main__":
    # Test the function
    test_url = "http://www.google.com"
    print(f"Testing DNS/WHOIS features for {test_url}")
    print(extract_dns_whois_features(test_url))