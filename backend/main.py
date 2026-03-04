from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
from dotenv import load_dotenv
from scheduler import MeetingScheduler
from utils import generate_meeting_id
from calendar_handler import CalendarHandler
from gpt_agent import GPTAgent
from datetime import datetime, timedelta

# Load environment variables
load_dotenv()

app = FastAPI(title="Reclaim.ai API")
scheduler = MeetingScheduler()
calendar_handler = CalendarHandler()
gpt_agent = GPTAgent()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for meetings (for demonstration)
# In a real app, you would use a database
meetings_db = {}

# Start the background scheduler
@app.on_event("startup")
def startup_event():
    scheduler.start()

@app.on_event("shutdown")
def shutdown_event():
    scheduler.stop()

# Models
class MeetingRequest(BaseModel):
    title: str
    attendees: List[str]
    duration_minutes: int
    preferred_dates: Optional[List[str]] = None
    preferred_times: Optional[List[str]] = None

class TimePredictionRequest(BaseModel):
    attendees: List[str]
    duration_minutes: int

class NLParseRequest(BaseModel):
    text: str

class MeetingResponse(BaseModel):
    meeting_id: str
    status: str
    proposed_times: List[str]
    message: str

# Routes
@app.get("/")
async def root():
    return {"message": "Welcome to Reclaim.ai API"}

@app.post("/api/schedule-meeting", response_model=MeetingResponse)
async def schedule_meeting(request: MeetingRequest):
    """
    Endpoint to initiate the meeting scheduling process.
    This will:
    1. Check calendar availability
    2. Generate email content using GPT
    3. Send emails to attendees
    4. Return proposed times
    """
    try:
        meeting_id = generate_meeting_id()
        meeting_details = request.dict()
        
        # Store meeting details (in-memory)
        meetings_db[meeting_id] = {
            "id": meeting_id,
            "status": "pending",
            "details": meeting_details,
            "responses": [],
            "created_at": datetime.now().isoformat(),
        }

        scheduler.add_meeting_request(meeting_id, meeting_details)
        
        # This is a simplified response.
        # In a real scenario, you'd wait for the scheduler to find times.
        return MeetingResponse(
            meeting_id=meeting_id,
            status="pending",
            proposed_times=["2024-01-01T10:00:00", "2024-01-01T14:00:00"], # Placeholder
            message="Meeting request is being processed."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/meetings")
async def get_meetings():
    """
    Get all scheduled meetings.
    """
    # This is a sample implementation. You'd fetch this from your DB.
    meetings_list = []
    for id, data in meetings_db.items():
        # Make the structure flat for the frontend
        meeting_item = {
            "id": id,
            "title": data['details']['title'],
            "attendees": data['details']['attendees'],
            "duration_minutes": data['details']['duration_minutes'],
            "status": data['status'],
            "start_time": data.get('start_time', 'Not scheduled yet'), # Placeholder
            "created_at": data.get('created_at')
        }
        meetings_list.append(meeting_item)
    return meetings_list

@app.post("/api/parse-request", response_model=Dict[str, Any])
async def parse_request(request: NLParseRequest):
    """
    Parses a natural language request to extract meeting details.
    """
    try:
        details = gpt_agent.parse_natural_language_request(request.text)
        if not details:
            raise HTTPException(status_code=400, detail="Could not parse the request. Please be more specific.")
        return details
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/predict-times", response_model=List[str])
async def predict_times(request: TimePredictionRequest):
    """
    Predict optimal meeting times based on attendee availability.
    """
    try:
        # Define search window (e.g., next 7 days)
        start_date = datetime.now()
        end_date = start_date + timedelta(days=7)

        # Get free/busy info for all attendees
        busy_data = calendar_handler.get_free_busy_for_attendees(
            start_date, end_date, request.attendees
        )

        if not busy_data:
            raise HTTPException(status_code=404, detail="Could not retrieve availability for attendees.")

        # Ask GPT to find the best times
        suggested_times = gpt_agent.suggest_optimal_times(
            busy_slots_by_attendee=busy_data,
            meeting_duration=request.duration_minutes,
            search_start=start_date,
            search_end=end_date
        )

        if not suggested_times:
            raise HTTPException(status_code=404, detail="AI could not find any suitable meeting times.")

        return suggested_times

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/meeting-status/{meeting_id}")
async def get_meeting_status(meeting_id: str):
    """
    Get the current status of a meeting scheduling request
    """
    # TODO: Implement status checking logic from the scheduler/db
    status = scheduler.get_meeting_status(meeting_id)
    if not status:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return status

@app.get("/api/calendar/availability")
async def get_availability():
    """
    Get the user's calendar availability
    """
    # TODO: Implement calendar availability checking
    return {
        "available_slots": []
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 