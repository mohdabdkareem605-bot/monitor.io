from typing import Dict, Any, List, Optional, Union
import logging
from bs4 import BeautifulSoup
from .base import BaseExtractor
from .css import CssSelectorExtractor

logger = logging.getLogger(__name__)

class MultiSelectorExtractor(BaseExtractor):
    """
    Extractor that uses multiple CSS selectors to extract structured data from HTML content.
    
    This extractor allows configuring multiple selectors for different parts of an article
    (e.g., title, URL, date, category) and extracts them into a structured format.
    """
    
    def __init__(self, main_selector: Optional[str] = None, selector_mappings: Optional[Dict[str, str]] = None):
        """
        Initialize the multi-selector extractor.
        
        Args:
            main_selector (str, optional): The main CSS selector for article elements
            selector_mappings (Dict[str, str], optional): Mapping of attribute names to CSS selectors
                                                        relative to the main selector
        """
        super().__init__()
        self.selector_mappings = selector_mappings or {}
        if main_selector:
            self.set_selector(main_selector, 'css')
    
    def set_selector_mappings(self, selector_mappings: Dict[str, str]):
        """
        Set the selector mappings for attribute extraction.
        
        Args:
            selector_mappings (Dict[str, str]): Mapping of attribute names to CSS selectors
                                              relative to the main selector
        """
        self.selector_mappings = selector_mappings
    
    def extract(self, content: str) -> List[Dict[str, Any]]:
        """
        Extract structured elements from HTML content using multiple CSS selectors.
        
        Args:
            content (str): HTML content to extract elements from
            
        Returns:
            List[Dict[str, Any]]: List of extracted elements with structured attributes
        """
        if not self.selector or not content:
            return []
        
        # If we have selector mappings, use attribute mapping extraction
        if self.selector_mappings:
            css_extractor = CssSelectorExtractor(self.selector)
            return css_extractor.extract_with_attribute_mapping(content, self.selector_mappings)
        
        # Otherwise, fall back to basic extraction
        css_extractor = CssSelectorExtractor(self.selector)
        return css_extractor.extract(content)
    
    def add_selector_mapping(self, attribute_name: str, selector: str):
        """
        Add a new selector mapping for an attribute.
        
        Args:
            attribute_name (str): Name of the attribute to extract
            selector (str): CSS selector relative to the main selector, or special
                          values like 'text', 'html', or '@attribute_name'
        """
        self.selector_mappings[attribute_name] = selector
    
    def remove_selector_mapping(self, attribute_name: str):
        """
        Remove a selector mapping for an attribute.
        
        Args:
            attribute_name (str): Name of the attribute to remove mapping for
        """
        if attribute_name in self.selector_mappings:
            del self.selector_mappings[attribute_name]
    
    def get_selector_mappings(self) -> Dict[str, str]:
        """
        Get the current selector mappings.
        
        Returns:
            Dict[str, str]: Current selector mappings
        """
        return self.selector_mappings