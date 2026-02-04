from typing import Dict, Any, List, Optional
import logging
from bs4 import BeautifulSoup
from .base import BaseExtractor

logger = logging.getLogger(__name__)

class CssSelectorExtractor(BaseExtractor):
    """
    Extractor that uses CSS selectors to extract elements from HTML content.
    
    CSS selectors provide a powerful way to target specific elements in HTML documents,
    making them ideal for extracting structured data from news websites.
    """
    
    def __init__(self, selector: Optional[str] = None):
        super().__init__()
        if selector:
            self.set_selector(selector, 'css')
    
    def extract(self, content: str) -> List[Dict[str, Any]]:
        """
        Extract elements from HTML content using CSS selectors.
        
        Args:
            content (str): HTML content to extract elements from
            
        Returns:
            List[Dict[str, Any]]: List of extracted elements
        """
        if not self.selector or not content:
            return []
        
        try:
            # Parse HTML content
            soup = BeautifulSoup(content, 'html.parser')
            
            # Apply CSS selector
            matches = soup.select(self.selector)
            
            result = []
            for match in matches:
                # Extract text and attributes
                element_data = {
                    'text': match.get_text(strip=True)
                }
                
                # Add all attributes
                for attr_name, attr_value in match.attrs.items():
                    element_data[attr_name] = attr_value
                
                result.append(element_data)
            
            return result
            
        except Exception as e:
            logger.error(f"Error extracting elements with CSS selector '{self.selector}': {str(e)}")
            return []
    
    def extract_with_attribute_mapping(self, content: str, attribute_mapping: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        Extract elements with attribute mapping for more granular extraction.
        
        Args:
            content (str): HTML content to extract elements from
            attribute_mapping (Dict[str, str]): Dictionary mapping attribute names to CSS selectors
                                               relative to the main selector
            
        Returns:
            List[Dict[str, Any]]: List of extracted elements with mapped attributes
        """
        if not self.selector or not content or not attribute_mapping:
            return []
        
        try:
            # Parse HTML content
            soup = BeautifulSoup(content, 'html.parser')
            
            # Apply main CSS selector
            parent_matches = soup.select(self.selector)
            
            result = []
            for parent_match in parent_matches:
                element_data = {}
                
                # Extract data using attribute mapping
                for attr_name, selector in attribute_mapping.items():
                    # Handle special case for text content
                    if selector == 'text':
                        element_data[attr_name] = parent_match.get_text(strip=True)
                    # Handle special case for HTML content
                    elif selector == 'html':
                        element_data[attr_name] = str(parent_match)
                    # Handle special case for attribute access
                    elif selector.startswith('@'):
                        attr = selector[1:]
                        # First check if the attribute exists directly on the parent element
                        if attr in parent_match.attrs:
                            element_data[attr_name] = parent_match.attrs[attr]
                        # If not found and it's href, try to find it in child <a> tags
                        elif attr == 'href':
                            # First, check if the parent element itself is an <a> tag with href
                            if parent_match.name == 'a' and 'href' in parent_match.attrs:
                                element_data[attr_name] = parent_match['href']
                            else:
                                # Look for <a> tags within the parent element
                                a_tags = parent_match.find_all('a')
                                
                                # First, try to find the main article link (usually contains the title)
                                for a_tag in a_tags:
                                    # Skip category links (usually has a span with class story-cat)
                                    if a_tag.find('span', class_='story-cat'):
                                        continue
                                    # Check if this <a> tag contains the title element
                                    if a_tag.find('h2', class_='story-title'):
                                        if 'href' in a_tag.attrs:
                                            element_data[attr_name] = a_tag['href']
                                            break
                                
                                # If we still don't have a URL, try any <a> tag that's not a category link
                                if attr_name not in element_data:
                                    for a_tag in a_tags:
                                        if not a_tag.find('span', class_='story-cat') and 'href' in a_tag.attrs:
                                            element_data[attr_name] = a_tag['href']
                                            break
                    # Handle nested selector
                    else:
                        nested_matches = parent_match.select(selector)
                        if nested_matches:
                            # If multiple values match, join their text
                            if len(nested_matches) > 1:
                                values = [match.get_text(strip=True) for match in nested_matches]
                                element_data[attr_name] = ' '.join(values)
                            else:
                                element_data[attr_name] = nested_matches[0].get_text(strip=True)
                
                if element_data:
                    result.append(element_data)
            
            return result
            
        except Exception as e:
            logger.error(f"Error extracting elements with attribute mapping: {str(e)}")
            return []