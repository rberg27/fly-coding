# Fly Coding: Agent Build Prompt

## Project Overview

You are building **Fly Coding**, an asynchronous agent management system that lets autonomous coding agents work independently while surfacing decisions through low-bandwidth channels (email, Apple Watch) that fit into the user's life.

**Core insight:** The user has already solved "coding from anywhere" with doom-coding. Fly Coding flips the dynamic - the agent does the work and comes to the user when it needs something, not the other way around.

**Pain solved:** "I want to build side projects with AI agents, but I don't have continuous blocks of time to supervise them. And when I step away, I lose track of how the codebase is evolving."

---

## Tech Stack

- **Frontend:** HTML + vanilla JS (or minimal React), WebSocket for terminal streaming
- **Backend:** Python FastAPI, subprocess for Claude Code, SMTP/IMAP for email
- **Agent Layer:** Claude Code CLI, BEADS (bd CLI), Git, Vite dev server

## File Structure

```
fly-coding/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── terminal.py          # Claude Code subprocess control
│   ├── beads.py             # BEADS read/write
│   ├── email_notify.py      # Send/receive emails
│   ├── git_ops.py           # Branch/diff/merge
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
├── projects/                # Where agent projects live
├── templates/
│   ├── AGENT.md             # Default policy template
│   └── default_issues.json
└── README.md
```

---

## Build Strategy

Use the **Tracer Bullet** approach: build the thinnest possible end-to-end slice that touches every technical interface. All screens exist from V0, but with minimal functionality. Each version adds depth.

---

## BEADS Issues

### EPIC: Fly Coding MVP

All issues below should be created as children of this epic.

---

## V0 - TRACER BULLET

Goal: Prove all technical interfaces work end-to-end. Happy path only, basic UI, hardcoded where needed.

### Infrastructure

```
bd-001: Set up project structure and dependencies
Type: task | Priority: 1 | Blocks: none
Description:
- Create file structure as specified above
- Initialize FastAPI backend with requirements.txt
- Create minimal frontend HTML/JS/CSS files
- Add README with setup instructions
Acceptance: Can run `uvicorn main:app` and see "Hello Fly Coding" at localhost
```

```
bd-002: Configure development environment
Type: task | Priority: 1 | Blocks: bd-001
Description:
- Set up .env file for configuration (email, paths)
- Add .gitignore
- Create projects/ directory with .gitkeep
- Add CORS middleware for local development
Acceptance: Frontend can make requests to backend without CORS errors
```

### Terminal Control (Critical Interface #1)

```
bd-003: Implement Python subprocess control for Claude Code
Type: task | Priority: 1 | Blocks: bd-002
Description:
- Create terminal.py with subprocess management
- Spawn Claude Code process
- Capture stdout/stderr in real-time
- Send stdin programmatically
- Handle process lifecycle (start, stop, restart)
Acceptance: Can programmatically start Claude Code and send/receive messages
```

```
bd-004: Create WebSocket endpoint for terminal streaming
Type: task | Priority: 1 | Blocks: bd-003
Description:
- Add WebSocket endpoint to FastAPI
- Stream terminal output to connected clients
- Accept input from clients and pipe to subprocess
- Handle connection/disconnection gracefully
Acceptance: Can connect via WebSocket and have bidirectional terminal communication
```

```
bd-005: Build terminal UI component
Type: task | Priority: 1 | Blocks: bd-004
Description:
- Create terminal display area in frontend
- Connect to WebSocket
- Display streaming output
- Add input field for sending commands
- Basic styling (monospace font, dark background)
Acceptance: Can have conversation with Claude Code through web UI with <500ms latency
```

### BEADS Integration (Critical Interface #2)

```
bd-006: Implement BEADS read operations
Type: task | Priority: 1 | Blocks: bd-002
Description:
- Create beads.py module
- Parse .beads/issues.jsonl
- Run `bd` commands and capture output
- Create Python data structures for issues
Acceptance: Can read BEADS issues and return as JSON to frontend
```

