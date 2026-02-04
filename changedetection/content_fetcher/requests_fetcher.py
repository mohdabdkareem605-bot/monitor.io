import requests
import logging
from .base import BaseFetcher
from .exceptions import PageUnloadable, Non200ErrorCodeReceived, EmptyReply

logger = logging.getLogger(__name__)

class RequestsFetcher(BaseFetcher):
    """
    Content fetcher that uses the requests library for HTTP requests.
    Suitable for simple websites that don't require JavaScript rendering.
    """
    
    def __init__(self):
        super().__init__()
    
    def fetch(self, url, timeout, request_headers=None, ignore_status_codes=False):
        """
        Fetch content from the specified URL using requests.
        
        Args:
            url (str): The URL to fetch content from
            timeout (int): Timeout in seconds
            request_headers (dict, optional): Headers to include in the request
            ignore_status_codes (bool, optional): Whether to ignore non-200 status codes
            
        Returns:
            bool: True if fetch was successful, False otherwise
        """
        if request_headers is None:
            request_headers = {}
        
        # Set up proxies if available
        proxies = {}
        if self.system_http_proxy:
            proxies['http'] = self.system_http_proxy
        if self.system_https_proxy:
            proxies['https'] = self.system_https_proxy
        
        try:
            response = requests.get(
                url,
                headers=request_headers,
                timeout=timeout,
                verify=True,  # Verify SSL certificates
                proxies=proxies if proxies else None
            )
            
            self.status_code = response.status_code
            self.headers = response.headers
            
            # Handle non-200 status codes
            if response.status_code != 200 and not ignore_status_codes:
                self.error = f"Received status code {response.status_code}"
                raise Non200ErrorCodeReceived(url=url, status_code=response.status_code)
            
            # Check if response is empty
            if len(response.text.strip()) == 0:
                self.error = "Received empty response"
                raise EmptyReply(url=url, status_code=response.status_code)
            
            self.content = response.text
            return True
            
        except requests.RequestException as e:
            self.error = str(e)
            logger.error(f"Error fetching {url}: {str(e)}")
            raise PageUnloadable(url=url, status_code=None, message=str(e))
    
    def get_content(self):
        """
        Get the fetched content.
        
        Returns:
            str: The fetched content
        """
        return self.content