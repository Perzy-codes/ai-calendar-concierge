from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime, timedelta
from typing import Dict, Any, List
import logging
from email_handler import EmailHandler
from calendar_handler import CalendarHandler
from gpt_agent import GPTAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MeetingScheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.email_handler = EmailHandler()
        self.calendar_handler = CalendarHandler()
        self.gpt_agent = GPTAgent()
        self.active_meetings = {}  # Store active meeting requests

    def start(self):
        """Start the scheduler."""
        self.scheduler.start()
        # Check for email responses every 5 minutes
        self.scheduler.add_job(
            self.check_email_responses,
            IntervalTrigger(minutes=5),
            id='check_emails',
            replace_existing=True
        )

    def stop(self):
        """Stop the scheduler."""
        self.scheduler.shutdown()

    def add_meeting_request(self, meeting_id: str, meeting_details: Dict[str, Any]):
        """Add a new meeting request to track."""
        self.active_meetings[meeting_id] = {
            'details': meeting_details,
            'status': 'pending',
            'responses': [],
            'last_checked': datetime.now()
        }

    def check_email_responses(self):
        """Check for new email responses to meeting requests."""
        logger.info("Checking for email responses...")
        
        for meeting_id, meeting_data in self.active_meetings.items():
            if meeting_data['status'] == 'completed':
                continue

            # Get emails since last check
            query = f"subject:{meeting_data['details']['title']} after:{meeting_data['last_checked'].strftime('%Y/%m/%d')}"
            new_emails = self.email_handler.get_recent_emails(query=query)

            for email in new_emails:
                # Parse the email response
                parsed_response = self.gpt_agent.parse_email_response(
                    email['body'],
                    meeting_data['details']
                )

                if parsed_response:
                    meeting_data['responses'].append(parsed_response)
                    
                    # Update meeting status based on responses
                    self._update_meeting_status(meeting_id, meeting_data)

            # Update last checked time
            meeting_data['last_checked'] = datetime.now()

    def _update_meeting_status(self, meeting_id: str, meeting_data: Dict[str, Any]):
        """Update meeting status based on responses."""
        responses = meeting_data['responses']
        
        # Check if we have enough responses to make a decision
        if len(responses) >= len(meeting_data['details']['attendees']):
            # Analyze responses to find the best time
            best_time = self._find_best_meeting_time(responses)
            
            if best_time:
                # Create calendar event
                self._create_calendar_event(meeting_id, meeting_data, best_time)
                meeting_data['status'] = 'completed'
            else:
                # Need to send follow-up with new times
                self._send_follow_up(meeting_id, meeting_data)

    def _find_best_meeting_time(self, responses: List[Dict[str, Any]]) -> str:
        """Find the best meeting time based on responses."""
        # TODO: Implement more sophisticated time selection logic
        # For now, just return the first preferred time
        for response in responses:
            if response.get('preferred_time'):
                return response['preferred_time']
        return None

    def _create_calendar_event(self, meeting_id: str, meeting_data: Dict[str, Any], best_time: str):
        """Create a calendar event for the meeting."""
        try:
            start_time = datetime.fromisoformat(best_time)
            end_time = start_time + timedelta(minutes=meeting_data['details']['duration_minutes'])
            
            self.calendar_handler.create_event(
                summary=meeting_data['details']['title'],
                start_time=start_time,
                end_time=end_time,
                attendees=meeting_data['details']['attendees'],
                description=meeting_data['details'].get('description', '')
            )
            
            logger.info(f"Created calendar event for meeting {meeting_id}")
        except Exception as e:
            logger.error(f"Error creating calendar event: {e}")

    def _send_follow_up(self, meeting_id: str, meeting_data: Dict[str, Any]):
        """Send a follow-up email with new proposed times."""
        try:
            # Get new available time slots
            start_date = datetime.now() + timedelta(days=1)
            end_date = start_date + timedelta(days=7)
            available_slots = self.calendar_handler.get_availability(start_date, end_date)
            
            # Get optimal times using GPT
            optimal_times = self.gpt_agent.suggest_optimal_times(
                available_slots,
                meeting_data['details']['duration_minutes']
            )
            
            # Generate follow-up email
            follow_up_email = self.gpt_agent.generate_follow_up_email(
                meeting_data['details'],
                meeting_data['responses']
            )
            
            # Send follow-up to all attendees
            for attendee in meeting_data['details']['attendees']:
                self.email_handler.send_meeting_request(
                    to=attendee,
                    subject=f"Follow-up: {meeting_data['details']['title']}",
                    proposed_times=optimal_times,
                    meeting_details=meeting_data['details']
                )
            
            logger.info(f"Sent follow-up for meeting {meeting_id}")
        except Exception as e:
            logger.error(f"Error sending follow-up: {e}")

    def get_meeting_status(self, meeting_id: str) -> Dict[str, Any]:
        """Get the current status of a meeting request."""
        if meeting_id in self.active_meetings:
            return {
                'meeting_id': meeting_id,
                'status': self.active_meetings[meeting_id]['status'],
                'responses': self.active_meetings[meeting_id]['responses'],
                'details': self.active_meetings[meeting_id]['details']
            }
        return None 