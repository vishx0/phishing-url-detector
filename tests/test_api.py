import requests
import json

def test_health_endpoint():
    """Test the health endpoint"""
    try:
        response = requests.get('http://localhost:8000/health')
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'
        print("✓ Health endpoint test passed")
        return True
    except Exception as e:
        print(f"✗ Health endpoint test failed: {e}")
        return False

def test_root_endpoint():
    """Test the root endpoint"""
    try:
        response = requests.get('http://localhost:8000/')
        assert response.status_code == 200
        data = response.json()
        assert 'message' in data
        print("✓ Root endpoint test passed")
        return True
    except Exception as e:
        print(f"✗ Root endpoint test failed: {e}")
        return False

def test_predict_endpoint():
    """Test the prediction endpoint with a sample URL"""
    try:
        # Test with a known safe URL
        test_url = "http://www.google.com"
        payload = {"url": test_url}
        
        response = requests.post(
            'http://localhost:8000/api/predict/',
            json=payload,
            headers={'Content-Type': 'application/json'}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert 'url' in data
        assert 'is_phishing' in data
        assert 'phishing_probability' in data
        assert 'confidence' in data
        
        # Check data types
        assert isinstance(data['url'], str)
        assert isinstance(data['is_phishing'], bool)
        assert isinstance(data['phishing_probability'], float)
        assert isinstance(data['confidence'], str)
        
        # Check probability is in valid range
        assert 0.0 <= data['phishing_probability'] <= 1.0
        
        print(f"✓ Prediction endpoint test passed for {test_url}")
        print(f"  Result: {'PHISHING' if data['is_phishing'] else 'LEGITIMATE'} "
              f"({data['phishing_probability']:.2%} confidence: {data['confidence']})")
        return True
    except Exception as e:
        print(f"✗ Prediction endpoint test failed: {e}")
        return False

def test_batch_endpoint():
    """Test the batch prediction endpoint"""
    try:
        test_urls = [
            "http://www.google.com",
            "http://www.github.com"
        ]
        payload = {"urls": [{"url": url} for url in test_urls]}
        
        response = requests.post(
            'http://localhost:8000/api/batch/',
            json=payload,
            headers={'Content-Type': 'application/json'}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert 'results' in data
        assert 'summary' in data
        assert len(data['results']) == len(test_urls)
        
        # Check each result
        for i, result in enumerate(data['results']):
            assert 'url' in result
            assert 'is_phishing' in result
            assert 'phishing_probability' in result
            assert 'confidence' in result
            assert result['url'] == test_urls[i]
        
        # Check summary
        assert 'total_urls' in data['summary']
        assert data['summary']['total_urls'] == len(test_urls)
        
        print(f"✓ Batch endpoint test passed for {len(test_urls)} URLs")
        return True
    except Exception as e:
        print(f"✗ Batch endpoint test failed: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("Running API tests...")
    print("=" * 50)
    
    tests = [
        test_health_endpoint,
        test_root_endpoint,
        test_predict_endpoint,
        test_batch_endpoint
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("=" * 50)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed!")
        return True
    else:
        print("❌ Some tests failed.")
        return False

if __name__ == "__main__":
    run_all_tests()