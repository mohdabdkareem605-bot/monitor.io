import logging
import time
from typing import Dict, Any, List, Optional, Tuple, Callable
import json

from content_fetcher import BaseFetcher
from element_extraction import BaseExtractor
from fingerprinting import FingerprinterFactory

logger = logging.getLogger(__name__)

class NewsMonitor:
    """
    Core monitoring system that tracks news websites for changes.
    
    This class orchestrates the process of fetching content, extracting elements,
    generating fingerprints, and detecting changes.
    """
    
    def __init__(self, fetcher: BaseFetcher):
        """
        Initialize the monitor with a content fetcher.
        
        Args:
            fetcher (BaseFetcher): Content fetcher to use for retrieving content
        """
        self.fetcher = fetcher
        self.sites = {}
        self.previous_fingerprints = {}
        self.current_fingerprints = {}
    
    def add_site(self, site_id: str, url: str, extractor: BaseExtractor, 
                fingerprinter_type: str, fingerprinter_config: Optional[Dict[str, Any]] = None,
                check_interval: int = 3600):
        """
        Add a site to monitor.
        
        Args:
            site_id (str): Unique identifier for the site
            url (str): URL of the site to monitor
            extractor (BaseExtractor): Element extractor to use
            fingerprinter_type (str): Type of fingerprinter to use ('content_hash' or 'semantic')
            fingerprinter_config (Dict[str, Any], optional): Configuration for the fingerprinter
            check_interval (int, optional): Interval between checks in seconds (default: 1 hour)
        """
        self.sites[site_id] = {
            'url': url,
            'extractor': extractor,
            'fingerprinter_type': fingerprinter_type,
            'fingerprinter_config': fingerprinter_config or {},
            'check_interval': check_interval,
            'last_check': 0,
            'elements': []
        }
        
        # Initialize fingerprints dictionary for this site
        if site_id not in self.previous_fingerprints:
            self.previous_fingerprints[site_id] = {}
        
        if site_id not in self.current_fingerprints:
            self.current_fingerprints[site_id] = {}
    
    def check_site(self, site_id: str) -> Dict[str, List[Dict[str, Any]]]:
        """
        Check a site for changes.
        
        Args:
            site_id (str): ID of the site to check
            
        Returns:
            Dict[str, List[Dict[str, Any]]]: Dictionary with 'new', 'removed', and 'unchanged' elements
        """
        if site_id not in self.sites:
            logger.error(f"Site {site_id} not found")
            return {'new': [], 'removed': [], 'unchanged': []}
        
        site = self.sites[site_id]
        
        # Fetch content
        success = self.fetcher.fetch(site['url'], timeout=30)
        if not success:
            logger.error(f"Failed to fetch content from {site['url']}")
            return {'new': [], 'removed': [], 'unchanged': []}
        
        content = self.fetcher.get_content()
        
        # Extract elements
        elements = site['extractor'].extract(content)
        site['elements'] = elements
        
        # Create fingerprinter
        fingerprinter = FingerprinterFactory.create(
            site['fingerprinter_type'], 
            site['fingerprinter_config']
        )
        
        # Generate fingerprints for current elements
        if site['fingerprinter_type'] == 'content_hash':
            # For content hash, we need to convert elements to strings
            element_strings = [json.dumps(element) for element in elements]
            self.current_fingerprints[site_id] = fingerprinter.generate_fingerprints_batch(element_strings)
        else:
            # For semantic fingerprinting
            fingerprints = {}
            for element in elements:
                fingerprint = fingerprinter.generate_fingerprint(element)
                fingerprints[fingerprint] = element
            self.current_fingerprints[site_id] = fingerprints
        
        # Compare with previous fingerprints
        if not self.previous_fingerprints[site_id]:
            # First check, all elements are new
            result = {
                'new': list(self.current_fingerprints[site_id].values()),
                'removed': [],
                'unchanged': []
            }
        else:
            # Compare fingerprints
            result = fingerprinter.compare_fingerprints(
                self.previous_fingerprints[site_id],
                self.current_fingerprints[site_id]
            )
        
        # Update previous fingerprints for next check
        self.previous_fingerprints[site_id] = self.current_fingerprints[site_id]
        site['last_check'] = time.time()
        
        return result
    
    def check_all_sites(self) -> Dict[str, Dict[str, List[Dict[str, Any]]]]:
        """
        Check all sites for changes.
        
        Returns:
            Dict[str, Dict[str, List[Dict[str, Any]]]]: Dictionary mapping site IDs to change results
        """
        results = {}
        
        for site_id in self.sites:
            # Check if it's time to check this site
            site = self.sites[site_id]
            current_time = time.time()
            
            if current_time - site['last_check'] >= site['check_interval']:
                results[site_id] = self.check_site(site_id)
        
        return results
    
    def run_monitoring_cycle(self, callback: Optional[Callable[[str, Dict[str, List[Dict[str, Any]]]], None]] = None):
        """
        Run a single monitoring cycle, checking all sites that are due for checking.
        
        Args:
            callback (Callable, optional): Callback function to call with results for each site
        """
        results = self.check_all_sites()
        
        # Call callback with results if provided
        if callback:
            for site_id, site_results in results.items():
                callback(site_id, site_results)
        
        return results