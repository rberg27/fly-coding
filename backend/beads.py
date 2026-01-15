"""
BEADS (Issue Tracking) Integration Module

Provides read and write operations for BEADS issues, including:
- Parsing .beads/issues.jsonl
- Running bd commands
- Creating Python data structures
- Querying and filtering issues
- Creating, updating, and closing issues
- Initializing BEADS databases
"""

import json
import subprocess
import os
from typing import List, Dict, Optional, Any
from datetime import datetime
from pathlib import Path
from pydantic import BaseModel, Field
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Issue(BaseModel):
    """BEADS issue data model."""
    id: str
    title: str
    status: str = "open"
    priority: Optional[int] = None
    type: Optional[str] = None
    description: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    closed_at: Optional[str] = None
    assignee: Optional[str] = None
    labels: List[str] = Field(default_factory=list)
    dependencies: List[str] = Field(default_factory=list)
    notes: Optional[str] = None


class BeadsStats(BaseModel):
    """Statistics about BEADS issues."""
    total: int
    open: int
    in_progress: int
    blocked: int
    closed: int
    by_priority: Dict[str, int] = Field(default_factory=dict)
    by_type: Dict[str, int] = Field(default_factory=dict)


class BeadsManager:
    """Manager for BEADS issue operations."""

    def __init__(self, project_dir: str, bd_command: str = "bd"):
        """
        Initialize BEADS manager.

        Args:
            project_dir: Directory containing .beads folder
            bd_command: Path to bd executable (default: "bd")
        """
        self.project_dir = Path(project_dir)
        self.beads_dir = self.project_dir / ".beads"
        self.issues_file = self.beads_dir / "issues.jsonl"
        self.bd_command = bd_command

    def run_bd_command(self, args: List[str], parse_json: bool = True) -> Any:
        """
        Run a bd command and return the result.

        Args:
            args: Command arguments (e.g., ['list', '--json'])
            parse_json: Whether to parse output as JSON

        Returns:
            Parsed JSON or raw output string
        """
        try:
            cmd = [self.bd_command] + args
            result = subprocess.run(
                cmd,
                cwd=self.project_dir,
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode != 0:
                logger.error(f"bd command failed: {result.stderr}")
                return None

            output = result.stdout.strip()

            if parse_json and output:
                try:
                    return json.loads(output)
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse JSON: {e}")
                    return None

            return output

        except subprocess.TimeoutExpired:
            logger.error("bd command timed out")
            return None
        except FileNotFoundError:
            logger.error(f"bd command not found: {self.bd_command}")
            return None
        except Exception as e:
            logger.error(f"Error running bd command: {e}")
            return None

    def parse_jsonl(self) -> List[Dict]:
        """
        Parse the issues.jsonl file.

        Returns:
            List of issue dictionaries
        """
        issues = []

        if not self.issues_file.exists():
            logger.warning(f"Issues file not found: {self.issues_file}")
            return issues

        try:
            with open(self.issues_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue

                    try:
                        issue_data = json.loads(line)
                        issues.append(issue_data)
                    except json.JSONDecodeError as e:
                        logger.error(f"Failed to parse line: {e}")
                        continue

        except Exception as e:
            logger.error(f"Error reading issues file: {e}")

        return issues

    def list_issues(
        self,
        status: Optional[str] = None,
        priority: Optional[int] = None,
        issue_type: Optional[str] = None,
        assignee: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[Issue]:
        """
        List issues with optional filtering.

        Args:
            status: Filter by status (open, in_progress, blocked, closed)
            priority: Filter by priority (0-4)
            issue_type: Filter by type (bug, feature, task, epic, chore)
            assignee: Filter by assignee
            limit: Maximum number of results

        Returns:
            List of Issue objects
        """
        # Build bd command arguments
        args = ['list', '--json']

        if limit:
            args.extend(['--limit', str(limit)])
        else:
            args.extend(['--limit', '200'])  # Default higher limit

        if status:
            args.extend(['--status', status])

        if priority is not None:
            args.extend(['--priority', str(priority)])

        if issue_type:
            args.extend(['--type', issue_type])

        if assignee:
            args.extend(['--assignee', assignee])

        # Run command
        result = self.run_bd_command(args, parse_json=True)

        if not result:
            return []

        # Convert to Issue objects
        issues = []
        for issue_data in result:
            try:
                issue = Issue(**issue_data)
                issues.append(issue)
            except Exception as e:
                logger.error(f"Failed to create Issue object: {e}")
                continue

        return issues

    def get_issue(self, issue_id: str) -> Optional[Issue]:
        """
        Get a specific issue by ID.

        Args:
            issue_id: Issue ID (e.g., 'bd-abc')

        Returns:
            Issue object or None if not found
        """
        args = ['show', issue_id, '--json']
        result = self.run_bd_command(args, parse_json=True)

        if not result:
            return None

        try:
            return Issue(**result)
        except Exception as e:
            logger.error(f"Failed to create Issue object: {e}")
            return None

    def get_ready_issues(self) -> List[Issue]:
        """
        Get issues that are ready to work on (no blockers).

        Returns:
            List of ready Issue objects
        """
        args = ['ready', '--json']
        result = self.run_bd_command(args, parse_json=True)

        if not result:
            return []

        issues = []
        for issue_data in result:
            try:
                issue = Issue(**issue_data)
                issues.append(issue)
            except Exception as e:
                logger.error(f"Failed to create Issue object: {e}")
                continue

        return issues

    def get_stats(self) -> BeadsStats:
        """
        Calculate statistics about issues.

        Returns:
            BeadsStats object with counts and breakdowns
        """
        # Get all issues
        all_issues = self.list_issues()

        # Initialize counters
        stats = {
            'total': len(all_issues),
            'open': 0,
            'in_progress': 0,
            'blocked': 0,
            'closed': 0,
            'by_priority': {},
            'by_type': {}
        }

        # Count by status
        for issue in all_issues:
            status = issue.status.lower()
            if status == 'open':
                stats['open'] += 1
            elif status == 'in_progress':
                stats['in_progress'] += 1
            elif status == 'blocked':
                stats['blocked'] += 1
            elif status == 'closed':
                stats['closed'] += 1

            # Count by priority
            if issue.priority is not None:
                priority_key = f"P{issue.priority}"
                stats['by_priority'][priority_key] = stats['by_priority'].get(priority_key, 0) + 1

            # Count by type
            if issue.type:
                stats['by_type'][issue.type] = stats['by_type'].get(issue.type, 0) + 1

        return BeadsStats(**stats)

    def search_issues(self, query: str) -> List[Issue]:
        """
        Search issues by text query.

        Args:
            query: Search query string

        Returns:
            List of matching Issue objects
        """
        args = ['search', query, '--json']
        result = self.run_bd_command(args, parse_json=True)

        if not result:
            return []

        issues = []
        for issue_data in result:
            try:
                issue = Issue(**issue_data)
                issues.append(issue)
            except Exception as e:
                logger.error(f"Failed to create Issue object: {e}")
                continue

        return issues

    def create_issue(
        self,
        title: str,
        issue_type: str = "task",
        priority: int = 2,
        description: Optional[str] = None
    ) -> Optional[str]:
        """
        Create a new BEADS issue.

        Args:
            title: Issue title
            issue_type: Issue type (task, bug, feature, epic, chore)
            priority: Priority 0-4 (0=critical, 1=high, 2=medium, 3=low, 4=backlog)
            description: Optional description

        Returns:
            Issue ID if successful, None otherwise
        """
        args = ['create', title, '-t', issue_type, '-p', str(priority)]

        if description:
            args.extend(['--description', description])

        args.append('--json')

        result = self.run_bd_command(args, parse_json=True)

        if result and isinstance(result, dict):
            return result.get('id')

        return None

    def update_issue(
        self,
        issue_id: str,
        status: Optional[str] = None,
        priority: Optional[int] = None,
        assignee: Optional[str] = None
    ) -> bool:
        """
        Update an existing BEADS issue.

        Args:
            issue_id: Issue ID to update
            status: New status (open, in_progress, blocked, closed)
            priority: New priority (0-4)
            assignee: New assignee

        Returns:
            True if successful, False otherwise
        """
        args = ['update', issue_id]

        if status:
            args.extend(['--status', status])

        if priority is not None:
            args.extend(['--priority', str(priority)])

        if assignee:
            args.extend(['--assignee', assignee])

        result = self.run_bd_command(args, parse_json=False)

        return result is not None

    def close_issue(self, issue_id: str, reason: Optional[str] = None) -> bool:
        """
        Close a BEADS issue.

        Args:
            issue_id: Issue ID to close
            reason: Optional reason for closing

        Returns:
            True if successful, False otherwise
        """
        args = ['close', issue_id]

        if reason:
            args.extend(['--reason', reason])

        result = self.run_bd_command(args, parse_json=False)

        return result is not None

    def init_beads(self, prefix: str = "issue") -> bool:
        """
        Initialize a new BEADS database in the project directory.

        Args:
            prefix: Issue prefix (e.g., 'bd', 'issue')

        Returns:
            True if successful, False otherwise
        """
        args = ['init', prefix]

        result = self.run_bd_command(args, parse_json=False)

        return result is not None

    def is_initialized(self) -> bool:
        """
        Check if BEADS is initialized in the project directory.

        Returns:
            True if .beads directory exists, False otherwise
        """
        return self.beads_dir.exists()


# Example usage and testing
def main():
    """Test the BEADS manager."""

    # Use current project directory
    manager = BeadsManager(
        project_dir="/Users/ryanbergmac/Documents/Projects/fly-coding/backend"
    )

    # Check if initialized
    if not manager.is_initialized():
        print("BEADS not initialized in this directory")
        return

    print("✓ BEADS initialized")

    # List all issues
    print("\n--- All Issues ---")
    issues = manager.list_issues(limit=5)
    for issue in issues:
        print(f"{issue.id}: {issue.title} [{issue.status}]")

    # Get stats
    print("\n--- Statistics ---")
    stats = manager.get_stats()
    print(f"Total: {stats.total}")
    print(f"Open: {stats.open}")
    print(f"In Progress: {stats.in_progress}")
    print(f"Closed: {stats.closed}")

    # Get ready issues
    print("\n--- Ready Issues ---")
    ready = manager.get_ready_issues()
    print(f"Found {len(ready)} ready issues")


if __name__ == "__main__":
    main()
