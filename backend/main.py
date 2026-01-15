from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, List, Optional
from pydantic import BaseModel
import json
import asyncio
import os
from terminal import TerminalManager
from beads import BeadsManager, Issue, BeadsStats
from git_ops import GitManager
from email_notify import EmailNotifier
from project_manager import ProjectManager

app = FastAPI(title="Fly Coding")

# CORS middleware for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Will be configured via .env in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# WebSocket Connection Manager
class ConnectionManager:
    """Manages WebSocket connections for terminal streaming."""

    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.terminal_managers: Dict[str, TerminalManager] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_message(self, message: dict, websocket: WebSocket):
        """Send a JSON message to a specific client."""
        await websocket.send_json(message)

    async def broadcast(self, message: dict):
        """Broadcast a message to all connected clients."""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass  # Client may have disconnected

    def get_terminal(self, session_id: str, working_dir: str = "/tmp/fly-coding-session") -> TerminalManager:
        """Get or create a terminal manager for a session."""
        if session_id not in self.terminal_managers:
            self.terminal_managers[session_id] = TerminalManager(
                working_dir=working_dir,
                claude_code_path="claude"
            )
        return self.terminal_managers[session_id]

    async def cleanup_terminal(self, session_id: str):
        """Clean up a terminal manager."""
        if session_id in self.terminal_managers:
            terminal = self.terminal_managers[session_id]
            if terminal.is_running:
                await terminal.stop()
            del self.terminal_managers[session_id]


manager = ConnectionManager()

# BEADS Manager
# Get project directory from environment or use parent directory
project_dir = os.getenv("PROJECTS_DIR", "../")
beads_manager = BeadsManager(project_dir=os.path.abspath(project_dir))

# Email Notifier
email_notifier = EmailNotifier()

# Project Manager
projects_dir = os.getenv("PROJECTS_DIR", "../projects")
project_manager = ProjectManager(projects_dir=os.path.abspath(projects_dir))


# Request/Response Models for BEADS API
class CreateIssueRequest(BaseModel):
    title: str
    type: str = "task"
    priority: int = 2
    description: Optional[str] = None


class UpdateIssueRequest(BaseModel):
    status: Optional[str] = None
    priority: Optional[int] = None
    assignee: Optional[str] = None


# Request/Response Models for Git API
class InitRepoRequest(BaseModel):
    repo_path: str
    initial_branch: str = "main"


class CreateBranchRequest(BaseModel):
    repo_path: str
    branch_name: str
    from_branch: Optional[str] = None


class MergeBranchRequest(BaseModel):
    repo_path: str
    branch_name: str
    into_branch: str = "main"
    no_ff: bool = True


# Request/Response Models for Email API
class SendQuestionRequest(BaseModel):
    question: str
    options: List[str]
    context: Optional[str] = None
    project_name: Optional[str] = None


# Request/Response Models for Project API
class CreateProjectRequest(BaseModel):
    project_name: str
    description: str
    email: str
    issues: Optional[List[Dict]] = None
    tech_stack: Optional[str] = None


@app.get("/")
async def root():
    return {"message": "Hello Fly Coding"}


@app.get("/health")
async def health():
    return {"status": "ok"}


# ==================== BEADS API Endpoints ====================

@app.get("/api/beads/issues", response_model=List[Issue])
async def list_issues(
    status: Optional[str] = None,
    priority: Optional[int] = None,
    issue_type: Optional[str] = None,
    assignee: Optional[str] = None,
    limit: Optional[int] = 50
):
    """
    List BEADS issues with optional filtering.

    - **status**: Filter by status (open, in_progress, blocked, closed)
    - **priority**: Filter by priority (0-4)
    - **issue_type**: Filter by type (bug, feature, task, epic, chore)
    - **assignee**: Filter by assignee
    - **limit**: Maximum number of results (default: 50)
    """
    try:
        issues = beads_manager.list_issues(
            status=status,
            priority=priority,
            issue_type=issue_type,
            assignee=assignee,
            limit=limit
        )
        return issues
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/beads/issues/{issue_id}", response_model=Issue)
async def get_issue(issue_id: str):
    """Get a specific issue by ID."""
    try:
        issue = beads_manager.get_issue(issue_id)
        if not issue:
            raise HTTPException(status_code=404, detail="Issue not found")
        return issue
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/beads/issues")
async def create_issue(request: CreateIssueRequest):
    """Create a new BEADS issue."""
    try:
        issue_id = beads_manager.create_issue(
            title=request.title,
            issue_type=request.type,
            priority=request.priority,
            description=request.description
        )

        if not issue_id:
            raise HTTPException(status_code=500, detail="Failed to create issue")

        return {"id": issue_id, "message": "Issue created successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/beads/issues/{issue_id}")
