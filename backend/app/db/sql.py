"""
Azure SQL Database Client
SQL database for structured data and analytics
"""

import logging
from typing import Optional, List, Dict, Any
import asyncio

logger = logging.getLogger(__name__)


class SQLClient:
    """
    Azure SQL Database Client untuk data terstruktur
    """
    
    def __init__(self, connection_string: str):
        """
        Initialize SQL Database Client
        
        Args:
            connection_string: SQL Database connection string
        """
        self.connection_string = connection_string
        
        try:
            import pyodbc
            self.connection = pyodbc.connect(connection_string)
            self.cursor = self.connection.cursor()
            logger.info("✅ SQL Database Client initialized")
        except Exception as e:
            logger.error(f"Failed to initialize SQL DB: {str(e)}")
            raise
    
    async def execute_query(
        self,
        query: str,
        parameters: Optional[List] = None
    ) -> List[Dict]:
        """
        Execute SQL query and return results
        
        Args:
            query: SQL query
            parameters: Query parameters
            
        Returns:
            List of result rows as dictionaries
        """
        try:
            logger.debug(f"Executing query: {query[:100]}...")
            
            results = await asyncio.to_thread(
                self._execute_query_sync,
                query,
                parameters
            )
            
            return results
            
        except Exception as e:
            logger.error(f"Query execution failed: {str(e)}")
            return []
    
    def _execute_query_sync(
        self,
        query: str,
        parameters: Optional[List] = None
    ) -> List[Dict]:
        """Execute query synchronously"""
        try:
            if parameters:
                self.cursor.execute(query, parameters)
            else:
                self.cursor.execute(query)
            
            columns = [description[0] for description in self.cursor.description]
            results = []
            for row in self.cursor.fetchall():
                results.append(dict(zip(columns, row)))
            
            return results
        except Exception as e:
            logger.error(f"Query failed: {str(e)}")
            return []
    
    async def execute_command(
        self,
        command: str,
        parameters: Optional[List] = None
    ) -> bool:
        """
        Execute SQL command (INSERT, UPDATE, DELETE)
        
        Args:
            command: SQL command
            parameters: Command parameters
            
        Returns:
            True if successful
        """
        try:
            logger.debug(f"Executing command: {command[:100]}...")
            
            success = await asyncio.to_thread(
                self._execute_command_sync,
                command,
                parameters
            )
            
            return success
            
        except Exception as e:
            logger.error(f"Command execution failed: {str(e)}")
            return False
    
    def _execute_command_sync(
        self,
        command: str,
        parameters: Optional[List] = None
    ) -> bool:
        """Execute command synchronously"""
        try:
            if parameters:
                self.cursor.execute(command, parameters)
            else:
                self.cursor.execute(command)
            
            self.connection.commit()
            return True
        except Exception as e:
            logger.error(f"Command failed: {str(e)}")
            self.connection.rollback()
            return False
    
    def close(self):
        """Close database connection"""
        try:
            self.cursor.close()
            self.connection.close()
            logger.info("SQL Database connection closed")
        except Exception as e:
            logger.error(f"Failed to close connection: {str(e)}")


# Singleton instance
_sql_client: Optional[SQLClient] = None


def get_sql_client(connection_string: str = None) -> SQLClient:
    """Get or create SQL Client"""
    global _sql_client
    
    if _sql_client is None:
        if not connection_string:
            from app.core.config import settings
            connection_string = settings.AZURE_SQL_CONNECTION_STRING
        
        _sql_client = SQLClient(connection_string)
    
    return _sql_client
