"""
Gmail Knowledge Graph Builder - Core modules for transforming emails into knowledge graphs.
"""

from .config import get_settings, Settings
from .gmail_client import GmailClient
from .email_processor import EmailProcessor
from .neo4j_manager import Neo4jManager
from .graph_builder import GmailGraphBuilder

__version__ = "0.1.0"
__all__ = [
    "get_settings",
    "Settings", 
    "GmailClient",
    "EmailProcessor",
    "Neo4jManager",
    "GmailGraphBuilder"
]
