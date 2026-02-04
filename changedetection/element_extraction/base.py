from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional

class BaseExtractor(ABC):
    """
    Base class for all element extractors.
    
    This abstract class defines the interface that all element extractors must implement,
    providing a consistent way to extract elements from different content types.
    """
    
    def __init__(self):
        self.selector = None
        self.selector_type = None
    
    def set_selector(self, selector: str, selector_type: str):
        """
        Set the selector and selector type for extraction.
        
        Args:
            selector (str): The selector string (CSS, XPath, JSONPath, etc.)
            selector_type (str): Type of selector ('css', 'xpath', 'jsonpath', etc.)
        """
        self.selector = selector
        self.selector_type = selector_type
    
    @abstractmethod
    def extract(self, content: str) -> List[Dict[str, Any]]:
        """
        Extract elements from content using the configured selector.
        
        Args:
            content (str): Content to extract elements from
            
        Returns:
            List[Dict[str, Any]]: List of extracted elements
        """
        pass
    
    def get_selector(self) -> Optional[str]:
        """
        Get the current selector.
        
        Returns:
            Optional[str]: The current selector or None if not set
        """
        return self.selector
    
    def get_selector_type(self) -> Optional[str]:
        """
        Get the current selector type.
        
        Returns:
            Optional[str]: The current selector type or None if not set
        """
        return self.selector_type