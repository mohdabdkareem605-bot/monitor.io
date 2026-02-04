"""
Simplified database operations for the monitoring system.

This module provides all database functionality through a single table design,
replacing the complex 5-table structure with a streamlined approach focused
on storing only current state.
"""

import json
import sqlite3
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class MonitoringDatabase:
    """
    Simplified database manager for website monitoring.
    
    Uses a single 'websites' table to store current state only,
    implementing the "replace-not-extend" pattern for content.
    """
    
    def __init__(self, db_path: str = "monitor.db"):
        """
        Initialize database connection and create table if needed.
        
        Args:
            db_path (str): Path to SQLite database file
        """
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Create the enhanced database schema with element-level fingerprint support."""
        # Create directory if it doesn't exist
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS websites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT UNIQUE NOT NULL,
                    css_selector TEXT NOT NULL,
                    content TEXT,  -- JSON stored as text
                    fingerprint TEXT,  -- Legacy page-level fingerprint for compatibility
                    element_fingerprints TEXT,  -- NEW: Element-level fingerprints JSON
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Add element_fingerprints column to existing tables (migration)
            try:
                conn.execute("ALTER TABLE websites ADD COLUMN element_fingerprints TEXT")
                logger.info("Added element_fingerprints column for enhanced detection")
            except sqlite3.OperationalError:
                # Column already exists
                pass
            
            # Create index for faster URL lookups
            conn.execute("CREATE INDEX IF NOT EXISTS idx_url ON websites(url)")
            conn.commit()
        
        logger.info(f"Enhanced database initialized at {self.db_path}")
    
    def get_website(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Get website data by URL with element-level fingerprint support.
        
        Args:
            url (str): Website URL to lookup
            
        Returns:
            Optional[Dict[str, Any]]: Website data or None if not found
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM websites WHERE url = ?", (url,)
            )
            row = cursor.fetchone()
            
            if row:
                data = dict(row)
                # Parse JSON content
                if data['content']:
                    try:
                        data['content'] = json.loads(data['content'])
                    except json.JSONDecodeError:
                        data['content'] = []
                else:
                    data['content'] = []
                
                # Parse element-level fingerprints
                if data.get('element_fingerprints'):
                    try:
                        data['element_fingerprints'] = json.loads(data['element_fingerprints'])
                    except json.JSONDecodeError:
                        data['element_fingerprints'] = {}
                else:
                    data['element_fingerprints'] = {}
                
                return data
            return None
    
    def upsert_website(self, url: str, css_selector: str, 
                      content: List[Dict[str, Any]], fingerprint: str, 
                      element_fingerprints: Optional[Dict[str, Dict[str, Any]]] = None) -> int:
        """
        Insert or update website data with element-level fingerprint support.
        
        Args:
            url (str): Website URL
            css_selector (str): CSS selector for content extraction
            content (List[Dict[str, Any]]): Current extracted content
            fingerprint (str): Legacy fingerprint hash for compatibility
            element_fingerprints (Optional[Dict[str, Dict[str, Any]]]): Element-level fingerprints
            
        Returns:
            int: Website ID
        """
        content_json = json.dumps(content, default=str, sort_keys=True)
        element_fingerprints_json = json.dumps(element_fingerprints or {}, default=str, sort_keys=True)
        now = datetime.utcnow().isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            # Try to update existing record
            cursor = conn.execute("""
                UPDATE websites 
                SET css_selector = ?, content = ?, fingerprint = ?, element_fingerprints = ?, updated_at = ?
                WHERE url = ?
            """, (css_selector, content_json, fingerprint, element_fingerprints_json, now, url))
            
            if cursor.rowcount == 0:
                # Insert new record
                cursor = conn.execute("""
                    INSERT INTO websites (url, css_selector, content, fingerprint, element_fingerprints, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (url, css_selector, content_json, fingerprint, element_fingerprints_json, now, now))
                website_id = cursor.lastrowid
            else:
                # Get ID of updated record
                cursor = conn.execute("SELECT id FROM websites WHERE url = ?", (url,))
                website_id = cursor.fetchone()[0]
            
            conn.commit()
            return website_id
    
    def list_websites(self) -> List[Dict[str, Any]]:
        """
        List all monitored websites with basic information.
        
        Returns:
            List[Dict[str, Any]]: List of website summaries
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT id, url, css_selector, 
                       CASE WHEN content IS NOT NULL THEN json_array_length(content) ELSE 0 END as item_count,
                       created_at, updated_at
                FROM websites
                ORDER BY updated_at DESC
            """)
            
            return [dict(row) for row in cursor.fetchall()]
    
    def delete_website(self, url: str) -> bool:
        """
        Delete a website from monitoring.
        
        Args:
            url (str): Website URL to delete
            
        Returns:
            bool: True if deleted, False if not found
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("DELETE FROM websites WHERE url = ?", (url,))
            conn.commit()
            return cursor.rowcount > 0
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get simple database statistics.
        
        Returns:
            Dict[str, Any]: Basic statistics about the database
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as total_websites,
                    SUM(CASE WHEN content IS NOT NULL THEN json_array_length(content) ELSE 0 END) as total_items,
                    MIN(created_at) as oldest_website,
                    MAX(updated_at) as last_update
                FROM websites
            """)
            row = cursor.fetchone()
            
            return {
                'total_websites': row[0] or 0,
                'total_items': row[1] or 0,
                'oldest_website': row[2],
                'last_update': row[3],
                'database_path': self.db_path
            }
    
    def close(self):
        """Close database connections (SQLite handles this automatically)."""
        pass