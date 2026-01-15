# Fly Coding: Project Plan

## Overview

Fly Coding is an asynchronous agent management system that lets autonomous coding agents work independently while surfacing decisions through low-bandwidth channels (email, Apple Watch) that fit into the user's life rather than demanding constant attention.

**Core insight:** The user has already solved "coding from anywhere" with doom-coding. The new pain is different: they're still the bottleneck. The agent can work, but it keeps needing them to watch, approve, redirect. Fly Coding flips the dynamic - the agent does the work and comes to the user when it needs something, not the other way around.

---

## The Spark

"I'm grateful I can code from my phone, but it'd be nice for the agent to do more work without me having to pay attention all the time. I felt the pressure of developing projects with AI but not having the time to do so."

**Current state:** Doom coding setup where user can check on the project when they have their phone up.

**Desired state:** Get a text on Apple Watch where the agent asks a question and user can say yes or try again. Build projects and check on the output while going about the day.

---

## Pain Statement

"I want to build side projects with AI agents, but I don't have continuous blocks of time to supervise them. And when I step away, I lose track of how the codebase is evolving - not because I distrust the agent, but because there's no good way to visualize progress without diving back into the terminal and reading through everything."

**Core tension:** Fragmented time + opaque progress = abandoned projects

---

## Persona: "Fragmented Builder"

### Who they are
- Technical enough to code with AI assistance and direct agents, but not a software engineering background
- Learns quickly; needs concepts explained when they come up, not assumed
- Busy with a primary commitment (MBA, startup, family) that fragments their day
- Has side project ambitions but keeps stalling because the overhead of "getting back into context" is too high

### Their toolkit
- Has a doom coding setup - can SSH into their machine via Claude Code on phone when needed
- Familiar with running agents in Claude Code CLI
- Comfortable with terminal, Git basics, deployment - but wouldn't call themselves a "developer"

### Their day
- Pockets of 2-5 minutes throughout (commute, waiting, between classes)
- Occasional 30-60 minute blocks but unpredictable
- Rare 2+ hour blocks for "real" coding sessions

### Their current behavior
- Starts projects with AI, loses momentum when life interrupts
- Can technically check in via doom coding but it's reactive, not proactive
- Mental model of project architecture decays quickly when away
- Returns to projects confused about what changed and why

---

## Core Architecture

### Three Pillars

1. **Control** - Policy for when agent should interrupt
2. **Communication** - Low-bandwidth decision interface (email → watch)
3. **Visibility** - Live app preview + architecture view to track progress

### Key Components

```
┌─────────────────────────────────────────────────────────────┐
│                     FLY CODING SYSTEM                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────┐     ┌─────────────┐     ┌─────────────┐   │
│  │  PLANNING   │────▶│    BEADS    │────▶│   AGENT     │   │
│  │  SUB-MODULE │     │  (Memory)   │     │  (Claude    │   │
│  │             │     │             │     │   Code)     │   │
│  └─────────────┘     └─────────────┘     └─────────────┘   │
│        │                   │                   │            │
│        ▼                   ▼                   ▼            │
│  ┌─────────────┐     ┌─────────────┐     ┌─────────────┐   │
│  │   POLICY    │     │  DASHBOARD  │     │ NOTIFICATION│   │
│  │   CONFIG    │     │  - Preview  │     │   LAYER     │   │
│  │  (Default + │     │  - Summary  │     │  (Email →   │   │
│  │   Custom)   │     │  - Arch Viz │     │   Watch)    │   │
│  └─────────────┘     │  - BEADS    │     └─────────────┘   │
│                      └─────────────┘                        │
│                            │                                │
│                            ▼                                │
│                    ┌─────────────┐                          │
│                    │ GIT SANDBOX │                          │
│                    │ (Branch per │                          │
│                    │  session)   │                          │
│                    └─────────────┘                          │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Tech Stack

```
┌─────────────────────────────────────────┐
│  FRONTEND                               │
│  - Single HTML page + vanilla JS        │
│  - Or minimal React if faster           │
│  - WebSocket for terminal streaming     │
└─────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────┐
│  BACKEND (Python)                       │
│  - FastAPI (simple, async-friendly)     │
│  - Subprocess for Claude Code           │
│  - WebSocket endpoint for terminal I/O  │
│  - SMTP send + IMAP receive for email   │
│  - File watcher for BEADS/git status    │
└─────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────┐
│  AGENT LAYER                            │
│  - Claude Code CLI                      │
│  - BEADS (bd CLI)                       │
│  - Git                                  │
│  - Dev server (Vite or similar)         │
└─────────────────────────────────────────┘
```

### File Structure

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
│   ├── index.html           # Single page
│   ├── app.js               # All UI logic
│   └── style.css            # Minimal styling
├── projects/                # Where agent projects live
│   └── (created dynamically)
├── templates/
│   ├── AGENT.md             # Default policy template
│   └── default_issues.json  # Default BEADS issues template
└── README.md
```

