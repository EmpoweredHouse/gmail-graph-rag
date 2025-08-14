"""
Configuration management for Gmail Knowledge Graph Builder.
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Gmail API settings
    gmail_client_id: str = Field(..., description="Gmail API Client ID")
    gmail_client_secret: str = Field(..., description="Gmail API Client Secret")
    gmail_refresh_token: Optional[str] = Field(None, description="Gmail API Refresh Token")
    
    # Neo4j settings
    neo4j_uri: str = Field("bolt://localhost:7687", description="Neo4j database URI")
    neo4j_username: str = Field("neo4j", description="Neo4j username")
    neo4j_password: str = Field(..., description="Neo4j password")
    
    # LLM settings
    openai_api_key: str = Field(..., description="OpenAI API key")
    llm_model: str = Field("gpt-4", description="LLM model to use")
    
    # Application settings
    max_emails_per_batch: int = Field(100, description="Maximum emails to process per batch")
    email_fetch_days: int = Field(30, description="Number of days to fetch emails from")
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        env_prefix="",
        extra="ignore"
    )


def get_settings() -> Settings:
    """Get application settings."""
    try:
        return Settings()
    except Exception as e:
        print(f"Warning: Could not load settings: {e}")
        print("Please set up your environment variables or .env file")
        # Return a minimal settings object for testing
        return Settings(
            gmail_client_id="test",
            gmail_client_secret="test", 
            neo4j_password="test",
            openai_api_key="test"
        )
