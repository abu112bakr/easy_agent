import os
import pickle
import json
import base64
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from email.mime.text import MIMEText
from langchain.tools import tool
from typing import Optional

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.send"
]

TOKEN_PATH = "./token.pkl"
CREDENTIALS_PATH = "./credentials.json"


class GmailAuth:
    """Handles Gmail authentication and returns a service object."""
    _service = None

    @classmethod
    def get_service(cls):
        if cls._service:
            return cls._service

        creds = None
        if os.path.exists(TOKEN_PATH):
            with open(TOKEN_PATH, "rb") as token:
                creds = pickle.load(token)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
                creds = flow.run_local_server(port=0)
            with open(TOKEN_PATH, "wb") as token:
                pickle.dump(creds, token)

        cls._service = build("gmail", "v1", credentials=creds)
        return cls._service


def extract_email_details(service, message_id):
    """
    Extract email details (id, subject, body, labels, archived status, spam status) from a message.
    
    Args:
        service: Gmail API service object
        message_id: The ID of the message to extract
        
    Returns:
        dict: Contains id, subject, body (first 500 chars), labels, is_archived, and is_spammed
    """
    try:
        message = service.users().messages().get(userId="me", id=message_id).execute()
        headers = message["payload"]["headers"]
        subject = next((h["value"] for h in headers if h["name"] == "Subject"), "(no subject)")
        from_addr = next((h["value"] for h in headers if h["name"] == "From"), "(no sender)")
        
        # Extract body
        body = ""
        if "parts" in message["payload"]:
            for part in message["payload"]["parts"]:
                if part["mimeType"] == "text/plain":
                    data = part["body"].get("data", "")
                    if data:
                        body = base64.urlsafe_b64decode(data).decode()
                    break
        else:
            data = message["payload"]["body"].get("data", "")
            if data:
                body = base64.urlsafe_b64decode(data).decode()
        
        # Extract labels and check for archived/spam status
        label_ids = message.get("labelIds", [])
        is_archived = "INBOX" not in label_ids
        is_spammed = "SPAM" in label_ids
        
        # Get label names for display
        label_names = []
        if label_ids:
            all_labels = service.users().labels().list(userId="me").execute().get("labels", [])
            label_map = {l["id"]: l["name"] for l in all_labels}
            label_names = [label_map.get(lid, lid) for lid in label_ids]
        
        return {
            "id": message_id,
            "subject": subject,
            "from": from_addr,
            "body": body[:500] if body else "(no content)",
            "labels": label_names,
            "is_archived": is_archived,
            "is_spammed": is_spammed
        }
    except Exception as e:
        return {
            "id": message_id,
            "subject": "(error reading subject)",
            "from": "(error)",
            "body": f"Error: {str(e)}",
            "labels": [],
            "is_archived": False,
            "is_spammed": False
        }


@tool
def list_emails(query: Optional[str] = None) -> str:
    """List the latest emails, optionally filtered by a search query.
    
    Args:
        query: Optional search query to filter emails
    """
    service = GmailAuth.get_service()
    results = service.users().messages().list(userId="me", q=query, maxResults=10).execute()
    messages = results.get("messages", [])
    
    if not messages:
        return json.dumps({"emails": [], "count": 0})
    
    emails = [extract_email_details(service, msg["id"]) for msg in messages]
    return json.dumps({"emails": emails, "count": len(emails)}, indent=2)


