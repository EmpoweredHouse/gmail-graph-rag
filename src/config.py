"""
Configuration management for Gmail Knowledge Graph Builder.
"""

from typing import Optional
try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
except ImportError:
    from pydantic import BaseSettings
    SettingsConfigDict = None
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
    neo4j_database: str = Field("neo4j", description="Neo4j database name (default: neo4j)")
    
    # LLM settings
    llm_provider: str = Field("openai", description="LLM provider: 'openai' or 'anthropic'")
    openai_api_key: Optional[str] = Field(None, description="OpenAI API key (required if llm_provider=openai)")
    anthropic_api_key: Optional[str] = Field(None, description="Anthropic API key (required if llm_provider=anthropic)")
    llm_model: str = Field("gpt-4", description="LLM model to use (e.g., 'gpt-4', 'claude-3-5-sonnet-20241022', 'claude-3-5-haiku-20241022')")
    
    # Application settings
    max_emails_per_batch: int = Field(100, description="Maximum emails to process per batch")
    email_fetch_days: int = Field(30, description="Number of days to fetch emails from")
    
    # Performance settings
    parallel_workers: int = Field(3, description="Number of parallel workers for LLM processing")
    skip_node_enhancement: bool = Field(False, description="Skip node description enhancement for faster processing")
    
    # Email filtering settings
    business_domains: str = Field("", description="Comma-separated business domains to prioritize (e.g., 'company.com,partner.com')")
    exclude_automated: bool = Field(True, description="Exclude automated emails (noreply, no-reply senders)")
    exclude_gmail_categories: bool = Field(True, description="Exclude Gmail categories (promotions, social, updates)")
    require_attachments: bool = Field(False, description="Only process emails with attachments")
    exclude_patterns: str = Field("unsubscribe,newsletter,promotion", description="Comma-separated subject patterns to exclude")
    
    if SettingsConfigDict:
        model_config = SettingsConfigDict(
            env_file=".env",
            case_sensitive=False,
            env_prefix="",
            extra="ignore"
        )
    else:
        class Config:
            env_file = ".env"
            case_sensitive = False
            extra = "ignore"


def get_settings() -> Settings:
    """Get application settings."""
    try:
        settings = Settings()
        
        # Validate LLM provider settings
        if settings.llm_provider == "openai" and not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")
        elif settings.llm_provider == "anthropic" and not settings.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY is required when LLM_PROVIDER=anthropic")
        elif settings.llm_provider not in ["openai", "anthropic"]:
            raise ValueError("LLM_PROVIDER must be either 'openai' or 'anthropic'")
        
        return settings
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
