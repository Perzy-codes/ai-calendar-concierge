import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any
import re

def generate_meeting_id() -> str:
    """Generate a unique meeting ID."""
    return str(uuid.uuid4())

def parse_time_string(time_str: str) -> datetime:
    """Parse various time string formats into datetime objects."""
    # Common time formats
    formats = [
        '%Y-%m-%dT%H:%M:%S',  # ISO format
        '%Y-%m-%d %H:%M:%S',  # Standard format
        '%m/%d/%Y %H:%M',     # US format
        '%d/%m/%Y %H:%M',     # EU format
        '%I:%M %p %m/%d/%Y',  # 12-hour format
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(time_str, fmt)
        except ValueError:
            continue
    
    raise ValueError(f"Unable to parse time string: {time_str}")

def format_time_for_display(dt: datetime) -> str:
    """Format datetime for display in emails and UI."""
    return dt.strftime('%A, %B %d at %I:%M %p')

def extract_email_address(text: str) -> List[str]:
    """Extract email addresses from text."""
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    return re.findall(email_pattern, text)

def validate_meeting_details(details: Dict[str, Any]) -> bool:
    """Validate meeting details."""
    required_fields = ['title', 'attendees', 'duration_minutes']
    
    # Check required fields
    for field in required_fields:
        if field not in details:
            return False
    
    # Validate attendees
    if not isinstance(details['attendees'], list) or not details['attendees']:
        return False
    
    # Validate duration
    if not isinstance(details['duration_minutes'], int) or details['duration_minutes'] <= 0:
        return False
    
    return True

def get_business_hours(start_date: datetime, end_date: datetime) -> List[Dict[str, datetime]]:
    """Get business hours between two dates."""
    business_hours = []
    current_date = start_date
    
    while current_date <= end_date:
        # Skip weekends
        if current_date.weekday() < 5:  # 0-4 are weekdays
            # Add business hours (9 AM to 5 PM)
            start_time = current_date.replace(hour=9, minute=0, second=0, microsecond=0)
            end_time = current_date.replace(hour=17, minute=0, second=0, microsecond=0)
            
            business_hours.append({
                'start': start_time,
                'end': end_time
            })
        
        current_date += timedelta(days=1)
    
    return business_hours

def merge_time_slots(slots: List[Dict[str, datetime]]) -> List[Dict[str, datetime]]:
    """Merge overlapping time slots."""
    if not slots:
        return []
    
    # Sort slots by start time
    sorted_slots = sorted(slots, key=lambda x: x['start'])
    merged = [sorted_slots[0]]
    
    for slot in sorted_slots[1:]:
        last = merged[-1]
        
        # If current slot overlaps with last merged slot
        if slot['start'] <= last['end']:
            # Update end time if current slot ends later
            last['end'] = max(last['end'], slot['end'])
        else:
            merged.append(slot)
    
    return merged

def calculate_meeting_duration(start_time: datetime, end_time: datetime) -> int:
    """Calculate meeting duration in minutes."""
    duration = end_time - start_time
    return int(duration.total_seconds() / 60)

def is_valid_time_slot(start_time: datetime, end_time: datetime,
                      busy_slots: List[Dict[str, datetime]]) -> bool:
    """Check if a time slot is valid (doesn't overlap with busy slots)."""
    for busy_slot in busy_slots:
        # Check for overlap
        if (start_time < busy_slot['end'] and end_time > busy_slot['start']):
            return False
    return True 