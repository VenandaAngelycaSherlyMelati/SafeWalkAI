"""
Azure Cosmos DB Client
NoSQL database for storing documents and telemetry
"""

import logging
from typing import Optional, List, Dict, Any
import asyncio

logger = logging.getLogger(__name__)


class CosmosClient:
    """
    Azure Cosmos DB Client untuk menyimpan dokumen user dan journey
    """
    
    def __init__(
        self,
        connection_string: str,
        database_name: str = "safewalk_db"
    ):
        """
        Initialize Cosmos DB Client
        
        Args:
            connection_string: Cosmos DB connection string
            database_name: Database name
        """
        self.connection_string = connection_string
        self.database_name = database_name
        
        try:
            from azure.cosmos import CosmosClient as AzureCosmosClient
            
            self.client = AzureCosmosClient.from_connection_string(connection_string)
            self.database = self.client.get_database_client(database_name)
            
            logger.info(f"✅ Cosmos DB Client initialized: {database_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Cosmos DB: {str(e)}")
            raise
    
    async def save_document(
        self,
        container_name: str,
        document: Dict[str, Any]
    ) -> bool:
        """
        Save document to Cosmos DB
        
        Args:
            container_name: Container name
            document: Document to save
            
        Returns:
            True if saved successfully
        """
        try:
            logger.debug(f"Saving document to {container_name}")
            
            success = await asyncio.to_thread(
                self._save_document_sync,
                container_name,
                document
            )
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to save document: {str(e)}")
            return False
    
    def _save_document_sync(
        self,
        container_name: str,
        document: Dict[str, Any]
    ) -> bool:
        """
        Synchronous document saving
        
        Args:
            container_name: Container name
            document: Document
            
        Returns:
            True if successful
        """
        try:
            container = self.database.get_container_client(container_name)
            container.create_item(document)
            logger.debug(f"Document saved to {container_name}")
            return True
        except Exception as e:
            logger.error(f"Save failed: {str(e)}")
            return False
    
    async def get_document(
        self,
        container_name: str,
        document_id: str
    ) -> Optional[Dict]:
        """
        Retrieve document from Cosmos DB
        
        Args:
            container_name: Container name
            document_id: Document ID
            
        Returns:
            Document or None
        """
        try:
            logger.debug(f"Retrieving document {document_id} from {container_name}")
            
            doc = await asyncio.to_thread(
                self._get_document_sync,
                container_name,
                document_id
            )
            
            return doc
            
        except Exception as e:
            logger.error(f"Failed to retrieve document: {str(e)}")
            return None
    
    def _get_document_sync(
        self,
        container_name: str,
        document_id: str
    ) -> Optional[Dict]:
        """Get document synchronously"""
        try:
            container = self.database.get_container_client(container_name)
            doc = container.read_item(item=document_id, partition_key=document_id)
            return doc
        except Exception as e:
            logger.error(f"Get failed: {str(e)}")
            return None
    
    async def query_documents(
        self,
        container_name: str,
        query: str,
        parameters: Optional[List] = None
    ) -> List[Dict]:
        """
        Query documents from Cosmos DB
        
        Args:
            container_name: Container name
            query: SQL query
            parameters: Query parameters
            
        Returns:
            List of matching documents
        """
        try:
            logger.debug(f"Querying {container_name}: {query}")
            
            docs = await asyncio.to_thread(
                self._query_documents_sync,
                container_name,
                query,
                parameters
            )
            
            return docs
            
        except Exception as e:
            logger.error(f"Query failed: {str(e)}")
            return []
    
    def _query_documents_sync(
        self,
        container_name: str,
        query: str,
        parameters: Optional[List] = None
    ) -> List[Dict]:
        """Query documents synchronously"""
        try:
            container = self.database.get_container_client(container_name)
            
            if parameters:
                items = list(container.query_items(query, parameters=parameters))
            else:
                items = list(container.query_items(query))
            
            return items
        except Exception as e:
            logger.error(f"Query failed: {str(e)}")
            return []


# Singleton instance
_cosmos_client: Optional[CosmosClient] = None


def get_cosmos_client(
    connection_string: str = None,
    database_name: str = None
) -> CosmosClient:
    """Get or create Cosmos DB Client"""
    global _cosmos_client
    
    if _cosmos_client is None:
        if not connection_string:
            from app.core.config import settings
            connection_string = settings.AZURE_COSMOS_CONNECTION_STRING
            database_name = settings.AZURE_COSMOS_DATABASE
        
        _cosmos_client = CosmosClient(connection_string, database_name)
    
    return _cosmos_client
