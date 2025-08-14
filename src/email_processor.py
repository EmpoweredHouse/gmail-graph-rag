"""
Email processing utilities for preparing data for LLM Graph Transformer.
"""

import re
from datetime import datetime
from typing import List, Dict, Any
from langchain.schema import Document


class EmailProcessor:
    """Process and clean email data for graph extraction."""
    
    def __init__(self):
        self.email_pattern = re.compile(r'[\w\.-]+@[\w\.-]+\.\w+')
    
    def process_emails(self, emails: List[Dict[str, Any]]) -> List[Document]:
        """Convert raw emails to LangChain Documents."""
        documents = []
        
        for email in emails:
            doc = self._create_document(email)
            if doc:
                documents.append(doc)
        
        return documents
    
    def _create_document(self, email: Dict[str, Any]) -> Document:
        """Create a LangChain Document from email data."""
        # Clean and format email content
        content = self._format_email_content(email)
        
        # Create metadata
        metadata = {
            'email_id': email['id'],
            'subject': email['subject'],
            'sender': email['sender'],
            'recipient': email['recipient'],
            'date': email['date'],
            'thread_id': email['thread_id'],
            'labels': email['labels']
        }
        
        return Document(
            page_content=content,
            metadata=metadata
        )
    
    def _format_email_content(self, email: Dict[str, Any]) -> str:
        """Format email content for LLM processing."""
        lines = []
        
        # Add subject
        if email['subject']:
            lines.append(f"Subject: {email['subject']}")
        
        # Add sender
        if email['sender']:
            lines.append(f"From: {email['sender']}")
        
        # Add recipient
        if email['recipient']:
            lines.append(f"To: {email['recipient']}")
        
        # Add date
        if email['date']:
            lines.append(f"Date: {email['date']}")
        
        # Add body
        if email['body']:
            # Clean body text
            body = self._clean_text(email['body'])
            lines.append(f"\nContent:\n{body}")
        
        return "\n".join(lines)
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text content."""
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove email signatures (common patterns)
        text = re.sub(r'--\s*\n.*', '', text, flags=re.DOTALL)
        text = re.sub(r'Sent from my iPhone.*', '', text, flags=re.IGNORECASE)
        text = re.sub(r'Get Outlook for.*', '', text, flags=re.IGNORECASE)
        
        # Remove quoted text (lines starting with >)
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            if not line.strip().startswith('>'):
                cleaned_lines.append(line)
        
        # Join lines and clean up any remaining > symbols
        result = '\n'.join(cleaned_lines).strip()
        # Remove any remaining > symbols but keep the rest of the content
        result = re.sub(r'\s*>\s*', '', result)
        return result
    
    def extract_entities(self, email: Dict[str, Any]) -> Dict[str, List[str]]:
        """Extract basic entities from email."""
        entities = {
            'emails': [],
            'names': [],
            'organizations': []
        }
        
        # Extract email addresses
        text = f"{email['sender']} {email['recipient']} {email['body']}"
        emails = self.email_pattern.findall(text)
        entities['emails'] = list(set(emails))
        
        # Extract names from email addresses
        for email_addr in entities['emails']:
            name = email_addr.split('@')[0]
            if '.' in name:
                # Convert email format to name
                name_parts = name.replace('.', ' ').replace('_', ' ').title()
                entities['names'].append(name_parts)
        
        # Extract potential organizations from domain names
        for email_addr in entities['emails']:
            domain = email_addr.split('@')[1]
            org = domain.split('.')[0].title()
            # Convert hyphens to spaces for better organization names
            org = org.replace('-', ' ')
            entities['organizations'].append(org)
        
        return entities