```
bd-007: Implement BEADS write operations
Type: task | Priority: 1 | Blocks: bd-006
Description:
- Create issues via `bd create` command
- Update issue status via `bd update`
- Initialize new BEADS database via `bd init`
Acceptance: Can create and modify BEADS issues programmatically
```

```
bd-008: Create API endpoints for BEADS
Type: task | Priority: 1 | Blocks: bd-007
Description:
- GET /api/beads/issues - list all issues
- POST /api/beads/issues - create issue
- DELETE /api/beads/issues/{id} - delete issue
- GET /api/beads/stats - get progress stats
Acceptance: Frontend can CRUD BEADS issues via REST API
```

### Email Notification (Critical Interface #3)

```
bd-009: Implement email sending
Type: task | Priority: 1 | Blocks: bd-002
Description:
- Create email_notify.py module
- Configure SMTP (use environment variables)
- Send formatted emails with options (A/B/pause)
- Template for question emails
Acceptance: Can send test email and receive it
```

```
bd-010: Implement email reply parsing
Type: task | Priority: 1 | Blocks: bd-009
Description:
- Set up IMAP polling or webhook receiver
- Parse incoming emails for replies
- Extract single-word responses (A, B, pause, wait)
- Store pending questions and match replies
Acceptance: Can send email, reply from phone, and log parsed response
```

```
bd-011: Connect email system to agent flow
Type: task | Priority: 1 | Blocks: bd-010
Description:
- Create endpoint to trigger question email
- Create endpoint to check for replies
- Store question/answer state
- Signal agent when reply received
Acceptance: Full round-trip from question to parsed reply in <60 seconds
```

### Policy Injection (Critical Interface #4)

```
bd-012: Create default policy template
Type: task | Priority: 1 | Blocks: bd-002
Description:
- Create templates/AGENT.md with default policy
- Include: consult rules, stuck behavior, notification settings
- Format for Claude Code to parse and follow
Acceptance: AGENT.md template exists and is readable
```

```
bd-013: Test policy injection with Claude Code
Type: task | Priority: 2 | Blocks: bd-012, bd-003
Description:
- Start agent with policy in AGENT.md
- Create test scenario that triggers policy rule
- Verify agent asks question instead of proceeding
- Test multiple policy rules
Acceptance: Agent follows policy rules 95%+ of the time across 10 test scenarios
```

### Git Sandbox (Critical Interface #5)

```
bd-014: Implement Git operations module
Type: task | Priority: 1 | Blocks: bd-002
Description:
- Create git_ops.py module
- Initialize git repo
- Create/switch branches
- Get diff summary (files changed, lines)
- Merge branch to main
Acceptance: Can programmatically manage git branches and merges
```

```
bd-015: Create API endpoints for Git operations
Type: task | Priority: 1 | Blocks: bd-014
Description:
- POST /api/git/init - initialize repo
- POST /api/git/branch - create branch
- GET /api/git/diff - get diff summary
- POST /api/git/merge - merge to main
Acceptance: Frontend can trigger git operations via API
```

### Live Preview (Critical Interface #6)

```
bd-016: Implement dev server management
Type: task | Priority: 2 | Blocks: bd-002
Description:
- Start Vite/similar dev server for project
- Expose on predictable port
- Handle server lifecycle (start, stop, restart)
Acceptance: Can start dev server and access preview at localhost:PORT
```

```
bd-017: Create preview iframe endpoint
Type: task | Priority: 2 | Blocks: bd-016
Description:
- Serve preview URL to frontend
- Handle iframe embedding
- Add manual refresh capability
Acceptance: Can see live app preview in dashboard iframe
```

### Mermaid Generation (Critical Interface #7)

```
bd-018: Create hardcoded architecture diagram
Type: task | Priority: 3 | Blocks: bd-002
Description:
- Create static Mermaid diagram for V0
- Add Mermaid renderer to frontend
- Display diagram in architecture view
Acceptance: Hardcoded "App → HelloWorld" diagram renders in UI
```

