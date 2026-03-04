import openai
from typing import List, Dict, Any
import os
from datetime import datetime
import re
import json

class GPTAgent:
    def __init__(self):
        openai.api_key = os.getenv('OPENAI_API_KEY')

    def generate_meeting_request_email(self, meeting_details: Dict[str, Any],
                                     proposed_times: List[str]) -> str:
        """Generate a meeting request email using GPT."""
        prompt = f"""
        Generate a professional email to request a meeting with the following details:
        
        Meeting Title: {meeting_details.get('title', 'Untitled Meeting')}
        Duration: {meeting_details.get('duration_minutes', 30)} minutes
        Location: {meeting_details.get('location', 'TBD')}
        Proposed Times:
        {chr(10).join([f'- {time}' for time in proposed_times])}
        
        The email should:
        1. Be professional and concise
        2. Clearly state the purpose of the meeting
        3. List the proposed times
        4. Ask for the recipient's preferred time
        5. Allow for alternative time suggestions
        6. Include a polite closing
        
        Generate the email body:
        """

        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a professional meeting scheduler."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error generating email: {e}")
            return None

    def parse_email_response(self, email_body: str, original_meeting_details: Dict[str, Any]) -> Dict[str, Any]:
        """Parse an email response to extract meeting preferences using GPT."""
        prompt = f"""
        Parse the following email response to a meeting request and extract the following information:
        1. Preferred meeting time (if any)
        2. Alternative time suggestions (if any)
        3. Acceptance status (accepted, declined, or needs more discussion)
        4. Any additional comments or requirements
        
        Original Meeting Details:
        Title: {original_meeting_details.get('title', 'Untitled Meeting')}
        Duration: {original_meeting_details.get('duration_minutes', 30)} minutes
        Location: {original_meeting_details.get('location', 'TBD')}
        
        Email Response:
        {email_body}
        
        Please provide the extracted information in a structured format.
        """

        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a meeting response parser."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            # Parse the GPT response into a structured format
            parsed_response = response.choices[0].message.content
            
            # TODO: Add more sophisticated parsing of the GPT response
            # For now, return a simple structure
            return {
                'preferred_time': None,  # Extract from parsed_response
                'alternative_suggestions': [],  # Extract from parsed_response
                'status': 'pending',  # Extract from parsed_response
                'comments': parsed_response
            }
        except Exception as e:
            print(f"Error parsing email response: {e}")
            return None

    def generate_follow_up_email(self, meeting_details: Dict[str, Any],
                               previous_responses: List[Dict[str, Any]]) -> str:
        """Generate a follow-up email based on previous responses."""
        prompt = f"""
        Generate a follow-up email for a meeting request based on the following details:
        
        Meeting Title: {meeting_details.get('title', 'Untitled Meeting')}
        Duration: {meeting_details.get('duration_minutes', 30)} minutes
        Location: {meeting_details.get('location', 'TBD')}
        
        Previous Responses:
        {chr(10).join([f'- {response}' for response in previous_responses])}
        
        The email should:
        1. Acknowledge previous responses
        2. Propose new times if needed
        3. Be professional and concise
        4. Include a clear call to action
        
        Generate the email body:
        """

        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a professional meeting scheduler."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error generating follow-up email: {e}")
            return None

    def parse_natural_language_request(self, text: str) -> Dict[str, Any]:
        """
        Parses a natural language string to extract meeting details using GPT function-calling.
        """
        prompt = f"Extract meeting details from the following request: \"{text}\""
        
        # Define the function for the model to "call"
        functions = [
            {
                "name": "create_meeting_details",
                "description": "Create a structured object of meeting details.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "The title or subject of the meeting. Should be descriptive."
                        },
                        "attendees": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of attendee email addresses."
                        },
                        "duration_minutes": {
                            "type": "integer",
                            "description": "The duration of the meeting in minutes."
                        }
                    },
                    "required": ["title", "attendees", "duration_minutes"]
                }
            }
        ]

        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                functions=functions,
                function_call={"name": "create_meeting_details"},
            )
            
            message = response.choices[0].message
            if message.get("function_call"):
                arguments = json.loads(message["function_call"]["arguments"])
                return arguments
            return {}
        except Exception as e:
            print(f"Error parsing natural language request: {e}")
            return {}

    def suggest_optimal_times(self, busy_slots_by_attendee: Dict[str, Any], meeting_duration: int,
                              search_start: datetime, search_end: datetime) -> List[str]:
        """Suggest optimal meeting times based on a consolidated list of busy slots for all attendees."""
        
        # First, flatten all busy slots into a single list
        all_busy_slots = []
        for email, data in busy_slots_by_attendee.items():
            if 'busy' in data:
                all_busy_slots.extend(data['busy'])
        
        # Create a detailed prompt for the AI
        prompt = f"""
        As an expert meeting scheduler, find the top 3 best times for a {meeting_duration}-minute meeting.

        Constraints:
        1. The meeting must be scheduled between {search_start.strftime('%Y-%m-%d %H:%M')} and {search_end.strftime('%Y-%m-%d %H:%M')}.
        2. Avoid all of the following busy slots, which are consolidated from all attendees' calendars:
        {chr(10).join([f"- From {slot['start']} to {slot['end']}" for slot in all_busy_slots]) if all_busy_slots else "No busy slots."}
        3. Only suggest times during standard business hours (Monday-Friday, 9:00 AM to 5:00 PM).
        4. The suggested times must be concrete start times (e.g., "YYYY-MM-DDTHH:MM:SS").
        5. Provide at least three options, ranked by suitability.

        Analyze the free windows and provide the best 3 start times in ISO 8601 format.
        """

        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a world-class AI scheduling assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=400
            )
            
            content = response.choices[0].message.content
            # Use regex to find all ISO-like date strings in the response
            iso_times = re.findall(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}', content)
            return iso_times
        except Exception as e:
            print(f"Error suggesting optimal times with GPT: {e}")
            return [] 