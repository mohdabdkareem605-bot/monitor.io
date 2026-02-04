"""
Simplified API implementation with single /monitor endpoint.

This module replaces the complex multi-endpoint API with a single,
focused endpoint optimized for n8n integration and immediate responses.
"""

import logging
from datetime import datetime
from fastapi import HTTPException, status

from api_models import (
    MonitorRequest, MonitorResponse, ErrorResponse, 
    HealthResponse, StatsResponse, ContentItem
)
from simple_monitor import SimpleMonitor
from database import MonitoringDatabase
from config_manager import ConfigManager

logger = logging.getLogger(__name__)


class SimpleAPI:
    """
    Simplified API handler that manages the single /monitor endpoint.
    
    Replaces the complex multi-endpoint system with immediate processing
    and direct responses suitable for n8n workflows.
    """
    
    def __init__(self, db: MonitoringDatabase, monitor: SimpleMonitor, config_manager: ConfigManager):
        """
        Initialize the API handler.
        
        Args:
            db (MonitoringDatabase): Database instance
            monitor (SimpleMonitor): Monitor instance
            config_manager (ConfigManager): Configuration manager instance
        """
        self.db = db
        self.monitor = monitor
        self.config_manager = config_manager
        self.version = "1.0.0"
    
    async def handle_monitor_request(self, request: MonitorRequest) -> MonitorResponse:
        """
        Handle the primary /monitor endpoint request.
        
        This is the single endpoint that replaces all complex monitoring operations.
        Returns immediate results without background job processing.
        
        Args:
            request (MonitorRequest): Monitor request with URL and CSS selector
            
        Returns:
            MonitorResponse: Monitoring results with new items only
            
        Raises:
            HTTPException: On validation or processing errors
        """
        try:
            url = str(request.url)
            
            # Lookup website configuration
            website_config = self.config_manager.get_website_config(url)
            if not website_config:
                logger.error(f"Website not configured: {url}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=ErrorResponse(
                        error="WEBSITE_NOT_CONFIGURED",
                        message=f"Website URL '{url}' is not configured in config.yaml",
                        timestamp=datetime.utcnow().isoformat(),
                        url=url
                    ).dict()
                )
            
            css_selector = website_config['css_selector']
            multi_selector_config = website_config.get('multi_selector')
            
            logger.info(f"Processing monitor request: {url} with selector '{css_selector}'")
            
            # Perform monitoring check (immediate processing)
            result = self.monitor.monitor_website(url, css_selector, multi_selector_config)
            
            # Handle errors from monitoring
            if 'error' in result:
                logger.error(f"Monitor error for {url}: {result['error']}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=ErrorResponse(
                        error="MONITORING_ERROR",
                        message=result['error'],
                        timestamp=datetime.utcnow().isoformat(),
                        url=url
                    ).dict()
                )
            
            # Convert result to API response format
            new_items = []
            for item in result['new_items']:
                try:
                    # For multi-selector items, combine all fields into text if needed
                    text_content = item.get('text', item.get('title', ''))
                    if not text_content:
                        # Fallback to any available text field
                        text_content = str({k: v for k, v in item.items() if k not in ['index', 'html', 'extracted_at']})
                    
                    content_item = ContentItem(
                        index=item['index'],
                        text=text_content,
                        html=item.get('html'),
                        href=item.get('href') or item.get('url'),
                        extracted_at=item['extracted_at'],
                        data_attributes=item.get('data_attributes'),
                        # Multi-selector fields
                        title=item.get('title'),
                        url=item.get('url'),
                        category=item.get('category'),
                        date=item.get('date'),
                        duration=item.get('duration'),
                        summary=item.get('summary')
                    )
                    new_items.append(content_item)
                except Exception as e:
                    logger.warning(f"Failed to convert item to ContentItem: {str(e)}, item: {item}")
                    continue
            
            response = MonitorResponse(
                url=result['url'],
                timestamp=result['timestamp'],
                new_items=new_items,
                total_items=result['total_items'],
                changed=result['changed']
            )
            
            logger.info(f"Monitor response: {len(new_items)} new items from {url}")
            return response
            
        except HTTPException:
            raise
        except Exception as e:
            error_msg = f"Unexpected error processing request: {str(e)}"
            logger.error(error_msg)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=ErrorResponse(
                    error="INTERNAL_ERROR",
                    message=error_msg,
                    timestamp=datetime.utcnow().isoformat(),
                    url=str(request.url) if request else None
                ).dict()
            )
    
    async def handle_health_check(self) -> HealthResponse:
        """
        Handle health check requests.
        
        Provides simple health status for monitoring and n8n workflow validation.
        
        Returns:
            HealthResponse: System health status
        """
        return HealthResponse(
            status="healthy",
            timestamp=datetime.utcnow().isoformat(),
            version=self.version
        )
    
    async def handle_stats_request(self) -> StatsResponse:
        """
        Handle statistics requests.
        
        Provides insight into system usage and database state.
        
        Returns:
            StatsResponse: System statistics
        """
        try:
            stats = self.db.get_stats()
            
            return StatsResponse(
                total_websites=stats['total_websites'],
                total_items=stats['total_items'],
                oldest_website=stats['oldest_website'],
                last_update=stats['last_update'],
                database_path=stats['database_path']
            )
            
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=ErrorResponse(
                    error="STATS_ERROR",
                    message="Failed to retrieve system statistics",
                    timestamp=datetime.utcnow().isoformat()
                ).dict()
            )
    
    def close(self):
        """Clean up resources."""
        if hasattr(self, 'monitor'):
            self.monitor.close()