### Screen 1.1: Project Hub (V0)

```
bd-019: Create Project Hub screen
Type: task | Priority: 1 | Blocks: bd-005
Description:
- Create basic landing page
- Add "Start New Project" button
- Route to planning screen on click
Acceptance: Can click button and navigate to planning screen
```

### Screen 1.2: Planning Conversation (V0)

```
bd-020: Create Planning screen with terminal
Type: task | Priority: 1 | Blocks: bd-005, bd-019
Description:
- Create planning screen layout
- Embed terminal component
- Hardcode simple planning flow (ask what to build)
- Add "Continue to Plan" button
Acceptance: Can have basic conversation and proceed to plan review
```

### Screen 1.3: Plan Review (V0)

```
bd-021: Create Plan Review screen
Type: task | Priority: 1 | Blocks: bd-008, bd-020
Description:
- Create plan review layout
- Display hardcoded 2 issues (setup + build)
- Add delete button for each issue
- Add "Continue to Policy" button
Acceptance: Can see issues, delete them, proceed to policy
```

### Screen 1.4: Policy Configuration (V0)

```
bd-022: Create Policy screen
Type: task | Priority: 1 | Blocks: bd-012, bd-021
Description:
- Create policy screen layout
- Display default policy as text (read-only)
- Show hardcoded email address
- Add "Create Project & Start Agent" button
Acceptance: Can view policy and trigger project creation
```

### Screen 1.5: Project Creation (V0)

```
bd-023: Implement project creation flow
Type: task | Priority: 1 | Blocks: bd-007, bd-014, bd-015, bd-022
Description:
- Create project directory
- Initialize git repo and branch
- Run bd init
- Create BEADS issues from list
- Write AGENT.md with policy
- Start Claude Code agent
- Redirect to dashboard
Acceptance: Full project creation works and agent starts
```

### Screen 2.1-2.3: Agent + Notifications (V0)

```
bd-024: Implement agent question trigger
Type: task | Priority: 2 | Blocks: bd-011, bd-023
Description:
- Hardcode agent to ask question after first issue
- Trigger email notification
- Wait for reply before continuing
Acceptance: Agent sends question email during execution
```

### Screen 3.1: Dashboard Home (V0)

```
bd-025: Create Dashboard screen
Type: task | Priority: 1 | Blocks: bd-008, bd-017, bd-023
Description:
- Create dashboard layout
- Show status indicator (running/paused)
- Show pending input section (if question waiting)
- Add response buttons (A/B)
- Embed live preview iframe
- Show BEADS progress (X/Y complete)
- Add "Desktop View" button
Acceptance: Can see status, respond to questions, view preview
```

### Screen 3.2: Architecture View (V0)

```
bd-026: Create Architecture screen
Type: task | Priority: 2 | Blocks: bd-018, bd-025
Description:
- Create architecture sub-screen
- Render hardcoded Mermaid diagram
- Add back navigation
Acceptance: Can view architecture diagram
```

### Screen 3.3: BEADS View (V0)

```
bd-027: Create BEADS View screen
Type: task | Priority: 1 | Blocks: bd-008, bd-025
Description:
- Create BEADS sub-screen
- Show issues grouped by status
- Show progress bar
- Add back navigation
Acceptance: Can view BEADS status
```

### Screen 4.1: Desktop Review (V0)

```
bd-028: Create Desktop Review screen
Type: task | Priority: 1 | Blocks: bd-015, bd-025
Description:
- Create desktop review layout
- Show git diff summary (+X lines / -Y lines)
- Add "View Full Diff" button (opens in new tab/terminal)
- Add "Merge to Main" button
- Add back navigation
Acceptance: Can view diff and merge branch
```

### V0 Integration

```
bd-029: End-to-end V0 integration test
Type: task | Priority: 1 | Blocks: bd-024, bd-025, bd-026, bd-027, bd-028
Description:
- Test complete flow: hub → plan → review → policy → create → dashboard → desktop
- Verify all interfaces work
- Document any issues
- Create demo video/screenshots
Acceptance: Can complete full tracer bullet flow with hello world project
```

