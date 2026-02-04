import os
import time
import logging
from typing import Dict, Any, Optional

from playwright.sync_api import sync_playwright
import playwright._impl._errors

from .base import BaseFetcher
from .exceptions import PageUnloadable, Non200ErrorCodeReceived, EmptyReply, ScreenshotUnavailable, JavascriptExecutionFailed

logger = logging.getLogger(__name__)

class PlaywrightFetcher(BaseFetcher):
    """
    Content fetcher that uses Playwright for JavaScript rendering.
    Suitable for dynamic websites that require JavaScript execution.
    """
    
    def __init__(self, browser_type='chromium'):
        super().__init__()
        self.browser_type = browser_type
        self.page = None
        self.browser = None
        self.context = None
        
        # Custom JavaScript to execute after page load
        self.js_execute_code = None
        
        # Time to wait after page load before extracting content (in seconds)
        self.render_extract_delay = int(os.getenv("WEBDRIVER_DELAY_BEFORE_CONTENT_READY", 5))
    
    def set_js_execute_code(self, code: str):
        """
        Set custom JavaScript code to execute after page load.
        
        Args:
            code (str): JavaScript code to execute
        """
        self.js_execute_code = code
    
    def set_render_extract_delay(self, delay: int):
        """
        Set the delay between page load and content extraction.
        
        Args:
            delay (int): Delay in seconds
        """
        self.render_extract_delay = delay
    
    def fetch(self, url: str, timeout: int = 30, request_headers: Optional[Dict[str, str]] = None, 
              ignore_status_codes: bool = False, wait_for_selector: Optional[str] = None,
              handle_dynamic_content: bool = False) -> bool:
        """
        Fetch content from the specified URL using Playwright.
        
        Args:
            url (str): The URL to fetch content from
            timeout (int): Timeout in seconds
            request_headers (dict, optional): Headers to include in the request
            ignore_status_codes (bool, optional): Whether to ignore non-200 status codes
            wait_for_selector (str, optional): CSS selector to wait for before considering page loaded
            handle_dynamic_content (bool, optional): Whether to handle infinite scroll or load more buttons
            
        Returns:
            bool: True if fetch was successful, False otherwise
        """
        if request_headers is None:
            request_headers = {}
        
        try:
            with sync_playwright() as p:
                browser_type = getattr(p, self.browser_type)
                self.browser = browser_type.launch()
                
                # Create a new browser context
                self.context = self.browser.new_context(
                    bypass_csp=True,  # Enable JavaScript execution on sites with CSP
                    extra_http_headers=request_headers,
                    ignore_https_errors=True,
                    user_agent=request_headers.get('User-Agent', None)
                )
                
                # Create a new page
                self.page = self.context.new_page()
                
                # Navigate to the URL
                response = self.page.goto(url, timeout=timeout * 1000, wait_until='networkidle')
                
                if response is None:
                    self.error = "Failed to get response from page"
                    raise EmptyReply(url=url, status_code=None)
                
                self.status_code = response.status
                self.headers = response.headers
                
                # Handle non-200 status codes
                if self.status_code != 200 and not ignore_status_codes:
                    self.error = f"Received status code {self.status_code}"
                    self.screenshot = self.page.screenshot(type='jpeg', full_page=True, quality=70)
                    raise Non200ErrorCodeReceived(url=url, status_code=self.status_code)
                
                # Execute custom JavaScript if provided
                if self.js_execute_code:
                    try:
                        self.page.evaluate(self.js_execute_code)
                    except Exception as e:
                        logger.error(f"Error executing JavaScript: {str(e)}")
                        raise JavascriptExecutionFailed(url=url, status_code=self.status_code, message=str(e))
                
                # Wait for specific selector if provided
                if wait_for_selector:
                    try:
                        self.page.wait_for_selector(wait_for_selector, timeout=timeout * 1000)
                    except playwright._impl._errors.TimeoutError:
                        logger.warning(f"Timeout waiting for selector: {wait_for_selector}")
                
                # Handle dynamic content if requested
                if handle_dynamic_content:
                    self._handle_dynamic_content()
                
                # Wait additional time for rendering
                extra_wait = self.render_extract_delay
                self.page.wait_for_timeout(extra_wait * 1000)
                
                # Get the page content
                self.content = self.page.content()
                
                # Take a screenshot
                try:
                    self.screenshot = self.page.screenshot(type='jpeg', full_page=True, quality=70)
                except Exception as e:
                    logger.error(f"Error taking screenshot: {str(e)}")
                
                # Close browser
                self.context.close()
                self.browser.close()
                
                return True
                
        except Exception as e:
            self.error = str(e)
            logger.error(f"Error fetching {url}: {str(e)}")
            
            # Clean up resources
            if self.context:
                self.context.close()
            if self.browser:
                self.browser.close()
                
            raise PageUnloadable(url=url, status_code=self.status_code, message=str(e))
    
    def _handle_dynamic_content(self):
        """
        Handle dynamic content like infinite scroll or 'load more' buttons.
        """
        # Scroll to bottom a few times to trigger lazy loading
        for _ in range(3):
            # Scroll to bottom
            self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            # Wait for content to load
            self.page.wait_for_timeout(1000)
        
        # Try to find and click 'load more' buttons
        load_more_selectors = [
            'button:has-text("load more")', 
            'button:has-text("Load More")',
            'a:has-text("load more")',
            'a:has-text("Load More")',
            '.load-more',
            '#load-more',
            '[data-testid="load-more"]'
        ]
        
        for selector in load_more_selectors:
            try:
                if self.page.is_visible(selector):
                    self.page.click(selector)
                    # Wait for content to load
                    self.page.wait_for_timeout(2000)
            except:
                continue
    
    def get_content(self):
        """
        Get the fetched content.
        
        Returns:
            str: The fetched content
        """
        return self.content