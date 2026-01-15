# Fly Coding

Autonomous coding agents that work while you live.

## Overview

Fly Coding is an asynchronous agent management system that lets autonomous coding agents work independently while surfacing decisions through low-bandwidth channels (email, Apple Watch) that fit into your life.

**Core insight:** The agent does the work and comes to you when it needs something, not the other way around.

## Project Structure

```
fly-coding/
├── backend/              # FastAPI backend server
│   ├── main.py          # Main FastAPI application
│   └── requirements.txt # Python dependencies
├── frontend/            # Web interface
│   ├── index.html       # Main HTML file
│   ├── app.js          # Frontend JavaScript
│   └── style.css       # Styling
├── projects/           # Agent project workspaces
├── templates/          # Policy and configuration templates
└── README.md          # This file
```

## Setup Instructions

### Backend Setup

1. **Create a virtual environment** (recommended):
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server**:
   ```bash
   uvicorn main:app --reload
   ```

   The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Open the frontend**:
   ```bash
   cd frontend
   open index.html  # Or use a local web server
   ```

2. **Or use Python's built-in server**:
   ```bash
   cd frontend
   python3 -m http.server 3000
   ```

   Then visit `http://localhost:3000`

## Testing

Once both backend and frontend are running:

1. Visit the frontend in your browser
2. You should see "Hello Fly Coding" with a success message
3. This confirms the backend is connected and working

## API Endpoints

- `GET /` - Root endpoint (returns "Hello Fly Coding")
- `GET /health` - Health check endpoint

## Development

This is V0 - the tracer bullet implementation. More features coming soon:

- Terminal streaming via WebSocket
- BEADS issue management
- Email notification system
- Git integration
- Live preview
- And more!

## License

MIT