---

## V1 - FUNCTIONAL

Goal: Make each screen fully functional. Robust planning, real-time updates, error handling.

### Planning Conversation

```
bd-030: Implement full planning conversation framework
Type: feature | Priority: 1 | Blocks: bd-029
Description:
- Create guided conversation flow (spark, pain, persona, features)
- Parse conversation to extract project details
- Generate appropriate BEADS issues based on conversation
- Auto-update summary panel during conversation
Acceptance: Planning conversation generates relevant issues for any project type
```

```
bd-031: Add cancel and error handling to planning
Type: task | Priority: 2 | Blocks: bd-030
Description:
- Add cancel button that returns to hub
- Handle terminal disconnection gracefully
- Show error states in UI
Acceptance: Can cancel planning and recover from errors
```

### Plan Review

```
bd-032: Implement issue editing
Type: feature | Priority: 1 | Blocks: bd-029
Description:
- Add inline edit for issue title
- Add edit for issue type, priority
- Add dependency editing (blocked by)
- Add "Add Issue" button
Acceptance: Can fully edit issues before creation
```

```
bd-033: Generate architecture diagram from plan
Type: feature | Priority: 2 | Blocks: bd-029
Description:
- Parse planned structure from conversation
- Generate Mermaid diagram of proposed architecture
- Display in plan review screen
Acceptance: Architecture diagram reflects planned project structure
```

### Policy Configuration

```
bd-034: Implement policy customization UI
Type: feature | Priority: 1 | Blocks: bd-029
Description:
- Add checkboxes for policy options
- Implement "when stuck" radio buttons
- Add email configuration field
- Save customized policy to AGENT.md
Acceptance: Can customize all policy options before project creation
```

### Project Hub

```
bd-035: Display existing projects
Type: feature | Priority: 1 | Blocks: bd-029
Description:
- Scan projects/ directory
- Display project cards with names
- Link to dashboard for each project
Acceptance: Can see and access existing projects from hub
```

### Dashboard

```
bd-036: Implement real-time dashboard updates
Type: feature | Priority: 1 | Blocks: bd-029
Description:
- Poll or WebSocket for BEADS changes
- Update status indicator in real-time
- Update progress automatically
- Show new pending questions immediately
Acceptance: Dashboard reflects agent progress within 5 seconds
```

```
bd-037: Implement pause agent functionality
Type: feature | Priority: 2 | Blocks: bd-029
Description:
- Add "Pause Agent" button
- Signal agent to pause gracefully
- Update status to paused
- Add "Resume" button
Acceptance: Can pause and resume agent from dashboard
```

```
bd-038: Generate architecture from codebase
Type: feature | Priority: 2 | Blocks: bd-029
Description:
- Scan project file structure
- Parse imports/dependencies
- Generate Mermaid diagram of current architecture
- Highlight new/changed files
Acceptance: Architecture diagram reflects actual codebase
```

### Email Notifications

```
bd-039: Support dynamic multiple choice options
Type: feature | Priority: 1 | Blocks: bd-029
Description:
- Allow agent to specify options (not just A/B)
- Format email with dynamic options
- Parse replies for any valid option
Acceptance: Agent can ask questions with custom options
```

```
bd-040: Handle malformed email replies
Type: task | Priority: 2 | Blocks: bd-029
Description:
- Detect invalid replies
- Send clarification email
- Log for debugging
- Default to safe behavior (pause)
Acceptance: System handles typos and invalid replies gracefully
```

### Desktop Review

```
bd-041: Add live demo to desktop review
Type: feature | Priority: 1 | Blocks: bd-029
Description:
- Add larger iframe for live demo
- Make interactive (can click around)
- Add refresh button
Acceptance: Can interact with live demo in desktop view
```

```
bd-042: Add session summary to desktop review
Type: feature | Priority: 1 | Blocks: bd-029
Description:
- Track session start time, runtime
- Count issues closed/opened
- List completed tasks
- List stuck tasks with errors
- List discovered issues
Acceptance: Session summary accurately reflects agent work
```

