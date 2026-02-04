"""
Simplified monitoring logic for website change detection.

This module implements the core "replace-not-extend" monitoring pattern,
focusing solely on detecting newly added content items.
"""

import hashlib
import json
import logging
import requests
import sys
import os
from typing import Dict, List, Any, Optional
from datetime import datetime

# Add changedetection modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'changedetection'))

# Import proven changedetection modules
from element_extraction.multi_selector import MultiSelectorExtractor
from fingerprinting.factory import FingerprinterFactory

from database import MonitoringDatabase

logger = logging.getLogger(__name__)


class SimpleMonitor:
    """
    Powerful website monitor with element-level change detection.
    
    Uses proven changedetection modules for individual article tracking.
    Detects changes to title, category, date, summary, and all multi-selector fields.
    """
    
    def __init__(self, db: MonitoringDatabase, request_timeout: int = 30):
        """
        Initialize the powerful monitor with changedetection modules.
        
        Args:
            db (MonitoringDatabase): Database instance
            request_timeout (int): HTTP request timeout in seconds
        """
        self.db = db
        self.request_timeout = request_timeout
        self.session = requests.Session()
        
        # Initialize proven fingerprinter for element-level detection
        self.fingerprinter = FingerprinterFactory.create('content_hash', {'normalize': True})
        # Use realistic browser headers to bypass 403 blocks
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0'
        })
    
    def monitor_website(self, url: str, css_selector: str, multi_selector: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Monitor a website for changes using powerful element-level detection.
        
        Now uses proven changedetection logic for individual article tracking.
        Detects changes to title, category, date, summary, and all multi-selector fields.
        
        Args:
            url (str): Website URL to monitor
            css_selector (str): CSS selector for content extraction
            multi_selector (Optional[Dict[str, Any]]): Advanced multi-field extraction config
            
        Returns:
            Dict[str, Any]: Response containing new items and metadata
        """
        try:
            # Get previous element-level fingerprints from database
            stored_data = self.db.get_website(url)
            previous_fingerprints = stored_data.get('element_fingerprints', {}) if stored_data else {}
            
            # Extract current content using proven changedetection logic
            current_elements = self._extract_content(url, css_selector, multi_selector)
            
            # Generate element-level fingerprints (CRITICAL FIX: Individual article fingerprinting)
            current_fingerprints = self._generate_element_fingerprints(current_elements)
            logger.info(f"DEBUG: Generated {len(current_fingerprints)} element fingerprints")
            
            # Find new items using proven comparison logic
            new_items = self._compare_element_fingerprints(previous_fingerprints, current_fingerprints)
            logger.info(f"DEBUG: Previous fingerprints: {len(previous_fingerprints)}, Current: {len(current_fingerprints)}, New items: {len(new_items)}")
            
            # Create summary fingerprint for backward compatibility
            summary_fingerprint = hashlib.sha256(
                json.dumps(list(current_fingerprints.keys()), sort_keys=True).encode('utf-8')
            ).hexdigest()
            
            # Update database with current state and element fingerprints
            self.db.upsert_website(
                url, 
                css_selector, 
                current_elements, 
                summary_fingerprint,
                element_fingerprints=current_fingerprints
            )
            
            # Enhanced logging with element-level insights
            logger.info(f"Monitored {url}: {len(current_elements)} total articles, {len(new_items)} new articles detected")
            if new_items:
                logger.info(f"New articles found: {[item.get('title', item.get('text', 'Unknown'))[:50] + '...' for item in new_items[:3]]}")
            
            return {
                'url': url,
                'timestamp': datetime.utcnow().isoformat(),
                'new_items': new_items,
                'total_items': len(current_elements),
                'changed': len(new_items) > 0
            }
            
        except Exception as e:
            error_msg = f"Error monitoring {url}: {str(e)}"
            logger.error(error_msg, exc_info=True)  # Include stack trace for better debugging
            return {
                'url': url,
                'timestamp': datetime.utcnow().isoformat(),
                'error': error_msg,
                'new_items': [],
                'total_items': 0,
                'changed': False
            }
    
    def _extract_content(self, url: str, css_selector: str, multi_selector: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Extract content using proven changedetection MultiSelectorExtractor logic.
        
        Args:
            url (str): Website URL
            css_selector (str): CSS selector for content extraction
            multi_selector (Optional[Dict[str, Any]]): Advanced multi-field extraction config
            
        Returns:
            List[Dict[str, Any]]: Extracted content items with complete field coverage
        """
        try:
            # Keep proven HTTP fetching logic with enhanced headers
            headers_override = {
                'Referer': url,  # Set referer to the same domain
                'Origin': '/'.join(url.split('/')[:3]),  # Extract domain for origin
                'Sec-Ch-Ua': '"Google Chrome";v="119", "Chromium";v="119", "Not?A_Brand";v="24"',
                'Sec-Ch-Ua-Mobile': '?0',
                'Sec-Ch-Ua-Platform': '"Windows"'
            }
            
            # Fetch website content with enhanced headers
            response = self.session.get(
                url, 
                timeout=self.request_timeout,
                headers=headers_override,
                allow_redirects=True
            )
            response.raise_for_status()
            
            # USE PROVEN CHANGEDETECTION LOGIC: MultiSelectorExtractor
            if multi_selector:
                extractor = MultiSelectorExtractor(
                    main_selector=multi_selector.get('main', css_selector),
                    selector_mappings=multi_selector.get('mappings', {})
                )
            else:
                extractor = MultiSelectorExtractor(main_selector=css_selector)
            
            # Extract using proven method that handles complex selectors better
            elements = extractor.extract(response.text)
            
            # Add metadata and ensure consistent structure
            for i, element in enumerate(elements):
                element['index'] = i
                element['extracted_at'] = datetime.utcnow().isoformat()
                
                # Ensure we have basic fields for compatibility
                if 'text' not in element and 'title' in element:
                    element['text'] = element['title']
                elif 'text' not in element:
                    # Fallback to any available text content
                    element['text'] = str(element.get('html', ''))[:200] + '...' if len(str(element.get('html', ''))) > 200 else str(element.get('html', ''))
            
            logger.info(f"Extracted {len(elements)} items from {url} using proven changedetection logic")
            return elements
            
        except requests.RequestException as e:
            logger.error(f"HTTP error fetching {url}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Content extraction error for {url}: {str(e)}")
            raise
    
    
    def _generate_element_fingerprints(self, elements: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """
        Generate individual fingerprints for each element using proven changedetection logic.
        This replaces the flawed page-level fingerprinting with element-level detection.
        
        Args:
            elements (List[Dict[str, Any]]): Extracted elements
            
        Returns:
            Dict[str, Dict[str, Any]]: Mapping of fingerprint -> element data
        """
        try:
            if not elements:
                logger.warning("No elements provided for fingerprinting")
                return {}
            
            # PROVEN LOGIC: Convert each element to string for individual fingerprinting
            element_strings = []
            valid_elements = []
            
            for i, element in enumerate(elements):
                try:
                    element_str = json.dumps(element, sort_keys=True, default=str)
                    element_strings.append(element_str)
                    valid_elements.append(element)
                except (TypeError, ValueError) as e:
                    logger.warning(f"Failed to serialize element {i}: {str(e)}")
                    # Create fallback fingerprint using basic data
                    fallback_element = {
                        'text': str(element.get('text', '')),
                        'index': element.get('index', i),
                        'extracted_at': element.get('extracted_at', datetime.utcnow().isoformat())
                    }
                    element_strings.append(json.dumps(fallback_element, sort_keys=True))
                    valid_elements.append(fallback_element)
            
            if not element_strings:
                logger.error("No valid elements could be serialized for fingerprinting")
                return {}
            
            # Use proven changedetection fingerprinter for batch processing
            fingerprint_to_content = self.fingerprinter.generate_fingerprints_batch(element_strings)
            
            # Create reverse mapping: fingerprint -> element data (like reference project)
            result = {}
            for content_str, fingerprint in fingerprint_to_content.items():
                try:
                    element_data = json.loads(content_str)
                    result[fingerprint] = element_data
                except json.JSONDecodeError as e:
                    logger.warning(f"Failed to parse fingerprinted content: {str(e)}")
                    continue
            
            logger.info(f"Generated {len(result)} individual element fingerprints ({len(elements) - len(result)} failed)")
            return result
            
        except Exception as e:
            logger.error(f"Critical error in element fingerprinting: {str(e)}", exc_info=True)
            # Return empty dict to prevent total failure
            return {}
    
    def _compare_element_fingerprints(self, previous_fingerprints: Dict[str, Dict[str, Any]], 
                                     current_fingerprints: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Compare element fingerprints using proven changedetection logic.
        Finds newly added articles by comparing individual element fingerprints.
        
        Args:
            previous_fingerprints (Dict[str, Dict[str, Any]]): Previous element fingerprints
            current_fingerprints (Dict[str, Dict[str, Any]]): Current element fingerprints
            
        Returns:
            List[Dict[str, Any]]: New elements only
        """
        try:
            if not current_fingerprints:
                logger.warning("No current fingerprints to compare")
                return []
                
            if not previous_fingerprints:
                # First check - all current elements are new
                new_items = list(current_fingerprints.values())
                logger.info(f"First run: {len(new_items)} items are new")
                return new_items
            
            # PROVEN LOGIC: Use changedetection's comparison method
            # Convert back to the format expected by the fingerprinter
            previous_content_map = {}
            current_content_map = {}
            
            # Safely convert previous fingerprints
            for fp, data in previous_fingerprints.items():
                try:
                    previous_content_map[fp] = json.dumps(data, sort_keys=True, default=str)
                except (TypeError, ValueError) as e:
                    logger.warning(f"Failed to serialize previous fingerprint {fp}: {str(e)}")
                    continue
            
            # Safely convert current fingerprints
            for fp, data in current_fingerprints.items():
                try:
                    current_content_map[fp] = json.dumps(data, sort_keys=True, default=str)
                except (TypeError, ValueError) as e:
                    logger.warning(f"Failed to serialize current fingerprint {fp}: {str(e)}")
                    continue
            
            if not current_content_map:
                logger.error("No valid current fingerprints could be processed")
                return []
            
            # Use proven comparison logic
            comparison_result = self.fingerprinter.compare_fingerprints(
                previous_content_map, current_content_map
            )
            
            # Convert new content strings back to dictionaries
            new_items = []
            for content_str in comparison_result.get('new', []):
                try:
                    new_items.append(json.loads(content_str))
                except json.JSONDecodeError as e:
                    logger.warning(f"Failed to parse new item content: {str(e)}")
                    continue
            
            # Enhanced logging with insights
            total_previous = len(previous_fingerprints)
            total_current = len(current_fingerprints)
            unchanged_count = len(comparison_result.get('unchanged', []))
            removed_count = len(comparison_result.get('removed', []))
            
            logger.info(f"Element-level comparison: {len(new_items)} new, {unchanged_count} unchanged, {removed_count} removed (was {total_previous}, now {total_current})")
            
            return new_items
            
        except Exception as e:
            logger.error(f"Critical error in fingerprint comparison: {str(e)}", exc_info=True)
            # Fallback: if comparison fails, assume all current items are new to prevent data loss
            logger.warning("Falling back to treating all current items as new due to comparison error")
            return list(current_fingerprints.values()) if current_fingerprints else []
    
    
    def close(self):
        """Clean up resources."""
        self.session.close()
        self.db.close()