class ContentFetcherException(Exception):
    """Base exception for all content fetcher exceptions."""
    def __init__(self, url=None, status_code=None, message=None):
        self.url = url
        self.status_code = status_code
        self.message = message
        super().__init__(self.message)

class PageUnloadable(ContentFetcherException):
    """Exception raised when a page cannot be loaded."""
    pass

class Non200ErrorCodeReceived(ContentFetcherException):
    """Exception raised when a non-200 status code is received."""
    pass

class EmptyReply(ContentFetcherException):
    """Exception raised when an empty reply is received."""
    pass

class ScreenshotUnavailable(ContentFetcherException):
    """Exception raised when a screenshot is requested but not available."""
    pass

class JavascriptExecutionFailed(ContentFetcherException):
    """Exception raised when JavaScript execution fails."""
    pass

class ElementNotFound(ContentFetcherException):
    """Exception raised when an element is not found on the page."""
    pass