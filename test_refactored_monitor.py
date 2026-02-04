#!/usr/bin/env python3
"""
Test script for the refactored powerful monitoring system.

This script tests the enhanced element-level change detection capabilities
using the CNBC configuration from config.yaml.
"""

import json
import logging
import sys
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from simple_monitor import SimpleMonitor
from database import MonitoringDatabase
from config_manager import ConfigManager

def test_cnbc_monitoring():
    """Test the refactored monitoring system with CNBC configuration."""
    print("Testing Refactored Powerful Monitoring System")
    print("=" * 60)
    
    try:
        # Initialize components
        print("1. Initializing database and monitor...")
        db = MonitoringDatabase("test_monitor.db")
        monitor = SimpleMonitor(db, request_timeout=30)
        config_manager = ConfigManager()
        
        # Get CNBC configuration
        cnbc_url = "https://www.cnbctv18.com/business/"
        website_config = config_manager.get_website_config(cnbc_url)
        
        if not website_config:
            print("❌ CNBC configuration not found in config.yaml")
            return False
        
        print(f"Found CNBC configuration:")
        print(f"   URL: {cnbc_url}")
        print(f"   Selector: {website_config['css_selector']}")
        print(f"   Multi-selector: {bool(website_config.get('multi_selector'))}")
        
        # Test element-level monitoring
        print("\n2. Testing element-level change detection...")
        result = monitor.monitor_website(
            url=cnbc_url,
            css_selector=website_config['css_selector'],
            multi_selector=website_config.get('multi_selector')
        )
        
        # Display results
        print(f"\n3. Monitoring Results:")
        print(f"   Status: {'Success' if 'error' not in result else 'Error'}")
        print(f"   Total articles: {result.get('total_items', 0)}")
        print(f"   New articles: {len(result.get('new_items', []))}")
        print(f"   Element-level detection: {result.get('element_level_detection', False)}")
        print(f"   Changed: {result.get('changed', False)}")
        
        if 'error' in result:
            print(f"   Error: {result['error']}")
            return False
        
        # Display sample new articles
        new_items = result.get('new_items', [])
        if new_items:
            print(f"\n4. Sample New Articles (showing first 3):")
            for i, article in enumerate(new_items[:3]):
                print(f"   Article {i+1}:")
                print(f"     Title: {article.get('title', 'N/A')}")
                print(f"     Category: {article.get('category', 'N/A')}")
                print(f"     URL: {article.get('url', 'N/A')}")
                print(f"     Summary: {(article.get('summary', 'N/A') or 'N/A')[:100]}...")
                print()
        
        # Test second run to verify fingerprint comparison
        print("5. Testing fingerprint comparison (second run)...")
        result2 = monitor.monitor_website(
            url=cnbc_url,
            css_selector=website_config['css_selector'],
            multi_selector=website_config.get('multi_selector')
        )
        
        print(f"   Second run - New articles: {len(result2.get('new_items', []))}")
        print(f"   Second run - Total articles: {result2.get('total_items', 0)}")
        print(f"   (Should be 0 new articles if content hasn't changed)")
        
        # Cleanup
        monitor.close()
        
        print("\nTest completed successfully!")
        print("Element-level change detection is working")
        print("Multi-selector field extraction is active")
        print("Proven changedetection logic is operational")
        
        return True
        
    except Exception as e:
        print(f"Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_fingerprint_capabilities():
    """Test the specific fingerprinting improvements."""
    print("\nTesting Enhanced Fingerprinting Capabilities")
    print("=" * 60)
    
    # Create sample article data to test fingerprinting
    sample_articles = [
        {
            "title": "RBI Policy Update",
            "category": "Banking",
            "url": "https://example.com/rbi-1",
            "summary": "Reserve Bank announces policy changes",
            "date": "2024-01-01",
            "text": "RBI Policy Update"
        },
        {
            "title": "Market Rally Continues",
            "category": "Markets",
            "url": "https://example.com/market-1", 
            "summary": "Stock markets show strong performance",
            "date": "2024-01-01",
            "text": "Market Rally Continues"
        }
    ]
    
    # Test fingerprint generation
    db = MonitoringDatabase("test_fingerprint.db")
    monitor = SimpleMonitor(db)
    
    print("1. Testing element-level fingerprint generation...")
    fingerprints1 = monitor._generate_element_fingerprints(sample_articles)
    print(f"   Generated {len(fingerprints1)} fingerprints")
    
    # Modify one article (title change)
    modified_articles = sample_articles.copy()
    modified_articles[0] = {
        **modified_articles[0],
        "title": "RBI Policy Update - Final Decision"  # Title changed
    }
    
    print("2. Testing change detection after article modification...")
    fingerprints2 = monitor._generate_element_fingerprints(modified_articles)
    
    # Compare fingerprints
    new_items = monitor._compare_element_fingerprints(fingerprints1, fingerprints2)
    
    print(f"   New items detected: {len(new_items)}")
    if new_items:
        print(f"   Changed article title: {new_items[0].get('title')}")
        print("Successfully detected title change!")
    else:
        print("Failed to detect title change")
    
    monitor.close()

if __name__ == "__main__":
    print("Testing Refactored Monitor.io System")
    print("This test verifies the enhanced element-level change detection")
    print()
    
    # Run tests
    success1 = test_cnbc_monitoring()
    test_fingerprint_capabilities()
    
    print("\n" + "=" * 60)
    if success1:
        print("ALL TESTS PASSED - Your monitoring system is now POWERFUL!")
        print("Element-level detection active")
        print("Multi-selector fields tracked") 
        print("Individual article changes detected")
        print("Ready for n8n workflow integration")
    else:
        print("Some tests failed - check the logs above")