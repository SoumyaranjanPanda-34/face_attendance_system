import smtplib
from email.mime.text import MIMEText

EMAIL = "pandasoumyaranjan15@gmail.com"
PASSWORD = "hrhjnmbqywjkbepo"   # ← paste here

def send_email(to_email, subject, message):
    msg = MIMEText(message)
    msg['Subject'] = subject
    msg['From'] = EMAIL
    msg['To'] = to_email

    try:
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(EMAIL, PASSWORD)
        server.sendmail(EMAIL, to_email, msg.as_string())
        server.quit()
        print("Email sent successfully")

    except Exception as e:
        print("Error:", e)