---

## Project Flow

### PHASE 1: Project Setup (Web App)

#### Screen 1.1: Project Hub

**Where:** Web app (Python backend controlling terminal)
**Trigger:** User opens Fly Coding app

**Full Vision:**
```
┌─────────────────────────────────────────────────────┐
│  FLY CODING                              [Settings] │
├─────────────────────────────────────────────────────┤
│                                                     │
│  YOUR PROJECTS                                      │
│                                                     │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │
│  │ Settings    │  │ Auth Flow   │  │ + New       │ │
│  │ Page        │  │             │  │   Project   │ │
│  │ ─────────── │  │ ─────────── │  │             │ │
│  │ 🟢 Running  │  │ ⏸️ Paused   │  │             │ │
│  │ 2 questions │  │             │  │             │ │
│  │ pending     │  │             │  │             │ │
│  └─────────────┘  └─────────────┘  └─────────────┘ │
│                                                     │
└─────────────────────────────────────────────────────┘
```

**Version Breakdown:**

| Feature | V0 | V1 | V2 | V3 |
|---------|----|----|----|----|
| "New Project" button | ✅ | ✅ | ✅ | ✅ |
| List existing projects | ❌ | ✅ Static | ✅ Live status | ✅ |
| Project status indicators | ❌ | ❌ | ✅ | ✅ |
| Pending questions badge | ❌ | ❌ | ✅ | ✅ |
| Settings page | ❌ | ❌ | ✅ | ✅ |
| Multiple agents per project | ❌ | ❌ | ❌ | ✅ |

---

#### Screen 1.2: Planning Conversation

**Where:** Web app with embedded terminal view
**Trigger:** User taps "+ New Project"

**Full Vision:**
```
┌─────────────────────────────────────────────────────┐
│  NEW PROJECT                              [Cancel]  │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌─────────────────────────────────────────────┐   │
│  │  TERMINAL VIEW                              │   │
│  │                                             │   │
│  │  Claude: What are you trying to build?     │   │
│  │                                             │   │
│  │  You: A settings page with toggles...      │   │
│  │                                             │   │
│  │  > [input field]                           │   │
│  │                                             │   │
│  └─────────────────────────────────────────────┘   │
│                                                     │
│  ┌─────────────────────────────────────────────┐   │
│  │  PROJECT SUMMARY (auto-updating)            │   │
│  │                                             │   │
│  │  Name: Settings Page                        │   │
│  │  Goal: User preferences management          │   │
│  │  Tech: React + SQLite                       │   │
│  └─────────────────────────────────────────────┘   │
│                                                     │
│                              [Continue to Plan →]  │
└─────────────────────────────────────────────────────┘
```

**Version Breakdown:**

| Feature | V0 | V1 | V2 | V3 |
|---------|----|----|----|----|
| Terminal I/O streaming | ✅ | ✅ | ✅ | ✅ |
| Guided planning conversation | ⚠️ Hardcoded | ✅ Full | ✅ | ✅ |
| Auto-updating summary panel | ❌ | ✅ | ✅ | ✅ |
| Cancel button | ❌ | ✅ | ✅ | ✅ |
| Save draft / resume later | ❌ | ❌ | ✅ | ✅ |

---

#### Screen 1.3: Plan Review + Architecture

**Where:** Web app
**Trigger:** Planning conversation complete

**Full Vision:**
```
┌─────────────────────────────────────────────────────┐
│  PROJECT PLAN                             [← Back]  │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ARCHITECTURE PREVIEW                               │
│  ┌─────────────────────────────────────────────┐   │
│  │  (Generated Mermaid diagram)                │   │
│  └─────────────────────────────────────────────┘   │
│                                                     │
│  PROPOSED ISSUES                      [+ Add Issue] │
│                                                     │
│  ┌─────────────────────────────────────────────┐   │
│  │ ☐ Set up component structure                │   │
│  │   Type: task | Priority: 1 | Blocks: none   │   │
│  │                              [Edit] [Delete]│   │
│  └─────────────────────────────────────────────┘   │
│                                                     │
│                          [Continue to Policy →]    │
└─────────────────────────────────────────────────────┘
```

