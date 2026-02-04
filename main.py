"""
Simplified monitoring system startup script.

This module provides the FastAPI server that replaces the complex
multi-service architecture with a single, focused application.
"""

import logging
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from config_manager import ConfigManager
from database import MonitoringDatabase
from simple_monitor import SimpleMonitor
from simple_api import SimpleAPI
from api_models import (
    MonitorRequest, MonitorResponse, HealthResponse, 
    StatsResponse, ErrorResponse
)

# Global variables for dependency injection
config_manager = None
db = None
monitor = None
api_handler = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown."""
    global config_manager, db, monitor, api_handler
    
    # Startup
    try:
        # Initialize configuration
        config_manager = ConfigManager()
        
        # Setup logging
        logging_config = config_manager.get_logging_config()
        logging.basicConfig(
            level=getattr(logging, logging_config['level']),
            format=logging_config['format'],
            filename=logging_config.get('file')
        )
        
        logger = logging.getLogger(__name__)
        logger.info("Starting Monitor.io Simplified API...")
        
        # Initialize database
        db_config = config_manager.get_database_config()
        db = MonitoringDatabase(db_config['path'])
        
        # Initialize monitor
        monitoring_config = config_manager.get_monitoring_config()
        monitor = SimpleMonitor(db, monitoring_config['request_timeout'])
        
        # Initialize API handler
        api_handler = SimpleAPI(db, monitor, config_manager)
        
        logger.info("All services initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to start services: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Monitor.io API...")
    try:
        if api_handler:
            api_handler.close()
        if monitor:
            monitor.close()
        if db:
            db.close()
        logger.info("All services stopped successfully")
    except Exception as e:
        logger.error(f"Error during shutdown: {str(e)}")


# Create FastAPI application
def create_app():
    global config_manager
    
    # Load config for app creation
    config_manager = ConfigManager()
    server_config = config_manager.get_server_config()
    
    app = FastAPI(
        title=server_config['title'],
        description="Simplified website monitoring API optimized for n8n integration",
        version=server_config['version'],
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    return app


app = create_app()


# API Endpoints

@app.post("/monitor", response_model=MonitorResponse, tags=["Monitoring"])
async def monitor_website(request: MonitorRequest):
    """
    Monitor a website for changes and return newly added items.
    
    This is the single endpoint that replaces all complex monitoring operations.
    Returns immediate results without background job processing.
    """
    global api_handler
    return await api_handler.handle_monitor_request(request)


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Simple health check endpoint for monitoring and n8n validation."""
    global api_handler
    return await api_handler.handle_health_check()


@app.get("/stats", response_model=StatsResponse, tags=["System"])
async def get_stats():
    """Get system statistics and database information."""
    global api_handler
    return await api_handler.handle_stats_request()


def main():
    """Entry point for development server."""
    import uvicorn
    
    config_manager = ConfigManager()
    server_config = config_manager.get_server_config()
    
    uvicorn.run(
        "main:app",
        host=server_config['host'],
        port=server_config['port'],
        reload=server_config['debug'],
        log_level="info"
    )


if __name__ == "__main__":
    main()