import numpy as np
import pandas as pd
from .lexical import extract_lexical_features
from .content import extract_content_features
from .dns_whois import extract_dns_whois_features
from .ssl import extract_ssl_features
import time
import asyncio
import requests

def resolve_url(url):
    """
    Resolve shortened URLs to their final destination.
    """
    try:
        response = requests.head(url, allow_redirects=True, timeout=5)
        return response.url
    except Exception as e:
        print(f"Error resolving URL {url}: {e}")
        return url

async def extract_all_features_async(url):
    """
    Extract all features from a URL concurrently.
    """
    # First resolve the URL if it's shortened
    resolved_url = await asyncio.to_thread(resolve_url, url)
    
    # Run extractors in parallel using threads since they are synchronous/blocking
    tasks = [
        asyncio.to_thread(extract_lexical_features, resolved_url),
        asyncio.to_thread(extract_dns_whois_features, resolved_url),
        asyncio.to_thread(extract_ssl_features, resolved_url),
        asyncio.to_thread(extract_content_features, resolved_url)
    ]
    
    results = await asyncio.gather(*tasks)
    
    all_features = {}
    for result in results:
        all_features.update(result)
        
    return all_features

def extract_all_features(url):
    """
    Synchronous wrapper for extract_all_features_async.
    """
    return asyncio.run(extract_all_features_async(url))

async def async_extract_features_batch(urls):
    """
    Asynchronously extract features for a batch of URLs.
    """
    tasks = [extract_all_features_async(url) for url in urls]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    features_list = []
    for i, res in enumerate(results):
        if isinstance(res, Exception):
            print(f"Error extracting features for {urls[i]}: {res}")
            features_list.append({})
        else:
            features_list.append(res)
    
    # Convert to DataFrame and fill missing values with 0
    df = pd.DataFrame(features_list)
    df = df.fillna(0)
    
    return df

def extract_features_batch(urls):
    """
    Extract features for a batch of URLs (Synchronous wrapper).
    """
    return asyncio.run(async_extract_features_batch(urls))

def get_feature_names():
    """
    Get the list of all feature names.
    """
    # Return a sample to get feature names
    sample_url = "http://example.com"
    sample_features = extract_all_features(sample_url)
    return list(sample_features.keys())

if __name__ == "__main__":
    # Test the pipeline
    test_urls = [
        "http://www.google.com",
        "http://www.example.com",
        "https://github.com"
    ]
    
    print("Testing feature extraction pipeline...")
    df = extract_features_batch(test_urls)
    print(f"Extracted features for {len(df)} URLs")
    print(f"Number of features: {len(df.columns)}")
    print("\nFeature names:")
    for feature in sorted(df.columns):
        print(f"  {feature}")
    print("\nSample feature values (first URL):")
    for feature, value in df.iloc[0].items():
        print(f"  {feature}: {value}")