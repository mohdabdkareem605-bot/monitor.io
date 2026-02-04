import os
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)

class BaseFetcher(ABC):
    """
    Base class for all content fetchers.
    Provides common functionality and defines the interface that all fetchers must implement.
    """
    
    def __init__(self):
        self.content = None
        self.status_code = None
        self.headers = {}
        self.error = None
        self.screenshot = None
        self.xpath_data = None
        
        # System proxy settings
        self.system_http_proxy = os.getenv('HTTP_PROXY')
        self.system_https_proxy = os.getenv('HTTPS_PROXY')
        
        # Time to wait after page load before extracting content
        self.render_extract_delay = 0
    
    @abstractmethod
    def fetch(self, url, timeout, request_headers=None, ignore_status_codes=False):
        """
        Fetch content from the specified URL.
        
        Args:
            url (str): The URL to fetch content from
            timeout (int): Timeout in seconds
            request_headers (dict, optional): Headers to include in the request
            ignore_status_codes (bool, optional): Whether to ignore non-200 status codes
            
        Returns:
            bool: True if fetch was successful, False otherwise
        """
        pass
    
    @abstractmethod
    def get_content(self):
        """
        Get the fetched content.
        
        Returns:
            str: The fetched content
        """
        return self.content
    
    def get_error(self):
        """
        Get the error message if fetch failed.
        
        Returns:
            str: The error message
        """
        return self.error
    
    def get_status_code(self):
        """
        Get the HTTP status code of the response.
        
        Returns:
            int: The HTTP status code
        """
        return self.status_code
    
    def get_headers(self):
        """
        Get all response headers.
        
        Returns:
            dict: The response headers
        """
        return {k.lower(): v for k, v in self.headers.items()}
    
    def get_screenshot(self):
        """
        Get the screenshot of the page (if available).
        
        Returns:
            bytes: The screenshot as bytes
        """
        return self.screenshot
    
    def get_xpath_data(self):
        """
        Get the XPath data extracted from the page (if available).
        
        Returns:
            dict: The XPath data
        """
        return self.xpath_data