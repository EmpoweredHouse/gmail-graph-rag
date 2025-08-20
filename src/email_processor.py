"""
Email processing utilities for preparing data for LLM Graph Transformer.
"""

import re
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
        """Create a LangChain Document following Medium article best practices."""
        # Format content with structured template for optimal graph extraction
        content = self._format_email_for_graph_extraction(email)
        
        # Create comprehensive metadata following article recommendations
        metadata = {
            # Core identifiers
            'document_id': email['id'],
            'document_type': 'email',
            'source': 'gmail_api',
            
            # Email-specific metadata
            'email_id': email['id'],
            'subject': email['subject'],
            'sender': email['sender'],
            'recipient': email['recipient'],
            'date': email['date'],
            'thread_id': email['thread_id'],
            'labels': email['labels'],
            
            # Graph extraction hints (following article)
            'primary_entities': self._extract_primary_entities(email),
            'communication_type': self._classify_email_type(email),
            'content_length': len(email.get('body', '')),
            'has_attachments': 'attachment' in email.get('labels', [])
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
    
    def _format_email_for_graph_extraction(self, email: Dict[str, Any]) -> str:
        """Format email content with structured template following Medium article best practices."""
        # Article recommends clear structure for optimal entity extraction
        template_parts = []
        
        # Header section with clear entity context
        template_parts.append("=== EMAIL COMMUNICATION ===")
        
        if email['subject']:
            template_parts.append(f"SUBJECT: {email['subject']}")
        
        if email['sender']:
            template_parts.append(f"FROM: {email['sender']}")
            
        if email['recipient']:
            template_parts.append(f"TO: {email['recipient']}")
            
        if email['date']:
            template_parts.append(f"DATE: {email['date']}")
        
        template_parts.append("\n=== CONTENT ===")
        
        # Clean and structure the main content
        body = self._clean_text(email.get('body', ''))
        if body:
            # Split into semantic chunks for better processing (article recommendation)
            chunks = self._create_semantic_chunks(body)
            for i, chunk in enumerate(chunks, 1):
                if len(chunks) > 1:
                    template_parts.append(f"\n--- SECTION {i} ---")
                template_parts.append(chunk)
        
        # Add comprehensive context hints for rich graph extraction (following article)
        template_parts.append("\n=== EXTRACTION GUIDANCE ===")
        template_parts.append("DOCUMENT TYPE: Business Email Communication")
        template_parts.append("")
        template_parts.append("ENTITIES TO EXTRACT WITH RICH PROPERTIES:")
        template_parts.append("• PERSON nodes: Include name, email, role, title, organization, department")
        template_parts.append("• ORGANIZATION nodes: Include name, domain, location, type, description")
        template_parts.append("• DOCUMENT nodes: Include subject, sender, recipient, date, content_summary")
        template_parts.append("• EVENT nodes: Include name, date, location, type, participants, description")
        template_parts.append("• CONCEPT nodes: Include name, category, description, keywords, context")
        template_parts.append("• LOCATION nodes: Include name, address, type, context")
        template_parts.append("")
        template_parts.append("RELATIONSHIPS TO EXTRACT WITH CONTEXT:")
        template_parts.append("• Include date, communication_type, subject_context, importance")
        template_parts.append("• Capture relationship_strength and interaction frequency when evident")
        template_parts.append("")
        template_parts.append("EXTRACTION PRIORITIES:")
        template_parts.append("• Extract detailed contact information from email headers")
        template_parts.append("• Identify business roles, departments, and organizational hierarchy")
        template_parts.append("• Capture project names, meeting details, and business activities")
        template_parts.append("• Include contextual information that explains WHY entities are related")
        template_parts.append("• Extract topics, technologies, and business concepts discussed")
        
        # Add explicit email metadata for extraction
        template_parts.append(f"\n=== EMAIL METADATA FOR EXTRACTION ===")
        template_parts.append(f"EMAIL_ID: {email.get('id', 'unknown')}")
        template_parts.append(f"THREAD_ID: {email.get('thread_id', 'unknown')}")
        template_parts.append(f"COMMUNICATION_TYPE: {self._classify_email_type(email)}")
        template_parts.append(f"PRIMARY_ENTITIES: {', '.join(self._extract_primary_entities(email))}")
        
        # Add email labels/categories if available
        if email.get('labels'):
            template_parts.append(f"GMAIL_LABELS: {', '.join(email['labels'])}")
            
        # Add attachment information
        if 'attachment' in email.get('labels', []):
            template_parts.append("HAS_ATTACHMENTS: true")
        
        return "\n".join(template_parts)
    
    def _create_semantic_chunks(self, text: str, max_chunk_size: int = 1000) -> List[str]:
        """Create semantic chunks following article's recommendations."""
        if len(text) <= max_chunk_size:
            return [text]
        
        # Split by paragraphs first (semantic boundaries)
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        chunks = []
        current_chunk = []
        current_length = 0
        
        for paragraph in paragraphs:
            para_length = len(paragraph)
            
            # If adding this paragraph exceeds chunk size, start new chunk
            if current_length + para_length > max_chunk_size and current_chunk:
                chunks.append('\n\n'.join(current_chunk))
                current_chunk = [paragraph]
                current_length = para_length
            else:
                current_chunk.append(paragraph)
                current_length += para_length
        
        # Add the last chunk if it has content
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))
        
        return chunks
    
    def _extract_primary_entities(self, email: Dict[str, Any]) -> List[str]:
        """Extract primary entities as hints for graph extraction (article recommendation)."""
        entities = []
        
        # Extract names from sender/recipient
        sender = email.get('sender', '')
        recipient = email.get('recipient', '')
        
        for address in [sender, recipient]:
            if '@' in address:
                # Extract name part before email
                if '<' in address:
                    name = address.split('<')[0].strip().strip('"\'')
                    if name:
                        entities.append(name)
                
                # Extract domain as potential organization
                domain = address.split('@')[-1].split('>')[0]
                if domain and '.' in domain:
                    org_name = domain.split('.')[0].replace('-', ' ').title()
                    entities.append(org_name)
        
        # Extract entities from subject
        subject = email.get('subject', '')
        if subject:
            # Look for common business terms
            business_keywords = [
                'meeting', 'project', 'team', 'company', 'client', 
                'conference', 'presentation', 'deadline', 'report'
            ]
            for keyword in business_keywords:
                if keyword.lower() in subject.lower():
                    entities.append(keyword.title())
        
        return list(set(entities))  # Remove duplicates
    
    def _classify_email_type(self, email: Dict[str, Any]) -> str:
        """Classify email type for better graph extraction (article recommendation)."""
        subject = email.get('subject', '').lower()
        body = email.get('body', '').lower()
        
        # Classification based on content patterns
        if any(word in subject for word in ['meeting', 'call', 'zoom', 'teams']):
            return 'meeting_communication'
        elif any(word in subject for word in ['project', 'task', 'deliverable']):
            return 'project_communication'
        elif any(word in subject for word in ['urgent', 'asap', 'immediate']):
            return 'urgent_communication'
        elif 're:' in subject or 'fwd:' in subject:
            return 'reply_forward'
        elif any(word in body for word in ['thank you', 'thanks', 'appreciate']):
            return 'acknowledgment'
        else:
            return 'general_communication'
