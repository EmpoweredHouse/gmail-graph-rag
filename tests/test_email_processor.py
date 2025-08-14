"""
Tests for email processor module.
"""

import pytest
from src.email_processor import EmailProcessor


class TestEmailProcessor:
    """Test the EmailProcessor class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.processor = EmailProcessor()
    
    def test_clean_text(self):
        """Test text cleaning functionality."""
        # Test removing excessive whitespace
        text = "  Hello   world  "
        cleaned = self.processor._clean_text(text)
        assert cleaned == "Hello world"
        
        # Test removing email signatures
        text = "Hello\n--\nSent from my iPhone"
        cleaned = self.processor._clean_text(text)
        assert "Sent from my iPhone" not in cleaned
        
        # Test removing quoted text
        text = "Hello\n> This is quoted\nWorld"
        cleaned = self.processor._clean_text(text)
        assert "> This is quoted" not in cleaned  # The > should be removed
        assert "Hello" in cleaned
        assert "World" in cleaned
    
    def test_format_email_content(self):
        """Test email content formatting."""
        email_data = {
            'subject': 'Test Subject',
            'sender': 'sender@example.com',
            'recipient': 'recipient@example.com',
            'date': '2024-01-01',
            'body': 'Hello world'
        }
        
        content = self.processor._format_email_content(email_data)
        
        assert 'Subject: Test Subject' in content
        assert 'From: sender@example.com' in content
        assert 'To: recipient@example.com' in content
        assert 'Date: 2024-01-01' in content
        assert 'Content:' in content
        assert 'Hello world' in content
    
    def test_create_document(self):
        """Test document creation from email data."""
        email_data = {
            'id': 'test_id',
            'subject': 'Test Subject',
            'sender': 'sender@example.com',
            'recipient': 'recipient@example.com',
            'date': '2024-01-01',
            'body': 'Hello world',
            'thread_id': 'thread_123',
            'labels': ['INBOX']
        }
        
        doc = self.processor._create_document(email_data)
        
        assert doc.page_content is not None
        assert doc.metadata['email_id'] == 'test_id'
        assert doc.metadata['subject'] == 'Test Subject'
        assert doc.metadata['sender'] == 'sender@example.com'
        assert doc.metadata['thread_id'] == 'thread_123'
        assert doc.metadata['labels'] == ['INBOX']
    
    def test_extract_entities(self):
        """Test entity extraction from email."""
        email_data = {
            'sender': 'john.doe@company.com',
            'recipient': 'jane.smith@other-company.com',
            'body': 'Please contact alice@example.com for more info'
        }
        
        entities = self.processor.extract_entities(email_data)
        
        assert 'john.doe@company.com' in entities['emails']
        assert 'jane.smith@other-company.com' in entities['emails']
        assert 'alice@example.com' in entities['emails']
        assert 'John Doe' in entities['names']
        assert 'Jane Smith' in entities['names']
        assert 'Company' in entities['organizations']
        assert 'Other Company' in entities['organizations']
    
    def test_process_emails(self):
        """Test processing multiple emails."""
        emails = [
            {
                'id': '1',
                'subject': 'Test 1',
                'sender': 'sender1@example.com',
                'recipient': 'recipient1@example.com',
                'date': '2024-01-01',
                'body': 'Hello 1',
                'thread_id': 'thread_1',
                'labels': ['INBOX']
            },
            {
                'id': '2',
                'subject': 'Test 2',
                'sender': 'sender2@example.com',
                'recipient': 'recipient2@example.com',
                'date': '2024-01-02',
                'body': 'Hello 2',
                'thread_id': 'thread_2',
                'labels': ['SENT']
            }
        ]
        
        documents = self.processor.process_emails(emails)
        
        assert len(documents) == 2
        assert documents[0].metadata['email_id'] == '1'
        assert documents[1].metadata['email_id'] == '2'