async def update_issue(issue_id: str, request: UpdateIssueRequest):
    """Update an existing BEADS issue."""
    try:
        success = beads_manager.update_issue(
            issue_id=issue_id,
            status=request.status,
            priority=request.priority,
            assignee=request.assignee
        )

        if not success:
            raise HTTPException(status_code=500, detail="Failed to update issue")

        return {"message": "Issue updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/beads/issues/{issue_id}")
async def delete_issue(issue_id: str, reason: Optional[str] = None):
    """Close/delete a BEADS issue."""
    try:
        success = beads_manager.close_issue(issue_id, reason=reason)

        if not success:
            raise HTTPException(status_code=500, detail="Failed to close issue")

        return {"message": "Issue closed successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/beads/stats", response_model=BeadsStats)
async def get_stats():
    """Get statistics about BEADS issues."""
    try:
        stats = beads_manager.get_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/beads/ready", response_model=List[Issue])
async def get_ready_issues():
    """Get issues that are ready to work on (no blockers)."""
    try:
        ready = beads_manager.get_ready_issues()
        return ready
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Git API Endpoints ====================

@app.post("/api/git/init")
async def init_repo(request: InitRepoRequest):
    """
    Initialize a new Git repository.

    - **repo_path**: Path to the repository directory
    - **initial_branch**: Name of the initial branch (default: "main")
    """
    try:
        git = GitManager(request.repo_path)
        success = git.init_repo(initial_branch=request.initial_branch)

        if not success:
            raise HTTPException(status_code=500, detail="Failed to initialize repository")

        return {
            "message": "Repository initialized successfully",
            "repo_path": request.repo_path,
            "initial_branch": request.initial_branch
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/git/branch")
async def create_branch(request: CreateBranchRequest):
    """
    Create a new Git branch.

    - **repo_path**: Path to the repository directory
    - **branch_name**: Name of the new branch
    - **from_branch**: Base branch to create from (optional)
    """
    try:
        git = GitManager(request.repo_path)

        # Create and switch to the new branch
        success = git.switch_branch(request.branch_name, create=True)

        if not success:
            raise HTTPException(status_code=500, detail="Failed to create branch")

        return {
            "message": "Branch created successfully",
            "branch_name": request.branch_name,
            "current_branch": git.get_current_branch()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/git/diff")
async def get_diff(
    repo_path: str,
    base_branch: Optional[str] = None,
    target_branch: Optional[str] = None
):
    """
    Get diff summary between branches or working directory.

    - **repo_path**: Path to the repository directory
    - **base_branch**: Base branch to compare against (e.g., "main")
    - **target_branch**: Target branch to compare (defaults to current branch)
    """
    try:
        git = GitManager(repo_path)
        diff = git.get_diff_summary(base_branch=base_branch, target_branch=target_branch)

        return {
            "diff": diff,
            "repo_path": repo_path,
            "base_branch": base_branch,
            "target_branch": target_branch or git.get_current_branch()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/git/merge")
async def merge_branch(request: MergeBranchRequest):
    """
    Merge a branch into another branch.

    - **repo_path**: Path to the repository directory
    - **branch_name**: Branch to merge from
    - **into_branch**: Branch to merge into (default: "main")
    - **no_ff**: Use --no-ff flag to always create merge commit (default: True)
    """
    try:
        git = GitManager(request.repo_path)
        success, message = git.merge_branch(
            branch_name=request.branch_name,
            into_branch=request.into_branch,
            no_ff=request.no_ff
        )

        if not success:
            raise HTTPException(status_code=500, detail=message)

        return {
            "message": message,
            "branch_name": request.branch_name,
            "into_branch": request.into_branch
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Email API Endpoints ====================

@app.post("/api/email/question")
async def send_question(request: SendQuestionRequest):
    """
    Send a question email to the user.

    - **question**: The question to ask
    - **options**: List of option labels (e.g., ['A: Option 1', 'B: Option 2', 'pause'])
    - **context**: Optional context or background information
    - **project_name**: Optional project name
    """
    try:
        success, question_id = email_notifier.send_question_email(
            question=request.question,
            options=request.options,
            context=request.context,
            project_name=request.project_name
        )

        if not success:
            raise HTTPException(status_code=500, detail="Failed to send email")

        return {
            "message": "Question email sent successfully",
            "question_id": question_id,
            "question": request.question,
            "options": request.options
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/email/replies")
async def check_replies(mark_as_read: bool = True):
    """
    Check for email replies.

    - **mark_as_read**: Whether to mark checked emails as read (default: True)

    Returns list of replies with matched questions.
    """
    try:
        replies = email_notifier.check_for_replies(mark_as_read=mark_as_read)

        # Match replies to questions
        matched_replies = []
        for reply in replies:
            if reply["question_id"]:
                question = email_notifier.match_reply_to_question(
                    reply["question_id"],
                    reply["response"]
                )
                if question:
                    matched_replies.append({
                        "question_id": reply["question_id"],
                        "response": reply["response"],
                        "question": question["question"],
                        "from_email": reply["from_email"]
                    })
                else:
                    matched_replies.append(reply)
            else:
                matched_replies.append(reply)

        return {
            "count": len(matched_replies),
            "replies": matched_replies
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/email/pending")
async def get_pending_questions():
    """Get all pending (unanswered) questions."""
    try:
        pending = email_notifier.get_pending_questions()
        return {
            "count": len(pending),
            "questions": pending
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/email/answered")
async def get_answered_questions():
    """Get all answered questions."""
    try:
        answered = email_notifier.get_answered_questions()
        return {
            "count": len(answered),
            "questions": answered
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Project API Endpoints ====================

@app.post("/api/projects")
async def create_project(request: CreateProjectRequest):
    """
    Create a new Fly Coding project.

    - **project_name**: Name of the project
    - **description**: Project description
    - **email**: User's notification email
    - **issues**: Optional list of BEADS issues to create
    - **tech_stack**: Optional technology stack preference
    """
    try:
        project = project_manager.create_project(
            project_name=request.project_name,
            description=request.description,
            email=request.email,
            issues=request.issues,
            tech_stack=request.tech_stack
        )

        return {
            "message": "Project created successfully",
            "project": project
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/projects")
async def list_projects():
    """List all projects."""
    try:
        projects = project_manager.list_projects()
        return {
            "count": len(projects),
            "projects": projects
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/projects/{project_id}")
async def get_project(project_id: str):
    """Get a specific project by ID."""
    try:
        project = project_manager.get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        return project
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/projects/{project_id}")
async def delete_project(project_id: str):
    """Delete a project."""
    try:
        success = project_manager.delete_project(project_id)
        if not success:
            raise HTTPException(status_code=404, detail="Project not found")
        return {"message": "Project deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== WebSocket Endpoints ====================

@app.websocket("/ws/terminal/{session_id}")
async def websocket_terminal(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for terminal streaming.

    Handles bidirectional communication between client and Claude Code process.
    """
    await manager.connect(websocket, session_id)

    # Get or create terminal for this session
    terminal = manager.get_terminal(session_id, f"/tmp/fly-coding-{session_id}")

    # Set up output callback to stream to WebSocket
    def output_callback(stream_type: str, data: str):
        """Forward terminal output to WebSocket client."""
        asyncio.create_task(
            manager.send_message(
                {
                    "type": "output",
                    "stream": stream_type,
                    "data": data
                },
                websocket
            )
        )

    terminal.add_output_callback(output_callback)

    # Start terminal if not running
    if not terminal.is_running:
        started = await terminal.start()
        await manager.send_message(
            {
                "type": "status",
                "status": "started" if started else "failed",
                "message": "Terminal started" if started else "Failed to start terminal"
            },
            websocket
        )

    try:
        # Listen for messages from client
        while True:
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
                msg_type = message.get("type")

                if msg_type == "input":
                    # Send input to terminal
                    input_text = message.get("data", "")
                    success = await terminal.send_input(input_text)

                    if not success:
                        await manager.send_message(
                            {
                                "type": "error",
                                "message": "Failed to send input to terminal"
                            },
                            websocket
                        )

                elif msg_type == "stop":
                    # Stop terminal
                    await terminal.stop()
                    await manager.send_message(
                        {
                            "type": "status",
                            "status": "stopped",
                            "message": "Terminal stopped"
                        },
                        websocket
                    )

                elif msg_type == "restart":
                    # Restart terminal
                    success = await terminal.restart()
                    await manager.send_message(
                        {
                            "type": "status",
                            "status": "restarted" if success else "failed",
                            "message": "Terminal restarted" if success else "Failed to restart"
                        },
                        websocket
                    )

            except json.JSONDecodeError:
                # Handle plain text input (backward compatibility)
                await terminal.send_input(data)

    except WebSocketDisconnect:
        manager.disconnect(websocket)
        # Optionally clean up terminal (or keep it running)
        # await manager.cleanup_terminal(session_id)
