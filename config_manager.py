"""
Configuration management for the simplified monitoring system.

This module provides YAML-based configuration with sensible defaults,
replacing the complex configuration systems with operational flexibility.
"""

import os
import yaml
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class ConfigManager:
    """
    Simple configuration manager for operational flexibility.
    
    Loads configuration from YAML files with environment variable overrides
    and provides sensible defaults for all settings.
    """
    
    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize configuration manager.
        
        Args:
            config_path (str): Path to YAML configuration file
        """
        self.config_path = config_path
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """
        Load configuration from file with fallback to defaults.
        
        Returns:
            Dict[str, Any]: Configuration dictionary
        """
        # Default configuration
        default_config = {
            'server': {
                'host': '0.0.0.0',
                'port': 8000,
                'debug': False,
                'title': 'Monitor.io Simplified API',
                'version': '1.0.0'
            },
            'monitoring': {
                'request_timeout': 30,
                'user_agent': 'Monitor.io/1.0 (Website Change Detection Bot)'
            },
            'database': {
                'path': 'monitor.db'
            },
            'logging': {
                'level': 'INFO',
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                'file': None
            }
        }
        
        # Try to load from file
        if Path(self.config_path).exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    file_config = yaml.safe_load(f) or {}
                
                # Merge with defaults
                config = self._deep_merge(default_config, file_config)
                logger.info(f"Loaded configuration from {self.config_path}")
                
            except Exception as e:
                logger.warning(f"Failed to load config from {self.config_path}: {str(e)}")
                logger.info("Using default configuration")
                config = default_config
        else:
            logger.info(f"Config file {self.config_path} not found, using defaults")
            config = default_config
        
        return config
    
    def _deep_merge(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """
        Deep merge two dictionaries.
        
        Args:
            base (Dict[str, Any]): Base dictionary
            override (Dict[str, Any]): Override dictionary
            
        Returns:
            Dict[str, Any]: Merged dictionary
        """
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def get(self, section: str, key: str = None, default: Any = None) -> Any:
        """
        Get configuration value.
        
        Args:
            section (str): Configuration section
            key (str, optional): Configuration key within section
            default (Any, optional): Default value if not found
            
        Returns:
            Any: Configuration value
        """
        if key is None:
            return self.config.get(section, default)
        
        section_config = self.config.get(section, {})
        return section_config.get(key, default)
    
    def get_server_config(self) -> Dict[str, Any]:
        """Get server configuration for FastAPI."""
        return self.config['server']
    
    def get_monitoring_config(self) -> Dict[str, Any]:
        """Get monitoring configuration."""
        return self.config['monitoring']
    
    def get_database_config(self) -> Dict[str, Any]:
        """Get database configuration."""
        return self.config['database']
    
    def get_logging_config(self) -> Dict[str, Any]:
        """Get logging configuration."""
        return self.config['logging']
    
    def get_predefined_websites(self) -> List[Dict[str, Any]]:
        """
        Get list of predefined websites from configuration.
        
        Returns:
            List[Dict[str, Any]]: List of predefined website configurations
        """
        return self.config.get('predefined_websites', [])
    
    def get_website_config(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Get website configuration by URL.
        
        Args:
            url (str): Website URL to lookup
            
        Returns:
            Optional[Dict[str, Any]]: Website configuration if found, None otherwise
        """
        predefined_websites = self.get_predefined_websites()
        
        for website in predefined_websites:
            if website.get('url') == url:
                return website
        
        return None