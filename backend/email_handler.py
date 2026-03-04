from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import os
import pickle
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Any

# If modifying these scopes, delete the file token.pickle.
SCOPES = ['https://www.googleapis.com/auth/gmail.send',
          'https://www.googleapis.com/auth/gmail.readonly']

class EmailHandler:
    def __init__(self):
        self.creds = None
        self.service = None

    def authenticate(self):
        """Handles the OAuth2 authentication flow for Gmail API."""
        if os.path.exists('gmail_token.pickle'):
            with open('gmail_token.pickle', 'rb') as token:
                self.creds = pickle.load(token)

        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                self.creds = flow.run_local_server(port=0)
            
            with open('gmail_token.pickle', 'wb') as token:
                pickle.dump(self.creds, token)

        self.service = build('gmail', 'v1', credentials=self.creds)

    def create_message(self, sender: str, to: str, subject: str, message_text: str) -> Dict[str, Any]:
        """Create a message for an email."""
        message = MIMEMultipart()
        message['to'] = to
        message['from'] = sender
        message['subject'] = subject

        msg = MIMEText(message_text)
        message.attach(msg)

        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        return {'raw': raw_message}

    def send_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Send an email message."""
        if not self.service:
            self.authenticate()

        try:
            message = self.service.users().messages().send(
                userId='me',
                body=message
            ).execute()
            return message
        except Exception as e:
            print(f'An error occurred: {e}')
            return None

    def send_meeting_request(self, to: str, subject: str, proposed_times: List[str],
                           meeting_details: Dict[str, Any]) -> Dict[str, Any]:
        """Send a meeting request email with proposed times."""
        message_text = f"""
        Hello,

        I'd like to schedule a meeting with you. Here are some proposed times:

        {chr(10).join([f'- {time}' for time in proposed_times])}

        Meeting Details:
        - Title: {meeting_details.get('title', 'Untitled Meeting')}
        - Duration: {meeting_details.get('duration_minutes', 30)} minutes
        - Location: {meeting_details.get('location', 'TBD')}

        Please reply with your preferred time, or suggest an alternative.

        Best regards,
        {meeting_details.get('sender_name', 'Meeting Scheduler')}
        """

        message = self.create_message(
            sender=meeting_details.get('sender_email', 'me'),
            to=to,
            subject=subject,
            message_text=message_text
        )

        return self.send_message(message)

    def get_recent_emails(self, query: str = None, max_results: int = 10) -> List[Dict[str, Any]]:
        """Get recent emails matching the query."""
        if not self.service:
            self.authenticate()

        try:
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=max_results
            ).execute()

            messages = results.get('messages', [])
            email_list = []

            for message in messages:
                msg = self.service.users().messages().get(
                    userId='me',
                    id=message['id']
                ).execute()

                headers = msg['payload']['headers']
                subject = next(h['value'] for h in headers if h['name'] == 'Subject')
                sender = next(h['value'] for h in headers if h['name'] == 'From')

                email_list.append({
                    'id': message['id'],
                    'subject': subject,
                    'sender': sender,
                    'snippet': msg['snippet']
                })

            return email_list
        except Exception as e:
            print(f'An error occurred: {e}')
            return []

    def parse_email_response(self, email_id: str) -> Dict[str, Any]:
        """Parse an email response to extract meeting preferences."""
        if not self.service:
            self.authenticate()

        try:
            message = self.service.users().messages().get(
                userId='me',
                id=email_id,
                format='full'
            ).execute()

            # Get the email body
            if 'parts' in message['payload']:
                parts = message['payload']['parts']
                body = ''
                for part in parts:
                    if part['mimeType'] == 'text/plain':
                        body = base64.urlsafe_b64decode(
                            part['body']['data']
                        ).decode('utf-8')
                        break
            else:
                body = base64.urlsafe_b64decode(
                    message['payload']['body']['data']
                ).decode('utf-8')

            # TODO: Use GPT to parse the response and extract preferences
            # For now, return a simple structure
            return {
                'email_id': email_id,
                'body': body,
                'parsed_preferences': {
                    'preferred_time': None,
                    'alternative_suggestions': [],
                    'status': 'pending'
                }
            }
        except Exception as e:
            print(f'An error occurred: {e}')
            return None 