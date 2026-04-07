import config
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path


##################################################################################

def EmailSend(keepass_db, email_address, email_subject, email_body, salutation_name=None, pdf_path=None):
    """
    Send email to single address
    :param keepass_db: keepass database with credentials
    :param email_address: address that email will be sent to
    :param email_subject: subject of email
    :param email_body: body of the email without salutation
    :param salutation_name: will add "Dear {salutation_name}" to beginning of email if filled out, defaults to None
    :param pdf_path: will add attachment if path is filled out, defaults to None
    :return: 'SUCCESS' if no errors
    """
    email_credentials = keepass_db.find_entries(title=email_credentials, first=True)
    username = email_credentials.username
    password = email_credentials.password

    mimemsg = MIMEMultipart('mixed')
    mimemsg['From'] = email_sender
    mimemsg['To'] = email_address
    logo = config.BASE64LOGO
    mimemsg['Subject'] = email_subject
    if salutation_name is not None:
        msgText = MIMEText(f"""<p>Dear {salutation_name},</p>
            <p>{email_body}<p>
            <p>organization</p>
            <br><img src="data:image/png;base64,{logo}"/>""", 'html')
    else:
        msgText = MIMEText(f"""
            <p>{email_body}<p>
            <p>organization</p>
            <br><img src="data:image/png;base64,{logo}"/>""", 'html')
    mimemsg.attach(msgText)

    if pdf_path is not None:
        with open(Path(pdf_path), "rb") as attachment:
            mimefile = MIMEBase('application', 'octet-stream')
            mimefile.set_payload(attachment.read())
            encoders.encode_base64(mimefile)
            mimefile.add_header(u'Content-Disposition', u'attachment', filename=Path(pdf_path).name)
            mimemsg.attach(mimefile)
    connection = smtplib.SMTP(host='smtp.office365.com', port=587)
    connection.starttls()
    connection.login(username, password)
    connection.send_message(mimemsg)
    connection.quit()
    return 'SUCCESS'