```
bd-043: Implement feedback to agent
Type: feature | Priority: 1 | Blocks: bd-029
Description:
- Add feedback text box
- On submit, update AGENT.md with feedback
- Optionally create new BEADS issue
- Signal agent to incorporate feedback
Acceptance: Can give feedback that agent incorporates
```

### Architecture in Desktop Review

```
bd-044: Add architecture panel to desktop review
Type: feature | Priority: 2 | Blocks: bd-038
Description:
- Show current architecture diagram
- Position alongside other panels
Acceptance: Can view architecture in desktop review layout
```

---

## V2 - POLISHED

Goal: Multiple projects, draft saving, full feedback loop, custom policies.

### Project Hub

```
bd-045: Show live project status in hub
Type: feature | Priority: 1 | Blocks: bd-035
Description:
- Display running/paused/complete status
- Show pending questions count as badge
- Show last activity time
- Auto-refresh status
Acceptance: Hub shows real-time status for all projects
```

```
bd-046: Add settings page
Type: feature | Priority: 2 | Blocks: bd-035
Description:
- Global email configuration
- Default policy settings
- Theme preferences
Acceptance: Can configure global settings
```

### Planning

```
bd-047: Save and resume draft projects
Type: feature | Priority: 1 | Blocks: bd-030
Description:
- Auto-save conversation progress
- Show drafts in hub
- Resume from where left off
Acceptance: Can close browser and resume planning later
```

### Policy

```
bd-048: Add custom policy rules
Type: feature | Priority: 1 | Blocks: bd-034
Description:
- Add "+ Add custom rule" button
- Text input for custom rule
- Save custom rules to AGENT.md
Acceptance: Can add arbitrary policy rules
```

```
bd-049: Save and reuse policy templates
Type: feature | Priority: 2 | Blocks: bd-048
Description:
- Save current policy as template
- List saved templates
- Apply template to new project
Acceptance: Can reuse policy configurations across projects
```

### Dashboard

```
bd-050: Implement WebSocket real-time updates
Type: feature | Priority: 1 | Blocks: bd-036
Description:
- Replace polling with WebSocket
- Push updates immediately
- Handle reconnection
Acceptance: Dashboard updates instantly, not on poll interval
```

```
bd-051: Add reply timeout handling
Type: feature | Priority: 2 | Blocks: bd-040
Description:
- Configure timeout for replies
- Send reminder email after timeout
- Auto-apply default action if no reply
Acceptance: System handles unresponsive user gracefully
```

### Architecture

```
bd-052: Make architecture diagram interactive
Type: feature | Priority: 2 | Blocks: bd-038
Description:
- Click component to view file
- Highlight on hover
- Show file path tooltip
Acceptance: Can click diagram to explore code
```

### Plan Review

```
bd-053: Drag to reorder issues
Type: feature | Priority: 2 | Blocks: bd-032
Description:
- Implement drag-and-drop
- Auto-update priorities
- Visual feedback during drag
Acceptance: Can reorder issues by dragging
```

### BEADS View

```
bd-054: Show dependency graph visualization
Type: feature | Priority: 2 | Blocks: bd-027
Description:
- Render issues as graph nodes
- Show blocking relationships as edges
- Highlight critical path
Acceptance: Can visualize issue dependencies
```

```
bd-055: Edit issues from BEADS view
Type: feature | Priority: 2 | Blocks: bd-054
Description:
- Click issue to edit
- Update BEADS in place
- Reflect changes in agent
Acceptance: Can modify issues while agent is running
```

---

## V3 - SCALED

Goal: Multiple agents, watch-native notifications, session history, collaboration.

### Multiple Agents

```
bd-056: Support multiple agents per project
Type: feature | Priority: 1 | Blocks: V2 complete
Description:
- Spawn multiple Claude Code processes
- Each works on different issues
- Coordinate via BEADS
- Prevent conflicts
Acceptance: Two agents can work on same project simultaneously
```