**Version Breakdown:**

| Feature | V0 | V1 | V2 | V3 |
|---------|----|----|----|----|
| Display proposed issues | ✅ | ✅ | ✅ | ✅ |
| Delete issue | ✅ | ✅ | ✅ | ✅ |
| Add issue | ❌ | ✅ | ✅ | ✅ |
| Edit issue (inline) | ❌ | ✅ | ✅ | ✅ |
| Edit dependencies | ❌ | ✅ | ✅ | ✅ |
| Architecture diagram | ❌ | ⚠️ Basic | ✅ Full | ✅ |
| Drag to reorder | ❌ | ❌ | ✅ | ✅ |

---

#### Screen 1.4: Policy Configuration

**Where:** Web app
**Trigger:** Issues approved

**Full Vision:**
```
┌─────────────────────────────────────────────────────┐
│  AGENT POLICY                             [← Back]  │
├─────────────────────────────────────────────────────┤
│                                                     │
│  CONSULT ME WHEN:                                   │
│  ☑ Deleting or removing files                      │
│  ☑ Changing database schema                        │
│  ☑ Same error appears 3+ times                     │
│  ☑ Installing new dependencies                     │
│  ☑ Modifying authentication/security code          │
│  [+ Add custom rule]                               │
│                                                     │
│  WHEN STUCK (same error 3x):                        │
│  ○ Wait for my response                            │
│  ● Review core concepts and retry                  │
│  ○ Skip to next ready issue                        │
│                                                     │
│  NOTIFICATION: ryan@example.com                     │
│                                                     │
│                    [Create Project & Start Agent →] │
└─────────────────────────────────────────────────────┘
```

**Version Breakdown:**

| Feature | V0 | V1 | V2 | V3 |
|---------|----|----|----|----|
| Display default policy | ✅ | ✅ | ✅ | ✅ |
| Toggle policy options | ❌ | ✅ | ✅ | ✅ |
| Add custom rules | ❌ | ❌ | ✅ | ✅ |
| "When stuck" options | ❌ | ✅ | ✅ | ✅ |
| Email configuration | ⚠️ Hardcoded | ✅ | ✅ | ✅ |
| Save policy templates | ❌ | ❌ | ✅ | ✅ |

---

#### Screen 1.5: Project Creation (Background)

**Trigger:** User clicks "Create Project & Start Agent"

**What happens:**
1. Create new directory in `projects/`
2. Initialize git repo
3. Create branch `agent/[project-name]`
4. Run `bd init`
5. Create BEADS issues from approved list
6. Write policy to `AGENT.md`
7. Start Claude Code agent
8. Redirect user to Dashboard

---

### PHASE 2: Agent Execution

#### Screen 2.1: Agent Working (Background)

**Where:** Claude Code terminal on always-on laptop
**Trigger:** Project created from Phase 1

**Behavior:**
- Agent picks up first `[ready]` issue from BEADS
- Works autonomously within policy bounds
- Updates BEADS status as it progresses
- Sends notifications via web app when policy triggered

---

#### Screen 2.2: Notification (Email)

**Where:** Email sent by web app → shows on Apple Watch
**Trigger:** Agent hits policy boundary or needs input

**Email format:**
```
Subject: 🤖 Settings Page: Question

"Found two ways to handle toggle state:
A) Local storage (simpler)
B) Database (syncs across devices)

Which approach?"

Reply: A, B, or "pause"
```

**Version Breakdown:**

| Feature | V0 | V1 | V2 | V3 |
|---------|----|----|----|----|
| Send email on trigger | ✅ | ✅ | ✅ | ✅ |
| Parse reply (A/B/pause) | ✅ | ✅ | ✅ | ✅ |
| Agent receives reply | ✅ | ✅ | ✅ | ✅ |
| Multiple choice options | ⚠️ Hardcoded | ✅ Dynamic | ✅ | ✅ |
| Handle malformed replies | ❌ | ✅ | ✅ | ✅ |
| Watch-native notifications | ❌ | ❌ | ❌ | ✅ |

---

#### Screen 2.3: Stuck Notification

**Where:** Email sent by web app
**Trigger:** Error repeated 3x (per policy)

**Email format:**
```
Subject: 🤖 Settings Page: Stuck

"TypeError on line 42. Tried 3 approaches."

Based on your policy: Reviewing core concepts and retrying.
```

---

### PHASE 3: Monitoring Dashboard

#### Screen 3.1: Dashboard Home

**Where:** Web app (mobile-optimized)
**Trigger:** User taps project from Hub or opens URL

