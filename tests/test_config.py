"""
Tests for configuration module.
"""

import os
import pytest
from unittest.mock import patch
from src.config import Settings, get_settings


class TestSettings:
    """Test the Settings class."""
    
    def test_settings_creation(self):
        """Test that settings can be created with required fields."""
        with patch.dict(os.environ, {
            'GMAIL_CLIENT_ID': 'test_client_id',
            'GMAIL_CLIENT_SECRET': 'test_client_secret',
            'NEO4J_PASSWORD': 'test_password',
            'OPENAI_API_KEY': 'test_openai_key'
        }):
            settings = Settings()
            assert settings.gmail_client_id == 'test_client_id'
            assert settings.gmail_client_secret == 'test_client_secret'
            assert settings.neo4j_password == 'test_password'
            assert settings.openai_api_key == 'test_openai_key'
    
    def test_default_values(self):
        """Test that default values are set correctly."""
        with patch.dict(os.environ, {
            'GMAIL_CLIENT_ID': 'test_client_id',
            'GMAIL_CLIENT_SECRET': 'test_client_secret',
            'NEO4J_PASSWORD': 'test_password',
            'OPENAI_API_KEY': 'test_openai_key'
        }):
            settings = Settings()
            assert settings.neo4j_uri == 'bolt://localhost:7687'
            assert settings.neo4j_username == 'neo4j'
            assert settings.llm_model == 'gpt-4'
            assert settings.max_emails_per_batch == 100
            assert settings.email_fetch_days == 30
    
    def test_missing_required_fields(self):
        """Test that missing required fields raise validation errors."""
        with pytest.raises(Exception):
            Settings()
    
    def test_get_settings(self):
        """Test the get_settings function."""
        settings = get_settings()
        assert isinstance(settings, Settings)
