"""
Simple test script for the phishing URL detector API.
Run this after starting the API server with: python -m api.main
"""

import requests
import json
import sys

def test_api():
    base_url = "http://localhost:8000"
    
    print("Testing Phishing URL Detector API")
    print("=" * 40)
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✓ Health check passed")
        else:
            print(f"✗ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to API. Make sure the server is running with: python -m api.main")
        return False
    
    # Test root endpoint
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✓ Root endpoint passed")
            print(f"  Response: {response.json()}")
        else:
            print(f"✗ Root endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Root endpoint error: {e}")
    
    # Test prediction endpoint
    test_urls = [
        ("http://www.google.com", "Should be legitimate"),
        ("http://www.github.com", "Should be legitimate"),
        ("http://www.paypal.com", "Should be legitimate"),
        ("http://g00gle-login.com", "Should be phishing (synthetic)"),
        ("http://amaz0n-security.net", "Should be phishing (synthetic)")
    ]
    
    print("\nTesting predictions:")
    print("-" * 40)
    
    for url, description in test_urls:
        try:
            payload = {"url": url}
            response = requests.post(
                f"{base_url}/api/predict/",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                status = "PHISHING" if result["is_phishing"] else "LEGITIMATE"
                prob = result["phishing_probability"]
                confidence = result["confidence"]
                print(f"✓ {url}")
                print(f"  {description}")
                print(f"  Result: {status} ({prob:.1%} phishing probability, {confidence} confidence)")
            else:
                print(f"✗ {url} - HTTP {response.status_code}")
                print(f"  Response: {response.text}")
        except requests.exceptions.Timeout:
            print(f"✗ {url} - Request timeout")
        except Exception as e:
            print(f"✗ {url} - Error: {e}")
    
    # Test batch endpoint
    print("\nTesting batch predictions:")
    print("-" * 40)
    try:
        urls = [{"url": url} for url, _ in test_urls[:3]]  # Test first 3 URLs
        payload = {"urls": urls}
        response = requests.post(
            f"{base_url}/api/batch/",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=15
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Batch request successful")
            print(f"  Total URLs: {result['summary']['total_urls']}")
            print(f"  Phishing detected: {result['summary']['phishing_count']}")
            for i, res in enumerate(result['results']):
                status = "PHISHING" if res["is_phishing"] else "LEGITIMATE"
                print(f"  {urls[i]['url']}: {status} ({res['phishing_probability']:.1%})")
        else:
            print(f"✗ Batch request failed: {response.status_code}")
            print(f"  Response: {response.text}")
    except Exception as e:
        print(f"✗ Batch request error: {e}")
    
    print("\n" + "=" * 40)
    print("Test completed. If you see connection errors,")
    print("make sure to start the API server first:")
    print("  python -m api.main")
    print("Then run this test again.")
    return True

if __name__ == "__main__":
    test_api()