import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# SMTP server configuration
SMTP_SERVER_HOST = "localhost"        # SMTP server host (example: localhost for testing)
SMTP_SERVER_PORT = 1025               # SMTP server port

# Sender credentials
SENDER_ADDRESS = "HMS@donotreply.in"
SENDER_PASSWORD = ""                  # Password if authentication is required


def send_email(to_address, subject, message, content="html", attachment_file=None):
    """
    Function to send email with optional attachment.
    """

    # Create multipart email message
    msg = MIMEMultipart()

    msg['From'] = SENDER_ADDRESS
    msg['To'] = to_address
    msg['Subject'] = subject

    # Attach email body
    if content == "html":
        msg.attach(MIMEText(message, "html"))
    else:
        msg.attach(MIMEText(message, "plain"))

    # Attach file if provided
    if attachment_file:
        with open(attachment_file, 'rb') as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())

        # Encode attachment in base64
        encoders.encode_base64(part)

        # Add header for attachment
        part.add_header(
            "Content-Disposition",
            f"attachment; filename={attachment_file}"
        )

        msg.attach(part)

    # Connect to SMTP server
    s = smtplib.SMTP(host=SMTP_SERVER_HOST, port=SMTP_SERVER_PORT)

    # Login if required
    # s.login(SENDER_ADDRESS, SENDER_PASSWORD)

    # Send email
    s.send_message(msg)

    # Close connection
    s.quit()

    return True