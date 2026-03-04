# Reclaim.ai

An AI-powered meeting scheduling assistant that automates calendar coordination and meeting scheduling.

## Features

- Google Calendar integration
- AI-powered email generation and response parsing
- Automated meeting scheduling and conflict resolution
- Real-time availability tracking
- Email-based coordination

## Tech Stack

- Backend: Python (FastAPI)
- Frontend: React
- AI: OpenAI GPT-4
- Calendar: Google Calendar API
- Email: Gmail API
- Database: SQLite

## Setup

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up environment variables in `.env`:
   ```
   OPENAI_API_KEY=your_openai_api_key
   GOOGLE_CLIENT_ID=your_google_client_id
   GOOGLE_CLIENT_SECRET=your_google_client_secret
   ```
5. Run the backend:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```
6. Run the frontend:
   ```bash
   cd frontend
   npm install
   npm start
   ```

## Project Structure

```
calendar_concierge/
├── backend/
│   ├── main.py                  # FastAPI app
│   ├── calendar_handler.py      # Google Calendar logic
│   ├── email_handler.py         # Email API integration
│   ├── gpt_agent.py             # Handles prompt generation/parsing
│   ├── scheduler.py             # Checks for responses and updates meetings
│   └── utils.py
├── frontend/
│   ├── App.jsx
│   ├── components/
│   └── api/
├── .env                         # API keys and secrets
└── requirements.txt
```

## License

MIT 