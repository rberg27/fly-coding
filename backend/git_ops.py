"""
Git Operations Module

Provides programmatic Git operations for branch management and merging.
Used by agents to work in isolated branches before merging to main.
"""

import subprocess
import os
import logging
from typing import Optional, Dict, List, Tuple
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GitManager:
    """Manages Git operations for project repositories."""

    def __init__(self, repo_path: str):
        """
        Initialize Git manager for a repository.

        Args:
            repo_path: Path to the git repository
        """
        self.repo_path = os.path.abspath(repo_path)

    def _run_git_command(self, args: List[str], check: bool = True) -> Tuple[bool, str, str]:
        """
        Run a git command in the repository.

        Args:
            args: Git command arguments (e.g., ['status', '--short'])
            check: Whether to raise exception on error

        Returns:
            Tuple of (success, stdout, stderr)
        """
        try:
            result = subprocess.run(
                ["git"] + args,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=check
            )
            return (True, result.stdout.strip(), result.stderr.strip())
        except subprocess.CalledProcessError as e:
            logger.error(f"Git command failed: {e.stderr}")
            return (False, e.stdout.strip() if e.stdout else "", e.stderr.strip() if e.stderr else "")
        except Exception as e:
            logger.error(f"Error running git command: {e}")
            return (False, "", str(e))

    def init_repo(self, initial_branch: str = "main") -> bool:
        """
        Initialize a new git repository.

        Args:
            initial_branch: Name of the initial branch (default: "main")

        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if .git directory exists
            git_dir = os.path.join(self.repo_path, ".git")
            if os.path.exists(git_dir):
                logger.info(f"Repository already initialized at {self.repo_path}")
                return True

            # Initialize repo
            success, stdout, stderr = self._run_git_command(["init", "-b", initial_branch])
            if not success:
                logger.error(f"Failed to initialize repository: {stderr}")
                return False

            logger.info(f"Initialized git repository at {self.repo_path}")
            return True

        except Exception as e:
            logger.error(f"Error initializing repository: {e}")
            return False

    def create_branch(self, branch_name: str, from_branch: Optional[str] = None) -> bool:
        """
        Create a new branch.

        Args:
            branch_name: Name of the new branch
            from_branch: Base branch to create from (defaults to current branch)

        Returns:
            True if successful, False otherwise
        """
        try:
            args = ["branch", branch_name]
            if from_branch:
                args.append(from_branch)

            success, stdout, stderr = self._run_git_command(args, check=False)
            if not success:
                if "already exists" in stderr:
                    logger.warning(f"Branch {branch_name} already exists")
                    return True
                logger.error(f"Failed to create branch: {stderr}")
                return False

            logger.info(f"Created branch: {branch_name}")
            return True

        except Exception as e:
            logger.error(f"Error creating branch: {e}")
            return False

    def switch_branch(self, branch_name: str, create: bool = False) -> bool:
        """
        Switch to a different branch.

        Args:
            branch_name: Name of the branch to switch to
            create: Create the branch if it doesn't exist

        Returns:
            True if successful, False otherwise
        """
        try:
            args = ["checkout"]
            if create:
                args.append("-b")
            args.append(branch_name)

            success, stdout, stderr = self._run_git_command(args, check=False)
            if not success:
                logger.error(f"Failed to switch branch: {stderr}")
                return False

            logger.info(f"Switched to branch: {branch_name}")
            return True

        except Exception as e:
            logger.error(f"Error switching branch: {e}")
            return False

    def get_current_branch(self) -> Optional[str]:
        """
        Get the name of the current branch.

        Returns:
            Branch name or None if error
        """
        # Try rev-parse first (works after first commit)
        success, stdout, stderr = self._run_git_command(["rev-parse", "--abbrev-ref", "HEAD"], check=False)
        if success and stdout:
            return stdout

        # Fallback: use symbolic-ref (works even without commits)
        success, stdout, stderr = self._run_git_command(["symbolic-ref", "--short", "HEAD"], check=False)
        if success and stdout:
            return stdout

        return None

    def get_diff_summary(self, base_branch: Optional[str] = None, target_branch: Optional[str] = None) -> Dict:
        """
        Get a summary of changes between branches or in working directory.

        Args:
            base_branch: Base branch to compare against (e.g., "main")
            target_branch: Target branch to compare (defaults to current branch)

        Returns:
            Dict with:
                - files_changed: List of changed file paths
                - insertions: Number of lines added
                - deletions: Number of lines deleted
                - total_changes: Total lines changed
        """
        try:
            # If no branches specified, get working directory changes
            if not base_branch:
                # Get staged + unstaged changes
                success, stdout, stderr = self._run_git_command(["diff", "HEAD", "--stat"])
            else:
                # Compare branches
                target = target_branch or self.get_current_branch() or "HEAD"
                success, stdout, stderr = self._run_git_command(["diff", f"{base_branch}...{target}", "--stat"])

            if not success:
                logger.error(f"Failed to get diff: {stderr}")
                return {
                    "files_changed": [],
                    "insertions": 0,
                    "deletions": 0,
                    "total_changes": 0
                }

            # Parse diff stat output
            lines = stdout.split("\n")
            files_changed = []
            insertions = 0
            deletions = 0

            for line in lines:
                if "|" in line:
                    # Line format: " file.txt | 10 +++++++---"
                    file_path = line.split("|")[0].strip()
                    files_changed.append(file_path)
                elif "insertion" in line or "deletion" in line:
                    # Summary line: "5 files changed, 100 insertions(+), 50 deletions(-)"
                    parts = line.split(",")
                    for part in parts:
                        if "insertion" in part:
                            insertions = int(part.strip().split()[0])
                        elif "deletion" in part:
                            deletions = int(part.strip().split()[0])

            return {
                "files_changed": files_changed,
                "insertions": insertions,
                "deletions": deletions,
                "total_changes": insertions + deletions
            }

        except Exception as e:
            logger.error(f"Error getting diff summary: {e}")
            return {
                "files_changed": [],
                "insertions": 0,
                "deletions": 0,
                "total_changes": 0
            }

    def merge_branch(self, branch_name: str, into_branch: str = "main", no_ff: bool = True) -> Tuple[bool, str]:
        """
        Merge a branch into another branch.

        Args:
            branch_name: Branch to merge from
            into_branch: Branch to merge into (default: "main")
            no_ff: Use --no-ff flag to always create merge commit

        Returns:
            Tuple of (success, message)
        """
        try:
            # Switch to target branch
            if not self.switch_branch(into_branch):
                return (False, f"Failed to switch to {into_branch}")

            # Merge branch
            args = ["merge"]
            if no_ff:
                args.append("--no-ff")
            args.extend([branch_name, "-m", f"Merge branch '{branch_name}' into {into_branch}"])

            success, stdout, stderr = self._run_git_command(args, check=False)
            if not success:
                if "conflict" in stderr.lower():
                    return (False, f"Merge conflict detected: {stderr}")
                return (False, f"Merge failed: {stderr}")

            logger.info(f"Merged {branch_name} into {into_branch}")
            return (True, f"Successfully merged {branch_name} into {into_branch}")

        except Exception as e:
            logger.error(f"Error merging branch: {e}")
            return (False, str(e))

    def get_branch_list(self) -> List[str]:
        """
        Get list of all branches in the repository.

        Returns:
            List of branch names
        """
        success, stdout, stderr = self._run_git_command(["branch", "--list"])
        if not success:
            logger.error(f"Failed to get branch list: {stderr}")
            return []

        # Parse branch list (format: "* main\n  feature-branch")
        branches = []
        for line in stdout.split("\n"):
            if line.strip():
                # Remove leading "* " for current branch
                branch = line.strip().lstrip("* ").strip()
                branches.append(branch)

        return branches

    def delete_branch(self, branch_name: str, force: bool = False) -> bool:
        """
        Delete a branch.

        Args:
            branch_name: Name of branch to delete
            force: Force delete even if not fully merged

        Returns:
            True if successful, False otherwise
        """
        try:
            flag = "-D" if force else "-d"
            success, stdout, stderr = self._run_git_command(["branch", flag, branch_name], check=False)

            if not success:
                logger.error(f"Failed to delete branch: {stderr}")
                return False

            logger.info(f"Deleted branch: {branch_name}")
            return True

        except Exception as e:
            logger.error(f"Error deleting branch: {e}")
            return False


# Example usage and testing
def main():
    """Test the Git manager."""
    import tempfile
    import shutil

    # Create temporary directory for testing
    test_dir = tempfile.mkdtemp(prefix="git-test-")
    print(f"Testing in: {test_dir}")

    try:
        git = GitManager(test_dir)

        # Test init
        print("\n1. Initializing repository...")
        assert git.init_repo(), "Failed to init repo"
        print("✓ Repository initialized")

        # Create initial commit (required for branches to work properly)
        print("\n2. Creating initial commit...")
        test_file = os.path.join(test_dir, "README.md")
        with open(test_file, "w") as f:
            f.write("# Test Repository\n")
        git._run_git_command(["add", "."])
        git._run_git_command(["commit", "-m", "Initial commit"])
        print("✓ Initial commit created")

        # Test branch creation
        print("\n3. Creating feature branch...")
        assert git.create_branch("feature-test"), "Failed to create branch"
        print("✓ Branch created")

        # Test branch switching
        print("\n4. Switching to feature branch...")
        assert git.switch_branch("feature-test"), "Failed to switch branch"
        current = git.get_current_branch()
        assert current == "feature-test", f"Wrong branch: {current}"
        print(f"✓ Switched to: {current}")

        # Test branch list
        print("\n5. Getting branch list...")
        branches = git.get_branch_list()
        print(f"✓ Branches: {branches}")

        # Create a test file
        test_file = os.path.join(test_dir, "test.txt")
        with open(test_file, "w") as f:
            f.write("Hello World\n" * 10)

        # Stage and commit
        git._run_git_command(["add", "."])
        git._run_git_command(["commit", "-m", "Add test file"])

        # Test diff summary
        print("\n6. Getting diff summary...")
        git.switch_branch("main")
        diff = git.get_diff_summary(base_branch="main", target_branch="feature-test")
        print(f"✓ Diff summary: {diff}")

        # Test merge
        print("\n7. Merging feature branch...")
        success, message = git.merge_branch("feature-test")
        print(f"✓ Merge result: {message}")

        # Test delete branch
        print("\n8. Deleting feature branch...")
        assert git.delete_branch("feature-test"), "Failed to delete branch"
        print("✓ Branch deleted")

        print("\n✓ All tests passed!")

    finally:
        # Clean up
        shutil.rmtree(test_dir)
        print(f"\nCleaned up: {test_dir}")


if __name__ == "__main__":
    main()
