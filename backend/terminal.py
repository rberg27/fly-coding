"""
Terminal Manager for Claude Code subprocess control.

Handles spawning, communicating with, and managing the lifecycle
of Claude Code processes.
"""

import asyncio
import os
import signal
import subprocess
from typing import Optional, Callable, List
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TerminalManager:
    """Manages a Claude Code subprocess with real-time I/O."""

    def __init__(self, working_dir: str, claude_code_path: str = "claude"):
        """
        Initialize the terminal manager.

        Args:
            working_dir: Working directory for the Claude Code process
            claude_code_path: Path to claude executable (default: "claude")
        """
        self.working_dir = working_dir
        self.claude_code_path = claude_code_path
        self.process: Optional[subprocess.Popen] = None
        self.output_callbacks: List[Callable[[str, str], None]] = []
        self.is_running = False
        self._output_tasks: List[asyncio.Task] = []

    def add_output_callback(self, callback: Callable[[str, str], None]):
        """
        Add a callback for output events.

        Callback receives (stream_type, data) where stream_type is 'stdout' or 'stderr'.
        """
        self.output_callbacks.append(callback)

    async def start(self) -> bool:
        """
        Start the Claude Code process.

        Returns:
            bool: True if started successfully, False otherwise
        """
        if self.is_running:
            logger.warning("Process already running")
            return False

        try:
            # Ensure working directory exists
            os.makedirs(self.working_dir, exist_ok=True)

            # Start Claude Code process
            self.process = subprocess.Popen(
                [self.claude_code_path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=self.working_dir,
                text=True,
                bufsize=1,  # Line buffered
                universal_newlines=True
            )

            self.is_running = True
            logger.info(f"Started Claude Code process (PID: {self.process.pid})")

            # Start output capture tasks
            self._output_tasks = [
                asyncio.create_task(self._read_output(self.process.stdout, "stdout")),
                asyncio.create_task(self._read_output(self.process.stderr, "stderr")),
            ]

            return True

        except FileNotFoundError:
            logger.error(f"Claude Code executable not found: {self.claude_code_path}")
            return False
        except Exception as e:
            logger.error(f"Failed to start process: {e}")
            return False

    async def _read_output(self, stream, stream_type: str):
        """
        Read output from a stream and trigger callbacks.

        Args:
            stream: The stream to read from (stdout or stderr)
            stream_type: Type identifier ('stdout' or 'stderr')
        """
        try:
            while self.is_running and self.process:
                line = await asyncio.get_event_loop().run_in_executor(
                    None, stream.readline
                )

                if not line:
                    break

                # Trigger all callbacks with the output
                for callback in self.output_callbacks:
                    try:
                        callback(stream_type, line.rstrip())
                    except Exception as e:
                        logger.error(f"Error in output callback: {e}")

        except Exception as e:
            logger.error(f"Error reading {stream_type}: {e}")

    async def send_input(self, text: str) -> bool:
        """
        Send input to the Claude Code process.

        Args:
            text: Text to send (will automatically add newline)

        Returns:
            bool: True if sent successfully, False otherwise
        """
        if not self.is_running or not self.process or not self.process.stdin:
            logger.warning("Cannot send input: process not running")
            return False

        try:
            self.process.stdin.write(text + "\n")
            self.process.stdin.flush()
            logger.debug(f"Sent input: {text}")
            return True
        except Exception as e:
            logger.error(f"Failed to send input: {e}")
            return False

    async def stop(self) -> bool:
        """
        Stop the Claude Code process gracefully.

        Returns:
            bool: True if stopped successfully, False otherwise
        """
        if not self.is_running or not self.process:
            logger.warning("No process to stop")
            return False

        try:
            self.is_running = False

            # Cancel output tasks
            for task in self._output_tasks:
                task.cancel()

            # Try graceful shutdown first
            self.process.terminate()

            try:
                # Wait up to 5 seconds for graceful shutdown
                await asyncio.wait_for(
                    asyncio.get_event_loop().run_in_executor(
                        None, self.process.wait
                    ),
                    timeout=5.0
                )
            except asyncio.TimeoutError:
                # Force kill if graceful shutdown fails
                logger.warning("Graceful shutdown failed, force killing process")
                self.process.kill()
                await asyncio.get_event_loop().run_in_executor(
                    None, self.process.wait
                )

            logger.info("Process stopped successfully")
            self.process = None
            return True

        except Exception as e:
            logger.error(f"Failed to stop process: {e}")
            return False

    async def restart(self) -> bool:
        """
        Restart the Claude Code process.

        Returns:
            bool: True if restarted successfully, False otherwise
        """
        logger.info("Restarting process...")
        await self.stop()
        await asyncio.sleep(1)  # Brief pause before restart
        return await self.start()

    def is_alive(self) -> bool:
        """
        Check if the process is running.

        Returns:
            bool: True if process is alive, False otherwise
        """
        if not self.process:
            return False
        return self.process.poll() is None

    def get_pid(self) -> Optional[int]:
        """
        Get the process ID.

        Returns:
            Optional[int]: PID if process is running, None otherwise
        """
        if self.process:
            return self.process.pid
        return None


# Example usage and testing
async def main():
    """Test the terminal manager."""

    def output_handler(stream_type: str, data: str):
        """Handle output from Claude Code."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] [{stream_type}] {data}")

    # Create terminal manager
    manager = TerminalManager(
        working_dir="/tmp/test-claude",
        claude_code_path="claude"
    )

    # Add output callback
    manager.add_output_callback(output_handler)

    # Start process
    print("Starting Claude Code...")
    if await manager.start():
        print(f"Process started (PID: {manager.get_pid()})")

        # Send a test message
        await asyncio.sleep(2)
        await manager.send_input("Hello, Claude!")

        # Let it run for a bit
        await asyncio.sleep(5)

        # Stop process
        print("Stopping process...")
        await manager.stop()
        print("Process stopped")
    else:
        print("Failed to start process")


if __name__ == "__main__":
    asyncio.run(main())
