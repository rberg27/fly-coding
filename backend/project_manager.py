"""
Project Manager Module

Handles project creation, initialization, and management for Fly Coding.
"""

import os
import shutil
import logging
from typing import Optional, List, Dict
from pathlib import Path
from git_ops import GitManager
from beads import BeadsManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ProjectManager:
    """Manages Fly Coding projects."""

    def __init__(self, projects_dir: str):
        """
        Initialize project manager.

        Args:
            projects_dir: Base directory for all projects
        """
        self.projects_dir = os.path.abspath(projects_dir)
        os.makedirs(self.projects_dir, exist_ok=True)

    def create_project(
        self,
        project_name: str,
        description: str,
        email: str,
        issues: Optional[List[Dict]] = None,
        tech_stack: Optional[str] = None
    ) -> Dict:
        """
        Create a new project with full initialization.

        Args:
            project_name: Name of the project
            description: Project description
            email: User's notification email
            issues: List of BEADS issues to create
            tech_stack: Optional technology stack preference

        Returns:
            Dict with project info including project_id, path, etc.
        """
        try:
            # 1. Create project directory
            project_id = self._sanitize_name(project_name)
            project_path = os.path.join(self.projects_dir, project_id)

            if os.path.exists(project_path):
                raise ValueError(f"Project '{project_name}' already exists")

            os.makedirs(project_path)
            logger.info(f"Created project directory: {project_path}")

            # 2. Initialize git repository
            git = GitManager(project_path)
            if not git.init_repo(initial_branch="main"):
                raise Exception("Failed to initialize git repository")
            logger.info(f"Initialized git repository for {project_name}")

            # Create initial commit
            readme_path = os.path.join(project_path, "README.md")
            with open(readme_path, "w") as f:
                f.write(f"# {project_name}\n\n{description}\n")

            git._run_git_command(["add", "."])
            git._run_git_command(["commit", "-m", f"Initial commit: {project_name}"])
            logger.info("Created initial commit")

            # 3. Initialize BEADS
            beads = BeadsManager(project_dir=project_path)
            if not self._init_beads(project_path, project_id):
                raise Exception("Failed to initialize BEADS")
            logger.info(f"Initialized BEADS for {project_name}")

            # 4. Create BEADS issues
            created_issues = []
            if issues:
                for issue in issues:
                    issue_id = beads.create_issue(
                        title=issue.get('title', 'Untitled'),
                        issue_type=issue.get('type', 'task'),
                        priority=issue.get('priority', 1),
                        description=issue.get('description')
                    )
                    if issue_id:
                        created_issues.append(issue_id)
                        logger.info(f"Created issue: {issue_id}")

            # 5. Write AGENT.md policy file
            self._write_agent_policy(project_path, email, description, tech_stack)
            logger.info("Wrote AGENT.md policy file")

            # 6. Create project metadata file
            project_metadata = {
                "id": project_id,
                "name": project_name,
                "description": description,
                "email": email,
                "tech_stack": tech_stack,
                "issues_created": len(created_issues),
                "status": "initialized",
                "path": project_path
            }

            return project_metadata

        except Exception as e:
            logger.error(f"Error creating project: {e}")
            # Cleanup on failure
            if os.path.exists(project_path):
                shutil.rmtree(project_path)
            raise

    def _sanitize_name(self, name: str) -> str:
        """Convert project name to safe directory name."""
        # Replace spaces and special chars with hyphens
        safe_name = name.lower().replace(" ", "-")
        safe_name = "".join(c for c in safe_name if c.isalnum() or c == "-")
        # Remove consecutive hyphens
        while "--" in safe_name:
            safe_name = safe_name.replace("--", "-")
        return safe_name.strip("-")

    def _init_beads(self, project_path: str, project_prefix: str) -> bool:
        """Initialize BEADS in the project directory."""
        try:
            import subprocess
            result = subprocess.run(
                ["bd", "init", project_prefix],
                cwd=project_path,
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode == 0
        except Exception as e:
            logger.error(f"Error initializing BEADS: {e}")
            return False

    def _write_agent_policy(
        self,
        project_path: str,
        email: str,
        description: str,
        tech_stack: Optional[str] = None
    ):
        """Write AGENT.md policy file to project."""
        policy_template_path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "templates",
            "AGENT.md"
        )

        # Read template
        with open(policy_template_path, "r") as f:
            policy_content = f.read()

        # Add project-specific information at the top
        project_header = f"""# Agent Policy - {os.path.basename(project_path)}

**Project Description:** {description}
**Notification Email:** {email}
"""

        if tech_stack:
            project_header += f"**Tech Stack:** {tech_stack}\n"

        project_header += "\n---\n\n"

        # Combine header with template
        full_policy = project_header + policy_content

        # Write to project
        agent_md_path = os.path.join(project_path, "AGENT.md")
        with open(agent_md_path, "w") as f:
            f.write(full_policy)

        logger.info(f"Wrote AGENT.md to {agent_md_path}")

    def list_projects(self) -> List[Dict]:
        """List all projects."""
        projects = []

        if not os.path.exists(self.projects_dir):
            return projects

        for item in os.listdir(self.projects_dir):
            project_path = os.path.join(self.projects_dir, item)
            if os.path.isdir(project_path):
                # Check if it has .git and .beads directories
                has_git = os.path.exists(os.path.join(project_path, ".git"))
                has_beads = os.path.exists(os.path.join(project_path, ".beads"))

                if has_git and has_beads:
                    projects.append({
                        "id": item,
                        "name": item.replace("-", " ").title(),
                        "path": project_path,
                        "status": "initialized"
                    })

        return projects

    def get_project(self, project_id: str) -> Optional[Dict]:
        """Get project info by ID."""
        project_path = os.path.join(self.projects_dir, project_id)

        if not os.path.exists(project_path):
            return None

        return {
            "id": project_id,
            "name": project_id.replace("-", " ").title(),
            "path": project_path,
            "status": "initialized"
        }

    def delete_project(self, project_id: str) -> bool:
        """Delete a project."""
        project_path = os.path.join(self.projects_dir, project_id)

        if not os.path.exists(project_path):
            return False

        try:
            shutil.rmtree(project_path)
            logger.info(f"Deleted project: {project_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting project: {e}")
            return False


