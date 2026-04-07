# This is just a python script, not Python code
import smtplib
from email.mime.text import MIMEText

# Your credentials
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL = "rahatabdullah879@gmail.com"
PASSWORD = ""  # App password

def send_email(to_email, subject, body):
    # Create message
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL
    msg["To"] = to_email

    try:
        # Connect to server
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()  # Enable TLS
        server.login(EMAIL, PASSWORD)

        # Send email
        server.sendmail(EMAIL, to_email, msg.as_string())
        server.quit()

        print("Email sent successfully")

    except Exception as e:
        print("Error:", e)


# Example usage
send_email(
    to_email="rahatabdullah879@gmail.com",
    subject="Test Email from Python",
    body="Hello, this is a test email sent using Python SMTP."
)