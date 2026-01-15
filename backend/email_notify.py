"""
Email Notification Module

Handles sending email notifications to users for agent questions and updates.
Supports SMTP configuration from environment variables.
Supports IMAP polling for reading replies.
"""

import smtplib
import imaplib
import email
from email.header import decode_header
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional, Dict, Tuple
from datetime import datetime
import logging
from dotenv import load_dotenv
import re
import json
import uuid

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailNotifier:
    """Handles email notifications for Fly Coding."""

    def __init__(
        self,
        smtp_host: Optional[str] = None,
        smtp_port: Optional[int] = None,
        smtp_user: Optional[str] = None,
        smtp_password: Optional[str] = None,
        notification_email: Optional[str] = None,
        imap_host: Optional[str] = None,
        imap_port: Optional[int] = None
    ):
        """
        Initialize email notifier.

        Args:
            smtp_host: SMTP server host (defaults to env SMTP_HOST)
            smtp_port: SMTP server port (defaults to env SMTP_PORT)
            smtp_user: SMTP username (defaults to env SMTP_USER)
            smtp_password: SMTP password (defaults to env SMTP_PASSWORD)
            notification_email: Email to send notifications to (defaults to env NOTIFICATION_EMAIL)
            imap_host: IMAP server host (defaults to env IMAP_HOST)
            imap_port: IMAP port (defaults to env IMAP_PORT)
        """
        self.smtp_host = smtp_host or os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = smtp_port or int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = smtp_user or os.getenv("SMTP_USER")
        self.smtp_password = smtp_password or os.getenv("SMTP_PASSWORD")
        self.notification_email = notification_email or os.getenv("NOTIFICATION_EMAIL")
        self.imap_host = imap_host or os.getenv("IMAP_HOST", "imap.gmail.com")
        self.imap_port = imap_port or int(os.getenv("IMAP_PORT", "993"))

        # In-memory storage for pending questions
        self.pending_questions: Dict[str, Dict] = {}

    def send_email(
        self,
        subject: str,
        body: str,
        to_email: Optional[str] = None,
        html: bool = True
    ) -> bool:
        """
        Send an email.

        Args:
            subject: Email subject
            body: Email body (plain text or HTML)
            to_email: Recipient email (defaults to notification_email)
            html: Whether body is HTML (default: True)

        Returns:
            True if sent successfully, False otherwise
        """
        if not self.smtp_user or not self.smtp_password:
            logger.error("SMTP credentials not configured")
            return False

        to_email = to_email or self.notification_email
        if not to_email:
            logger.error("No recipient email specified")
            return False

        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.smtp_user
            msg['To'] = to_email
            msg['Subject'] = subject

            # Add body
            if html:
                part = MIMEText(body, 'html')
            else:
                part = MIMEText(body, 'plain')

            msg.attach(part)

            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)

            logger.info(f"Email sent to {to_email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False

    def send_question_email(
        self,
        question: str,
        options: List[str],
        context: Optional[str] = None,
        project_name: Optional[str] = None,
        question_id: Optional[str] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Send an email with a question and multiple choice options.

        Args:
            question: The question to ask
            options: List of option labels (e.g., ['A', 'B', 'pause'])
            context: Optional context or background information
            project_name: Optional project name
            question_id: Optional question ID (will be generated if not provided)

        Returns:
            Tuple of (success, question_id)
        """
        # Generate question ID if not provided
        if not question_id:
            question_id = str(uuid.uuid4())[:8]
        # Format options
        options_html = ""
        for opt in options:
            options_html += f'<li style="margin: 10px 0;"><strong>{opt.upper()}</strong></li>'

        # Build email body
        subject = f"Fly Coding: Agent needs your input [{question_id}]"
        if project_name:
            subject += f" - {project_name}"

        body = f"""
        <html>
        <head>
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 20px;
                    border-radius: 8px 8px 0 0;
                    text-align: center;
                }}
                .content {{
                    background: #f7f7f7;
                    padding: 30px;
                    border-radius: 0 0 8px 8px;
                }}
                .question {{
                    background: white;
                    padding: 20px;
                    border-radius: 8px;
                    border-left: 4px solid #667eea;
                    margin: 20px 0;
                }}
                .context {{
                    background: #fff3cd;
                    padding: 15px;
                    border-radius: 8px;
                    margin: 20px 0;
                    border-left: 4px solid #ffc107;
                }}
                .options {{
                    background: white;
                    padding: 20px;
                    border-radius: 8px;
                    margin: 20px 0;
                }}
                .footer {{
                    text-align: center;
                    color: #666;
                    font-size: 0.9em;
                    margin-top: 20px;
                }}
                h2 {{
                    margin-top: 0;
                }}
                ul {{
                    list-style: none;
                    padding: 0;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Fly Coding</h1>
                <p>Your agent needs a decision</p>
            </div>

            <div class="content">
                <div class="question">
                    <h2>Question:</h2>
                    <p>{question}</p>
                </div>

                {f'<div class="context"><h3>Context:</h3><p>{context}</p></div>' if context else ''}

                <div class="options">
                    <h3>Reply with one of these options:</h3>
                    <ul>
                        {options_html}
                    </ul>
                </div>

                <p><strong>How to respond:</strong> Simply reply to this email with your choice (e.g., "A" or "B" or "pause").</p>

                <div class="footer">
                    <p>Fly Coding - Autonomous coding agents that work while you live</p>
                    <p><small>Question ID: {question_id}</small></p>
                    <p><small>Sent: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</small></p>
                </div>
            </div>
        </body>
        </html>
        """

        # Store the pending question
        self.pending_questions[question_id] = {
            "question": question,
            "options": options,
            "context": context,
            "project_name": project_name,
            "sent_at": datetime.now().isoformat(),
            "status": "pending"
        }

        success = self.send_email(subject, body, html=True)
        return (success, question_id if success else None)

    def send_status_email(
        self,
        status: str,
        message: str,
        project_name: Optional[str] = None
    ) -> bool:
        """
        Send a status update email.

        Args:
            status: Status type (e.g., 'completed', 'error', 'paused')
            message: Status message
            project_name: Optional project name

        Returns:
            True if sent successfully, False otherwise
        """
        subject = f"Fly Coding: {status.title()}"
        if project_name:
            subject += f" - {project_name}"

        # Choose color based on status
        color_map = {
            'completed': '#10b981',
            'error': '#ef4444',
            'paused': '#f59e0b',
            'running': '#3b82f6'
        }
        color = color_map.get(status.lower(), '#667eea')

        body = f"""
        <html>
        <head>
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    background: {color};
                    color: white;
                    padding: 20px;
                    border-radius: 8px;
                    text-align: center;
                }}
                .content {{
                    background: #f7f7f7;
                    padding: 30px;
                    border-radius: 8px;
                    margin-top: 20px;
                }}
                .footer {{
                    text-align: center;
                    color: #666;
                    font-size: 0.9em;
                    margin-top: 20px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Status: {status.title()}</h1>
            </div>

            <div class="content">
                <p>{message}</p>

                <div class="footer">
                    <p>Fly Coding</p>
                    <p><small>Sent: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</small></p>
                </div>
            </div>
        </body>
        </html>
        """

        return self.send_email(subject, body, html=True)

    def test_connection(self) -> bool:
        """
        Test SMTP connection.

        Returns:
            True if connection successful, False otherwise
        """
        if not self.smtp_user or not self.smtp_password:
            logger.error("SMTP credentials not configured")
            return False

        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)

            logger.info("SMTP connection successful")
            return True

        except Exception as e:
            logger.error(f"SMTP connection failed: {e}")
            return False

    def check_for_replies(self, mark_as_read: bool = True) -> List[Dict]:
        """
        Check for email replies via IMAP.

        Args:
            mark_as_read: Whether to mark checked emails as read (default: True)

        Returns:
            List of reply dicts with keys: question_id, response, raw_body, from_email
        """
        if not self.smtp_user or not self.smtp_password:
            logger.error("IMAP credentials not configured")
            return []

        try:
            # Connect to IMAP server
            mail = imaplib.IMAP4_SSL(self.imap_host, self.imap_port)
            mail.login(self.smtp_user, self.smtp_password)
            mail.select("inbox")

            # Search for unread emails
            status, messages = mail.search(None, "UNSEEN")
            if status != "OK":
                logger.error("Failed to search for emails")
                return []

            email_ids = messages[0].split()
            replies = []

            for email_id in email_ids:
                # Fetch the email
                status, msg_data = mail.fetch(email_id, "(RFC822)")
                if status != "OK":
                    continue

                # Parse email
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])

                        # Get subject and from address
                        subject = self._decode_header(msg["Subject"])
                        from_email = msg.get("From", "")

                        # Extract question ID from subject
                        question_id = self._extract_question_id(subject)

                        # Get email body
                        body = self._get_email_body(msg)

                        # Parse response from body
                        response = self._parse_response(body)

                        if response:
                            replies.append({
                                "question_id": question_id,
                                "response": response,
                                "raw_body": body,
                                "from_email": from_email
                            })

                        # Mark as read if requested
                        if mark_as_read:
                            mail.store(email_id, "+FLAGS", "\\Seen")

            mail.close()
            mail.logout()

            logger.info(f"Found {len(replies)} replies")
            return replies

        except Exception as e:
            logger.error(f"Error checking for replies: {e}")
            return []

    def _decode_header(self, header: str) -> str:
        """Decode email header."""
        if not header:
            return ""
        decoded_parts = decode_header(header)
        result = ""
        for part, encoding in decoded_parts:
            if isinstance(part, bytes):
                result += part.decode(encoding or "utf-8")
            else:
                result += part
        return result

    def _extract_question_id(self, subject: str) -> Optional[str]:
        """
        Extract question ID from email subject.

        Expected format: "... [question_id] ..."
        """
        if not subject:
            return None
        match = re.search(r"\[([a-f0-9-]+)\]", subject)
        return match.group(1) if match else None

    def _get_email_body(self, msg) -> str:
        """Extract plain text body from email message."""
        body = ""

        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                if content_type == "text/plain":
                    try:
                        body = part.get_payload(decode=True).decode()
                        break
                    except:
                        pass
        else:
            try:
                body = msg.get_payload(decode=True).decode()
            except:
                pass

        return body

    def _parse_response(self, body: str) -> Optional[str]:
        """
        Parse single-word response from email body.

        Looks for responses like: A, B, C, pause, wait, skip, etc.
        Returns the first valid response found.
        """
        if not body:
            return None

        # Common valid responses
        valid_responses = ["a", "b", "c", "d", "pause", "wait", "skip", "continue", "yes", "no"]

        # Clean and split body into lines
        lines = body.strip().lower().split("\n")

        # Check first few lines for a response
        for line in lines[:10]:  # Check first 10 lines
            # Remove extra whitespace
            line = line.strip()

            # Check if line matches a valid response exactly
            if line in valid_responses:
                return line

            # Check if line starts with a valid response
            for response in valid_responses:
                if line.startswith(response):
                    return response

            # Check if line contains a single-letter response (a, b, c, d)
            # Look for patterns like "option A", "choose B", etc.
            words = line.split()
            for word in words:
                # Remove punctuation
                clean_word = word.strip(".,!?:;")
                if clean_word in valid_responses:
                    return clean_word

        return None

    def match_reply_to_question(self, question_id: str, response: str) -> Optional[Dict]:
        """
        Match a reply to a pending question and mark as answered.

        Args:
            question_id: The question ID from the email
            response: The parsed response

        Returns:
            The question dict with the response added, or None if not found
        """
        if question_id not in self.pending_questions:
            logger.warning(f"Question {question_id} not found in pending questions")
            return None

        question = self.pending_questions[question_id]
        question["response"] = response
        question["answered_at"] = datetime.now().isoformat()
        question["status"] = "answered"

        logger.info(f"Matched reply '{response}' to question {question_id}")
        return question

    def get_pending_questions(self) -> Dict[str, Dict]:
        """Get all pending questions."""
        return {qid: q for qid, q in self.pending_questions.items() if q["status"] == "pending"}

    def get_answered_questions(self) -> Dict[str, Dict]:
        """Get all answered questions."""
        return {qid: q for qid, q in self.pending_questions.items() if q["status"] == "answered"}


# Example usage and testing
def main():
    """Test the email notifier."""

    notifier = EmailNotifier()

    # Test connection
    print("Testing SMTP connection...")
    if notifier.test_connection():
        print("✓ SMTP connection successful")
    else:
        print("✗ SMTP connection failed")
        print("  Make sure to configure SMTP settings in .env")
        return

    # Test question email
    print("\nSending test question email...")
    success = notifier.send_question_email(
        question="Should I use TypeScript or JavaScript for the frontend?",
        options=["A: TypeScript", "B: JavaScript", "pause"],
        context="The project needs strong typing for better maintainability.",
        project_name="Test Project"
    )

    if success:
        print("✓ Question email sent")
    else:
        print("✗ Failed to send question email")


if __name__ == "__main__":
    main()
