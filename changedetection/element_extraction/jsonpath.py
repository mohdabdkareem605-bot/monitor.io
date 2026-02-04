from typing import Dict, Any, List, Optional
import logging
import json
from jsonpath_ng import parse
from .base import BaseExtractor

logger = logging.getLogger(__name__)

class JsonPathExtractor(BaseExtractor):
    """
    Extractor that uses JSONPath expressions to extract elements from JSON content.
    
    JSONPath provides a way to extract data from JSON structures, similar to how
    XPath works for XML documents.
    """
    
    def __init__(self, selector: Optional[str] = None):
        super().__init__()
        if selector:
            self.set_selector(selector, 'jsonpath')
    
    def extract(self, content: str) -> List[Dict[str, Any]]:
        """
        Extract elements from JSON content using JSONPath expressions.
        
        Args:
            content (str): JSON content to extract elements from
            
        Returns:
            List[Dict[str, Any]]: List of extracted elements
        """
        if not self.selector or not content:
            return []
        
        try:
            # Parse JSON content
            json_data = json.loads(content)
            
            # Parse and apply JSONPath expression
            jsonpath_expr = parse(self.selector)
            matches = jsonpath_expr.find(json_data)
            
            result = []
            for match in matches:
                # If the match is a dictionary, use it directly
                if isinstance(match.value, dict):
                    result.append(match.value)
                # If the match is a list, add each item
                elif isinstance(match.value, list):
                    for item in match.value:
                        if isinstance(item, dict):
                            result.append(item)
                        else:
                            result.append({'value': item})
                # For primitive values, create a simple dictionary
                else:
                    result.append({'value': match.value})
            
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON content: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error extracting elements with JSONPath '{self.selector}': {str(e)}")
            return []
    
    def extract_with_nested_paths(self, content: str, nested_paths: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        Extract elements with nested JSONPath expressions for more granular extraction.
        
        Args:
            content (str): JSON content to extract elements from
            nested_paths (Dict[str, str]): Dictionary mapping attribute names to JSONPath expressions
            
        Returns:
            List[Dict[str, Any]]: List of extracted elements with their attributes
        """
        if not self.selector or not content or not nested_paths:
            return []
        
        try:
            # Parse JSON content
            json_data = json.loads(content)
            
            # Parse and apply parent JSONPath expression
            jsonpath_expr = parse(self.selector)
            parent_matches = jsonpath_expr.find(json_data)
            
            result = []
            for parent_match in parent_matches:
                if not isinstance(parent_match.value, dict):
                    continue
                    
                element_data = {}
                
                # Extract data using nested JSONPath expressions
                for attr_name, nested_path in nested_paths.items():
                    # Apply nested JSONPath relative to parent
                    nested_expr = parse(nested_path)
                    nested_matches = nested_expr.find(parent_match.value)
                    
                    if nested_matches:
                        # If multiple values match, join them if they're strings
                        if len(nested_matches) > 1:
                            values = [match.value for match in nested_matches]
                            if all(isinstance(v, str) for v in values):
                                element_data[attr_name] = ' '.join(values)
                            else:
                                element_data[attr_name] = values
                        else:
                            element_data[attr_name] = nested_matches[0].value
                
                if element_data:
                    result.append(element_data)
            
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON content: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error extracting elements with nested paths: {str(e)}")
            return []