**Full Vision:**
```
┌─────────────────────────────────────────────────────┐
│  ← SETTINGS PAGE                    [Desktop View]  │
│     Branch: agent/settings-page                     │
├─────────────────────────────────────────────────────┤
│                                                     │
│  STATUS: 🟢 Working on bd-003                       │
│                                                     │
│  ┌─────────────────────────────────────────────┐   │
│  │ ⚠️ PENDING INPUT                            │   │
│  │ "Local storage or database for toggles?"   │   │
│  │    [A: Local Storage]  [B: Database]       │   │
│  │                             [Pause Agent]  │   │
│  └─────────────────────────────────────────────┘   │
│                                                     │
│  LIVE PREVIEW                                       │
│  ┌─────────────────────────────────────────────┐   │
│  │         (iframe of running app)            │   │
│  └─────────────────────────────────────────────┘   │
│                                                     │
│  TODAY'S SUMMARY                                    │
│  ✓ Created component structure                     │
│  ✓ Added three toggle components                   │
│  → Working on state management                     │
│                                                     │
│  [View Architecture]  [View BEADS]                 │
└─────────────────────────────────────────────────────┘
```

**Version Breakdown:**

| Feature | V0 | V1 | V2 | V3 |
|---------|----|----|----|----|
| Status indicator | ✅ | ✅ | ✅ | ✅ |
| Pending input section | ✅ | ✅ | ✅ | ✅ |
| Respond in UI | ✅ | ✅ | ✅ | ✅ |
| Live preview iframe | ✅ | ✅ | ✅ | ✅ |
| Auto-refresh preview | ❌ | ⚠️ Poll | ✅ WebSocket | ✅ |
| Today's summary | ⚠️ Hardcoded | ✅ From BEADS | ✅ | ✅ |
| Pause agent button | ❌ | ✅ | ✅ | ✅ |

---

#### Screen 3.2: Architecture View

**Where:** Dashboard sub-screen
**Trigger:** Tap "View Architecture"

Shows Mermaid diagram of current codebase structure with changes highlighted.

**Version Breakdown:**

| Feature | V0 | V1 | V2 | V3 |
|---------|----|----|----|----|
| Mermaid diagram | ⚠️ Hardcoded | ✅ Generated | ✅ | ✅ |
| Highlight changes | ❌ | ✅ | ✅ | ✅ |
| Changes list | ❌ | ✅ | ✅ | ✅ |
| Interactive | ❌ | ❌ | ✅ | ✅ |

---

#### Screen 3.3: BEADS View

**Where:** Dashboard sub-screen
**Trigger:** Tap "View BEADS"

Shows current issues from `bd ready` and `bd stats` - what's done, in progress, blocked.

**Version Breakdown:**

| Feature | V0 | V1 | V2 | V3 |
|---------|----|----|----|----|
| Show issues by status | ✅ | ✅ | ✅ | ✅ |
| Progress bar | ✅ | ✅ | ✅ | ✅ |
| Show blockers | ⚠️ Basic | ✅ | ✅ | ✅ |
| Dependency graph | ❌ | ❌ | ✅ | ✅ |
| Edit issues | ❌ | ❌ | ✅ | ✅ |

---

### PHASE 4: Desktop Review & Re-entry

#### Screen 4.1: Desktop Review

**Where:** Web app (optimized for laptop)
**Trigger:** Tap "Desktop View" from dashboard

**Full Vision:**
```
┌────────────────────────────────────────────────────────────────────────┐
│  SETTINGS PAGE - Desktop Review                          [← Dashboard] │
├────────────────────────────────────────────────────────────────────────┤
│                                                                        │
│  ┌─────────────────────────────┐  ┌─────────────────────────────────┐ │
│  │  LIVE DEMO                  │  │  SESSION SUMMARY                │ │
│  │  (interactive preview)      │  │  Started: 9:00 AM               │ │
│  │                             │  │  Issues closed: 3               │ │
│  │                             │  │  COMPLETED: ...                 │ │
│  │                             │  │  STUCK: ...                     │ │
│  └─────────────────────────────┘  └─────────────────────────────────┘ │
│                                                                        │
│  ┌─────────────────────────────┐  ┌─────────────────────────────────┐ │
│  │  GIT DIFF                   │  │  ARCHITECTURE                   │ │
│  │  +247 lines / -12 lines     │  │  (Mermaid diagram)              │ │
│  │  [View Full Diff]           │  │                                 │ │
│  │  [Merge to Main]            │  │                                 │ │
│  └─────────────────────────────┘  └─────────────────────────────────┘ │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │  FEEDBACK TO AGENT                                               │ │
│  │  > [text input]                              [Send & Continue]  │ │
│  └──────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────────┘
```

