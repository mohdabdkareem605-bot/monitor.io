#!/usr/bin/env python3
"""
Test script for URL-only monitoring requests.

Tests the new simplified API that accepts only URL in the request body.
"""

import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def test_url_only_request():
    """Test monitoring with URL-only request"""
    print("Testing URL-only monitoring request...")
    
    # Test with CNBCTV18 Business (from config.yaml)
    test_request = {
        "url": "https://www.cnbctv18.com/business/"
    }
    
    print(f"Request payload: {json.dumps(test_request, indent=2)}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/monitor",
            json=test_request,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("SUCCESS! URL-only request worked")
            print(f"New items found: {len(result.get('new_items', []))}")
            print(f"Total items: {result.get('total_items', 0)}")
            print(f"Changed: {result.get('changed', False)}")
            
            # Show first item if available
            new_items = result.get('new_items', [])
            if new_items:
                first_item = new_items[0]
                print(f"First item text: {first_item.get('text', 'No text')[:100]}...")
                if first_item.get('title'):
                    print(f"First item title: {first_item.get('title', '')[:100]}...")
            
            return True
        else:
            print("Request failed")
            try:
                error_detail = response.json()
                print(f"Error: {json.dumps(error_detail, indent=2)}")
            except:
                print(f"Error: {response.text}")
            return False
            
    except requests.ConnectionError:
        print("Connection failed - make sure the server is running on http://localhost:8000")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_unconfigured_url():
    """Test with URL not in configuration"""
    print("\nTesting unconfigured URL (should return 404)...")
    
    test_request = {
        "url": "https://example.com/not-configured"
    }
    
    print(f"Request payload: {json.dumps(test_request, indent=2)}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/monitor",
            json=test_request,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 404:
            print("CORRECT! Unconfigured URL returned 404")
            try:
                error_detail = response.json()
                print(f"Error message: {error_detail}")
            except:
                pass
            return True
        else:
            print("❌ Expected 404 for unconfigured URL")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_health_check():
    """Test health endpoint"""
    print("\nTesting health check...")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("Health check passed")
            return True
        else:
            print("❌ Health check failed")
            return False
            
    except Exception as e:
        print(f"❌ Health check error: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("Monitor.io URL-Only Request Test Suite")
    print("=" * 50)
    
    # Check if server is running
    if not test_health_check():
        print("\n❌ Server is not running. Start it with: python main.py")
        sys.exit(1)
    
    # Test configured URL
    test1_result = test_url_only_request()
    
    # Test unconfigured URL
    test2_result = test_unconfigured_url()
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary:")
    print(f"URL-only request: {'PASS' if test1_result else 'FAIL'}")
    print(f"Unconfigured URL: {'PASS' if test2_result else 'FAIL'}")
    
    if test1_result and test2_result:
        print("\nAll tests passed! URL-only requests are working correctly.")
    else:
        print("\nSome tests failed. Check the output above.")

if __name__ == "__main__":
    main()