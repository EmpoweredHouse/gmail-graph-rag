"""
Gmail API client for fetching emails.
"""

import base64
import email
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from .config import get_settings


class GmailClient:
    """Client for interacting with Gmail API."""
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    
    def __init__(self):
        self.settings = get_settings()
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Gmail API using OAuth2."""
        creds = None
        
        # Try to load existing credentials
        if self.settings.gmail_refresh_token:
            creds = Credentials(
                token=None,
                refresh_token=self.settings.gmail_refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=self.settings.gmail_client_id,
                client_secret=self.settings.gmail_client_secret,
                scopes=self.SCOPES
            )
        
        # If no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_config(
                    {
                        "installed": {
                            "client_id": self.settings.gmail_client_id,
                            "client_secret": self.settings.gmail_client_secret,
                            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                            "token_uri": "https://oauth2.googleapis.com/token",
                            "redirect_uris": ["urn:ietf:wg:oauth:2.0:oob"]
                        }
                    },
                    self.SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Save refresh token for future use
            print(f"Refresh token: {creds.refresh_token}")
        
        self.service = build('gmail', 'v1', credentials=creds)
    
    def get_emails(self, days: int = 30, max_results: int = 100) -> List[Dict[str, Any]]:
        """Fetch emails from Gmail API with intelligent filtering."""
        try:
            # Calculate date range
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            # Build smart query with filtering
            query = self._build_smart_query(start_date, end_date)
            print(f"📧 Using Gmail query: {query}")
            
            # Get email IDs
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=min(max_results, self.settings.max_emails_per_batch)
            ).execute()
            
            messages = results.get('messages', [])
            emails = []
            
            print(f"📊 Found {len(messages)} emails matching filters")
            
            for message in messages:
                email_data = self._get_email_details(message['id'])
                if email_data and self._passes_content_filters(email_data):
                    emails.append(email_data)
            
            print(f"✅ {len(emails)} emails passed all filters")
            return emails
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []
    
    def _build_smart_query(self, start_date: datetime, end_date: datetime) -> str:
        """Build intelligent Gmail search query based on filtering settings."""
        query_parts = []
        
        # Date range (required)
        query_parts.append(f"after:{start_date.strftime('%Y/%m/%d')}")
        query_parts.append(f"before:{end_date.strftime('%Y/%m/%d')}")
        
        # Exclude Gmail categories if configured
        if self.settings.exclude_gmail_categories:
            query_parts.extend([
                "!in:spam",
                "!in:promotions", 
                "!in:updates",
                "!in:social"
            ])
        
        # Exclude automated emails if configured
        if self.settings.exclude_automated:
            query_parts.extend([
                "-from:noreply",
                "-from:no-reply",
                "-from:donotreply",
                "-from:do-not-reply"
            ])
        
        # Require attachments if configured
        if self.settings.require_attachments:
            query_parts.append("has:attachment")
        
        # Prioritize business domains if configured
        if self.settings.business_domains:
            domains = [d.strip() for d in self.settings.business_domains.split(',') if d.strip()]
            if domains:
                domain_queries = []
                for domain in domains:
                    domain_queries.extend([
                        f"from:@{domain}",
                        f"to:@{domain}"
                    ])
                if domain_queries:
                    # Use OR to match any business domain
                    business_filter = f"({' OR '.join(domain_queries)})"
                    query_parts.append(business_filter)
        
        return ' '.join(query_parts)
    
    def _passes_content_filters(self, email_data: Dict[str, Any]) -> bool:
        """Apply content-based filters to email data."""
        if not email_data:
            return False
        
        # Check subject line patterns to exclude
        if self.settings.exclude_patterns:
            patterns = [p.strip().lower() for p in self.settings.exclude_patterns.split(',') if p.strip()]
            subject = email_data.get('subject', '').lower()
            
            for pattern in patterns:
                if pattern in subject:
                    return False
        
        return True
    
    def _get_email_details(self, message_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed email information."""
        try:
            message = self.service.users().messages().get(
                userId='me', 
                id=message_id, 
                format='full'
            ).execute()
            
            headers = message['payload']['headers']
            
            # Extract email metadata
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), '')
            date = next((h['value'] for h in headers if h['name'] == 'Date'), '')
            to = next((h['value'] for h in headers if h['name'] == 'To'), '')
            
            # Extract email body
            body = self._extract_email_body(message['payload'])
            
            return {
                'id': message_id,
                'subject': subject,
                'sender': sender,
                'recipient': to,
                'date': date,
                'body': body,
                'thread_id': message.get('threadId', ''),
                'labels': message.get('labelIds', [])
            }
            
        except HttpError as error:
            print(f'Error getting email {message_id}: {error}')
            return None
    
    def _extract_email_body(self, payload: Dict[str, Any]) -> str:
        """Extract email body from payload."""
        if 'body' in payload and payload['body'].get('data'):
            return base64.urlsafe_b64decode(
                payload['body']['data'].encode('ASCII')
            ).decode('utf-8')
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        return base64.urlsafe_b64decode(
                            part['body']['data'].encode('ASCII')
                        ).decode('utf-8')
        
        return ""