@tool
def search_emails(query: str) -> str:
    """Search emails by text query and return message IDs.
    
    Args:
        query: Text to search in emails
    """
    service = GmailAuth.get_service()
    results = service.users().messages().list(userId="me", q=query, maxResults=10).execute()
    messages = results.get("messages", [])
    
    if not messages:
        return json.dumps({"emails": [], "count": 0, "query": query})
    
    emails = [extract_email_details(service, msg["id"]) for msg in messages]
    return json.dumps({"emails": emails, "count": len(emails), "query": query}, indent=2)


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email to a recipient with subject and body.
    
    Args:
        to: Recipient email address
        subject: Email subject
        body: Email content
    """
    message = MIMEText(body)
    message["to"] = to
    message["subject"] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service = GmailAuth.get_service()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()
    return f"Email sent to {to}"


@tool
def reply_email(message_id: str, to: str, subject: str, body: str) -> str:
    """Reply to an existing email thread.
    
    Args:
        message_id: Original message ID to reply to
        to: Recipient email address
        subject: Email subject
        body: Email content
    """
    message = MIMEText(body)
    message["to"] = to
    message["subject"] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service = GmailAuth.get_service()
    service.users().messages().send(
        userId="me", body={"raw": raw, "threadId": message_id}
    ).execute()
    return f"Replied to email {message_id}"


@tool
def archive_email(message_id: str) -> str:
    """Move an email out of the inbox (archive it).
    
    Args:
        message_id: Message ID to archive
    """
    service = GmailAuth.get_service()
    service.users().messages().modify(
        userId="me", id=message_id, body={"removeLabelIds": ["INBOX"]}
    ).execute()
    return f"Archived email {message_id}"


@tool
def unarchive_email(message_id: str) -> str:
    """Move an email back to the inbox.
    
    Args:
        message_id: Message ID to unarchive
    """
    service = GmailAuth.get_service()
    service.users().messages().modify(
        userId="me", id=message_id, body={"addLabelIds": ["INBOX"]}
    ).execute()
    return f"Unarchived email {message_id}"


@tool
def label_email(message_id: str, label: str) -> str:
    """Add a label to an email. Creates the label if it does not exist.
    
    Args:
        message_id: Message ID to label
        label: Label name to add
    """
    service = GmailAuth.get_service()
    labels = service.users().labels().list(userId="me").execute().get("labels", [])
    label_id = None
    for l in labels:
        if l["name"] == label:
            label_id = l["id"]
            break
    if not label_id:
        label_id = service.users().labels().create(
            userId="me", body={"name": label}
        ).execute()["id"]

    service.users().messages().modify(
        userId="me", id=message_id, body={"addLabelIds": [label_id]}
    ).execute()
    return f"Labeled email {message_id} with {label}"


@tool
def unsubscribe_email(message_id: str) -> str:
    """Unsubscribe from an email by extracting the unsubscribe link from the email headers.
    
    Args:
        message_id: Message ID to unsubscribe from
    """
    service = GmailAuth.get_service()
    
    try:
        message = service.users().messages().get(userId="me", id=message_id).execute()
        headers = message["payload"]["headers"]
        
        # Look for List-Unsubscribe header
        unsubscribe_header = next(
            (h["value"] for h in headers if h["name"] == "List-Unsubscribe"),
            None
        )
        
        if not unsubscribe_header:
            return json.dumps({
                "success": False,
                "message": "No unsubscribe link found in this email",
                "message_id": message_id
            })
        
        # Parse the unsubscribe header (can be mailto: or http/https)
        unsubscribe_info = {
            "message_id": message_id,
            "unsubscribe_header": unsubscribe_header,
            "mailto_link": None,
            "http_link": None
        }
        
        # Extract mailto link
        if "mailto:" in unsubscribe_header:
            mailto_start = unsubscribe_header.find("mailto:")
            mailto_end = unsubscribe_header.find(",", mailto_start)
            if mailto_end == -1:
                mailto_end = unsubscribe_header.find(">", mailto_start)
            if mailto_end == -1:
                mailto_end = len(unsubscribe_header)
            unsubscribe_info["mailto_link"] = unsubscribe_header[mailto_start:mailto_end].strip()
        
        # Extract HTTP/HTTPS link
        http_match = None
        for prefix in ["https://", "http://"]:
            if prefix in unsubscribe_header:
                http_start = unsubscribe_header.find(prefix)
                http_end = unsubscribe_header.find(">", http_start)
                if http_end == -1:
                    http_end = unsubscribe_header.find(",", http_start)
                if http_end == -1:
                    http_end = unsubscribe_header.find(" ", http_start)
                if http_end == -1:
                    http_end = len(unsubscribe_header)
                http_match = unsubscribe_header[http_start:http_end].strip("<>")
                break
        
        unsubscribe_info["http_link"] = http_match
        
        # Move email to spam after extracting unsubscribe info
        service.users().messages().modify(
            userId="me", id=message_id, body={"addLabelIds": ["SPAM"]}
        ).execute()
        
        return json.dumps({
            "success": True,
            "message": "Unsubscribe information extracted and email marked as spam",
            "unsubscribe_info": unsubscribe_info
        }, indent=2)
        
    except Exception as e:
        return json.dumps({
            "success": False,
            "message": f"Error extracting unsubscribe info: {str(e)}",
            "message_id": message_id
        })