"""
API data models for the simplified monitoring system.

This module defines the request and response models for the single
/monitor endpoint, optimized for n8n integration.
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, HttpUrl, Field, validator


class MultiSelectorConfig(BaseModel):
    """Configuration for multi-selector extraction."""
    main: str = Field(..., description="Main CSS selector for container elements")
    mappings: Dict[str, str] = Field(..., description="Field mappings for data extraction")

    class Config:
        schema_extra = {
            "example": {
                "main": "article.story-item",
                "mappings": {
                    "title": "h2.story-title",
                    "url": "@href",
                    "category": "span.story-category",
                    "date": "time",
                    "text": "text"
                }
            }
        }


class MonitorRequest(BaseModel):
    """
    Request model for the /monitor endpoint.
    
    Simplified structure requiring only URL - CSS selectors come from configuration.
    """
    url: HttpUrl = Field(..., description="Website URL to monitor (must be configured in config.yaml)")

    class Config:
        schema_extra = {
            "example": {
                "url": "https://www.cnbctv18.com/business/"
            }
        }


class ContentItem(BaseModel):
    """
    Represents a single extracted content item.
    
    Contains all relevant information about an extracted element.
    """
    index: int = Field(..., description="Element index in extraction order")
    text: str = Field(..., description="Extracted text content")
    html: Optional[str] = Field(None, description="HTML representation of the element")
    href: Optional[str] = Field(None, description="Link URL if element is a link")
    extracted_at: str = Field(..., description="ISO timestamp when item was extracted")
    data_attributes: Optional[Dict[str, str]] = Field(None, description="Any data-* attributes found")
    
    # Multi-selector fields (optional)
    title: Optional[str] = Field(None, description="Extracted title")
    url: Optional[str] = Field(None, description="Extracted URL")
    category: Optional[str] = Field(None, description="Extracted category")
    date: Optional[str] = Field(None, description="Extracted date")
    duration: Optional[str] = Field(None, description="Extracted duration")
    summary: Optional[str] = Field(None, description="Extracted summary")

    class Config:
        schema_extra = {
            "example": {
                "index": 0,
                "text": "Breaking News: Important Update",
                "html": "<h2><a href='/news/123'>Breaking News: Important Update</a></h2>",
                "href": "/news/123",
                "extracted_at": "2024-01-15T10:30:00.123456",
                "data_attributes": {"data-category": "breaking"}
            }
        }


class MonitorResponse(BaseModel):
    """
    Response model for the /monitor endpoint.
    
    Returns only newly added items with metadata for n8n processing.
    """
    url: str = Field(..., description="Monitored website URL")
    timestamp: str = Field(..., description="ISO timestamp of the monitoring check")
    new_items: List[ContentItem] = Field(..., description="Newly detected content items")
    total_items: int = Field(..., description="Total items currently on the website")
    changed: bool = Field(..., description="Whether any changes were detected")
    error: Optional[str] = Field(None, description="Error message if monitoring failed")

    class Config:
        schema_extra = {
            "example": {
                "url": "https://example.com/news",
                "timestamp": "2024-01-15T10:30:00.123456",
                "new_items": [
                    {
                        "index": 0,
                        "text": "Breaking News: Important Update",
                        "html": "<h2><a href='/news/123'>Breaking News: Important Update</a></h2>",
                        "href": "/news/123",
                        "extracted_at": "2024-01-15T10:30:00.123456"
                    }
                ],
                "total_items": 5,
                "changed": True
            }
        }


class ErrorResponse(BaseModel):
    """
    Standard error response model.
    
    Provides consistent error formatting for all failure cases.
    """
    error: str = Field(..., description="Error type or code")
    message: str = Field(..., description="Human-readable error message")
    timestamp: str = Field(..., description="ISO timestamp when error occurred")
    url: Optional[str] = Field(None, description="URL that caused the error, if applicable")

    class Config:
        schema_extra = {
            "example": {
                "error": "HTTP_ERROR",
                "message": "Failed to fetch website: Connection timeout",
                "timestamp": "2024-01-15T10:30:00.123456",
                "url": "https://example.com/news"
            }
        }


class HealthResponse(BaseModel):
    """
    Health check response model.
    
    Provides system status for monitoring and n8n workflow validation.
    """
    status: str = Field(..., description="System health status")
    timestamp: str = Field(..., description="ISO timestamp of health check")
    version: str = Field(..., description="System version")

    class Config:
        schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": "2024-01-15T10:30:00.123456",
                "version": "1.0.0"
            }
        }


class StatsResponse(BaseModel):
    """
    System statistics response model.
    
    Provides insight into system usage and database state.
    """
    total_websites: int = Field(..., description="Number of monitored websites")
    total_items: int = Field(..., description="Total content items across all websites")
    oldest_website: Optional[str] = Field(None, description="Timestamp of oldest monitored website")
    last_update: Optional[str] = Field(None, description="Timestamp of most recent update")
    database_path: str = Field(..., description="Path to database file")

    class Config:
        schema_extra = {
            "example": {
                "total_websites": 3,
                "total_items": 47,
                "oldest_website": "2024-01-10T08:00:00.000000",
                "last_update": "2024-01-15T10:30:00.123456",
                "database_path": "monitor.db"
            }
        }