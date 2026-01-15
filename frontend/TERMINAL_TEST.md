# Terminal UI Component Test Instructions

## Setup

1. **Start the backend server**:
   ```bash
   cd backend
   source venv/bin/activate
   uvicorn main:app --reload
   ```

2. **Open the terminal UI**:
   ```bash
   cd frontend
   open terminal.html
   # Or serve with:
   python3 -m http.server 3000
   # Then visit: http://localhost:3000/terminal.html
   ```

## Features to Test

### Connection Management
- ✓ Click "Connect" button
- ✓ Status should change from red (Disconnected) to green (Connected)
- ✓ System message should confirm connection
- ✓ Connect button becomes disabled, Disconnect/Restart become enabled

### Output Display
- ✓ Terminal output appears in dark terminal window
- ✓ stdout shows in normal color (#d4d4d4)
- ✓ stderr shows in red (#ff6b6b)
- ✓ System messages show in green
- ✓ Timestamps appear for each line
- ✓ Auto-scrolling to bottom

### Input Sending
- ✓ Type message in input field
- ✓ Press Enter to send
- ✓ Input appears in terminal with blue color
- ✓ Input field clears after sending
- ✓ Message sent to Claude Code process

### Latency
- ✓ Check browser console for latency measurements
- ✓ Target: <500ms round-trip time
- ✓ Actual latency logged on each message

### Controls
- ✓ Disconnect button stops WebSocket
- ✓ Restart button restarts Claude Code process
- ✓ Clear button clears terminal output

### Styling
- ✓ Monospace font (Courier New)
- ✓ Dark background (#000 terminal, #1e1e1e body)
- ✓ Proper color coding for different message types
- ✓ Responsive layout
- ✓ Custom scrollbar styling

## Expected Behavior

1. **On Connect**:
   - WebSocket connects to `ws://localhost:8000/ws/terminal/default-session`
   - Terminal manager spawns Claude Code process
   - Status message confirms startup

2. **On Input**:
   - Input displayed locally immediately
   - Sent via WebSocket with JSON: `{"type": "input", "data": "..."}`
   - Response streamed back in real-time

3. **Latency**:
   - JavaScript tracks send time
   - Logs round-trip latency to console
   - Should be <500ms for conversation

## Acceptance Criteria

All features listed above work correctly, achieving the goal of bidirectional
Claude Code communication through web UI with <500ms latency.