**Version Breakdown:**

| Feature | V0 | V1 | V2 | V3 |
|---------|----|----|----|----|
| Live demo (large) | ❌ | ✅ | ✅ | ✅ |
| Session summary | ❌ | ✅ | ✅ | ✅ |
| Git diff summary | ✅ | ✅ | ✅ | ✅ |
| View full diff | ✅ | ✅ | ✅ | ✅ |
| Merge to main | ✅ | ✅ | ✅ | ✅ |
| Architecture | ❌ | ✅ | ✅ | ✅ |
| Feedback box | ❌ | ✅ | ✅ | ✅ |
| Session playback | ❌ | ❌ | ❌ | ✅ |

---

## Flow Diagram

```
                    ┌─────────────────┐
                    │   PROJECT HUB   │
                    │   (Web App)     │
                    └────────┬────────┘
                             │
              ┌──────────────┴──────────────┐
              ▼                              ▼
     ┌─────────────────┐            ┌─────────────────┐
     │ EXISTING PROJECT│            │  + NEW PROJECT  │
     │  (→ Dashboard)  │            │                 │
     └─────────────────┘            └────────┬────────┘
                                             │
                                             ▼
                                    ┌─────────────────┐
                                    │    PLANNING     │
                                    │  CONVERSATION   │
                                    └────────┬────────┘
                                             │
                                             ▼
                                    ┌─────────────────┐
                                    │  PLAN REVIEW    │
                                    │ + Edit Issues   │
                                    └────────┬────────┘
                                             │
                                             ▼
                                    ┌─────────────────┐
                                    │     POLICY      │
                                    │  CONFIGURATION  │
                                    └────────┬────────┘
                                             │
                                             ▼
                                    ┌─────────────────┐
                                    │ CREATE PROJECT  │
                                    │ (Init BEADS,    │
                                    │  Git, Agent)    │
                                    └────────┬────────┘
                                             │
                 ┌───────────────────────────┴───────────────────────────┐
                 ▼                                                       ▼
        ┌─────────────────┐                                     ┌─────────────────┐
        │  AGENT WORKING  │◀───────────────────────────────────▶│   DASHBOARD     │
        │  (Background)   │                                     │  (Mobile)       │
        └────────┬────────┘                                     └────────┬────────┘
                 │                                                       │
                 ▼                                                       │
        ┌─────────────────┐                                              │
        │  NOTIFICATION   │                                              │
        │  (Email/Watch)  │                                              │
        └─────────────────┘                                              │
                                                                         ▼
                                                                ┌─────────────────┐
                                                                │ DESKTOP REVIEW  │
                                                                │ (Laptop)        │
                                                                └────────┬────────┘
                                                                         │
                                                                         ▼
                                                                    (loop)
```

---

## Version Summary

### V0 (Tracer Bullet)
- All screens exist
- Core loop works end-to-end
- UI is basic
- Happy path only
- Hardcoded in places

### V1 (Functional)
- Planning conversation robust
- Policy customization works
- Architecture generates from code
- Email edge cases handled
- Error states handled

### V2 (Polished)
- Multiple projects supported
- Project Hub shows status
- Save/resume drafts
- Full feedback loop
- Custom policy rules

### V3 (Scaled)
- Multiple agents per project
- Watch-native notifications
- Session history & playback
- Sharing & collaboration
- Agent templates

---

## Interface Validation Matrix (V0)

| Interface | Screen | Pass Criteria |
|-----------|--------|---------------|
| Python ↔ Terminal | 1.2 Planning | Converse through web UI |
| BEADS Integration | 1.3, 3.3 | Issues created & status updates |
| Email Notification | 2.2 | Send question, receive reply |
| Live Preview | 3.1 | Hello world visible in iframe |
| Mermaid Generation | 3.2 | Hardcoded diagram renders |
| Policy Injection | 2.1 | Agent asks at right time |
| Git Sandbox | 4.1 | Branch, diff, merge works |

---

## Definition of Done (V0)

- [ ] Can type in web terminal, see Claude Code respond
- [ ] Can see proposed issues, delete them, create project
- [ ] Agent starts working on branch (not main)
- [ ] Agent sends email when it needs input
- [ ] Reply to email is received and agent continues
- [ ] Live preview shows in dashboard
- [ ] Architecture diagram renders (hardcoded)
- [ ] BEADS status updates visible
- [ ] Can view diff and merge from web UI