```
bd-057: Agent coordination UI
Type: feature | Priority: 1 | Blocks: bd-056
Description:
- Show each agent's current task
- Allow pausing individual agents
- Show combined progress
Acceptance: Can monitor and control multiple agents
```

### Watch-Native Notifications

```
bd-058: Implement push notifications
Type: feature | Priority: 2 | Blocks: V2 complete
Description:
- Replace email with push notification service
- iOS/watchOS notification support
- Quick reply from notification
Acceptance: Questions appear as native notifications
```

### Session History

```
bd-059: Record session history
Type: feature | Priority: 2 | Blocks: V2 complete
Description:
- Log all agent actions with timestamps
- Store summaries for each session
- Link to git commits
Acceptance: Can see history of all agent sessions
```

```
bd-060: Session playback
Type: feature | Priority: 3 | Blocks: bd-059
Description:
- Replay session actions
- Show code changes over time
- Step through timeline
Acceptance: Can watch how agent built the project
```

### Collaboration

```
bd-061: Share project with others
Type: feature | Priority: 3 | Blocks: V2 complete
Description:
- Generate shareable link
- Read-only dashboard access
- Optional: collaborative editing
Acceptance: Can share project progress with team members
```

### Agent Templates

```
bd-062: Create and use agent templates
Type: feature | Priority: 3 | Blocks: V2 complete
Description:
- Save project setup as template
- Include policy, issue structure, architecture
- Quick-start new projects from template
Acceptance: Can create new project from template in one click
```

### Analytics

```
bd-063: Add project analytics
Type: feature | Priority: 3 | Blocks: bd-059
Description:
- Track time to completion
- Issues completed per day
- Common stuck patterns
- Agent efficiency metrics
Acceptance: Can view analytics dashboard for project
```

---

## Issue Summary by Version

### V0 (Tracer Bullet): 29 issues
- Infrastructure: bd-001, bd-002
- Terminal Control: bd-003, bd-004, bd-005
- BEADS Integration: bd-006, bd-007, bd-008
- Email Notification: bd-009, bd-010, bd-011
- Policy Injection: bd-012, bd-013
- Git Sandbox: bd-014, bd-015
- Live Preview: bd-016, bd-017
- Mermaid: bd-018
- Screens: bd-019 through bd-028
- Integration: bd-029

### V1 (Functional): 15 issues
- Planning: bd-030, bd-031
- Plan Review: bd-032, bd-033
- Policy: bd-034
- Hub: bd-035
- Dashboard: bd-036, bd-037, bd-038
- Email: bd-039, bd-040
- Desktop Review: bd-041, bd-042, bd-043, bd-044

### V2 (Polished): 11 issues
- Hub: bd-045, bd-046
- Planning: bd-047
- Policy: bd-048, bd-049
- Dashboard: bd-050, bd-051
- Architecture: bd-052
- Plan Review: bd-053
- BEADS View: bd-054, bd-055

### V3 (Scaled): 8 issues
- Multiple Agents: bd-056, bd-057
- Watch Notifications: bd-058
- Session History: bd-059, bd-060
- Collaboration: bd-061
- Templates: bd-062
- Analytics: bd-063

**Total: 63 issues**

---

## Getting Started

1. Initialize BEADS: `bd init`
2. Create the epic: `bd create "Fly Coding MVP" epic 1`
3. Create V0 issues as children of the epic
4. Start with bd-001 (project structure)
5. Follow dependency order

The agent should use `bd ready` to find the next task and `bd close` when complete.

---

## Success Criteria

**V0 Complete When:**
- [ ] Can type in web terminal, see Claude Code respond
- [ ] Can see proposed issues, delete them, create project
- [ ] Agent starts working on branch (not main)
- [ ] Agent sends email when it needs input
- [ ] Reply to email is received and agent continues
- [ ] Live preview shows in dashboard
- [ ] Architecture diagram renders (hardcoded)
- [ ] BEADS status updates visible
- [ ] Can view diff and merge from web UI