# Example usage
def main():
    """Test the project manager."""
    import tempfile

    # Create temporary projects directory
    projects_dir = tempfile.mkdtemp(prefix="fly-coding-projects-")
    print(f"Testing in: {projects_dir}")

    try:
        pm = ProjectManager(projects_dir)

        # Test project creation
        print("\n1. Creating project...")
        project = pm.create_project(
            project_name="Test Todo App",
            description="A simple todo application for testing",
            email="test@example.com",
            issues=[
                {
                    "title": "Setup project structure",
                    "type": "task",
                    "priority": 1,
                    "description": "Initialize the project with necessary files"
                },
                {
                    "title": "Build frontend",
                    "type": "feature",
                    "priority": 1,
                    "description": "Create the user interface"
                }
            ],
            tech_stack="React, Node.js"
        )
        print(f"✓ Project created: {project['id']}")
        print(f"  Path: {project['path']}")
        print(f"  Issues created: {project['issues_created']}")

        # Test list projects
        print("\n2. Listing projects...")
        projects = pm.list_projects()
        print(f"✓ Found {len(projects)} project(s)")
        for p in projects:
            print(f"  - {p['id']}: {p['name']}")

        # Test get project
        print("\n3. Getting project...")
        project_info = pm.get_project(project['id'])
        print(f"✓ Retrieved project: {project_info['name']}")

        print("\n✓ All tests passed!")

    finally:
        # Clean up
        shutil.rmtree(projects_dir)
        print(f"\nCleaned up: {projects_dir}")


if __name__ == "__main__":
    main()
