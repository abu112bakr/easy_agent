import smtplib
from email.mime.text import MIMEText
from langchain_core.tools import tool

#from dotenv import load_dotenv
import os
# load_dotenv()

# Your credentials
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL = os.getenv("EMAIL") #"abu.hasnath@gigatechltd.com"
PASSWORD = os.getenv("PASSWORD") #"sjvh nmqw zkji mxdp"  # App password
#EMAIL = "abu.hasnath@gigatechltd.com"
#PASSWORD = "sjvh nmqw zkji mxdp"  # App password

@tool
def send_email(to_email: str, subject: str, body: str) -> str:
    """Sends an email to a given address with a subject and body. Use this when the user wants to send an email."""
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL
    msg["To"] = to_email

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL, PASSWORD)
        server.sendmail(EMAIL, to_email, msg.as_string())
        server.quit()
        return f"Email sent successfully to {to_email}"

    except Exception as e:
        return f"Error sending email: {str(e)}"