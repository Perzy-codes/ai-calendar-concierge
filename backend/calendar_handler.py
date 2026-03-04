from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import os
import pickle
from datetime import datetime, timedelta
from typing import List, Dict, Any

# If modifying these scopes, delete the file token.pickle.
SCOPES = ['https://www.googleapis.com/auth/calendar']

class CalendarHandler:
    def __init__(self):
        self.creds = None
        self.service = None

    def authenticate(self):
        """Handles the OAuth2 authentication flow for Google Calendar API."""
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                self.creds = pickle.load(token)

        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                self.creds = flow.run_local_server(port=0)
            
            with open('token.pickle', 'wb') as token:
                pickle.dump(self.creds, token)

        self.service = build('calendar', 'v3', credentials=self.creds)

    def get_free_busy_for_attendees(self, start_date: datetime, end_date: datetime, attendees: List[str]) -> Dict[str, Any]:
        """
        Get free/busy information for a list of attendees.
        """
        if not self.service:
            self.authenticate()

        body = {
            "timeMin": start_date.isoformat() + 'Z',
            "timeMax": end_date.isoformat() + 'Z',
            "items": [{"id": email} for email in attendees]
        }

        try:
            free_busy_result = self.service.freebusy().query(body=body).execute()
            return free_busy_result.get('calendars', {})
        except Exception as e:
            print(f"Error fetching free/busy data: {e}")
            return {}

    def get_availability(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """
        Get available time slots between start_date and end_date.
        Returns a list of available time slots.
        """
        if not self.service:
            self.authenticate()

        # Get calendar events
        events_result = self.service.events().list(
            calendarId='primary',
            timeMin=start_date.isoformat() + 'Z',
            timeMax=end_date.isoformat() + 'Z',
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        
        # Convert events to busy time slots
        busy_slots = []
        for event in events:
            start = datetime.fromisoformat(event['start'].get('dateTime', event['start'].get('date')))
            end = datetime.fromisoformat(event['end'].get('dateTime', event['end'].get('date')))
            busy_slots.append((start, end))

        # Find available slots
        available_slots = []
        current_time = start_date
        
        while current_time < end_date:
            # Skip weekends
            if current_time.weekday() >= 5:  # 5 is Saturday, 6 is Sunday
                current_time += timedelta(days=1)
                continue

            # Check if current time is in a busy slot
            is_busy = False
            for busy_start, busy_end in busy_slots:
                if busy_start <= current_time < busy_end:
                    is_busy = True
                    current_time = busy_end
                    break

            if not is_busy:
                # Add available slot (30-minute intervals)
                slot_end = current_time + timedelta(minutes=30)
                if slot_end <= end_date:
                    available_slots.append({
                        'start': current_time.isoformat(),
                        'end': slot_end.isoformat()
                    })
                current_time = slot_end
            else:
                current_time += timedelta(minutes=30)

        return available_slots

    def create_event(self, summary: str, start_time: datetime, end_time: datetime,
                    attendees: List[str], description: str = "") -> Dict[str, Any]:
        """Create a new calendar event."""
        if not self.service:
            self.authenticate()

        event = {
            'summary': summary,
            'description': description,
            'start': {
                'dateTime': start_time.isoformat(),
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': end_time.isoformat(),
                'timeZone': 'UTC',
            },
            'attendees': [{'email': email} for email in attendees],
            'reminders': {
                'useDefault': False,
                'overrides': [
                    {'method': 'email', 'minutes': 24 * 60},
                    {'method': 'popup', 'minutes': 30},
                ],
            },
        }

        event = self.service.events().insert(
            calendarId='primary',
            body=event,
            sendUpdates='all'
        ).execute()

        return event

    def update_event(self, event_id: str, **kwargs) -> Dict[str, Any]:
        """Update an existing calendar event."""
        if not self.service:
            self.authenticate()

        event = self.service.events().get(
            calendarId='primary',
            eventId=event_id
        ).execute()

        # Update event with new values
        for key, value in kwargs.items():
            if key in event:
                event[key] = value

        updated_event = self.service.events().update(
            calendarId='primary',
            eventId=event_id,
            body=event,
            sendUpdates='all'
        ).execute()

        return updated_event

    def delete_event(self, event_id: str) -> None:
        """Delete a calendar event."""
        if not self.service:
            self.authenticate()

        self.service.events().delete(
            calendarId='primary',
            eventId=event_id,
            sendUpdates='all'
        ).execute() 