import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import get_settings


class EmailService:
    """Sends interview invitation emails via SMTP."""

    def __init__(self):
        self.settings = get_settings()

    def send_interview_invitation(
        self, to_email: str, candidate_name: str,
        job_title: str, job_description: str,
        interview_link: str, expires_at: str
    ) -> bool:
        subject = f"Interview Invitation - {job_title}"

        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; background: #f5f5f5; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 8px; padding: 30px;">
                <h1 style="color: #1d9bf0;">AI Interview System</h1>
                <h2>Interview Invitation</h2>
                
                <p>Dear <strong>{candidate_name}</strong>,</p>
                
                <p>You have been invited to an interview for the following position:</p>
                
                <div style="background: #f8f9fa; padding: 16px; border-radius: 8px; margin: 16px 0;">
                    <h3 style="margin-top: 0; color: #333;">{job_title}</h3>
                    <p style="color: #666;">{job_description[:300]}{'...' if len(job_description) > 300 else ''}</p>
                </div>
                
                <h3>Important Instructions:</h3>
                <ul>
                    <li>Ensure you have a <strong>stable internet connection</strong></li>
                    <li>Use a <strong>laptop/desktop with webcam and microphone</strong></li>
                    <li>Find a <strong>quiet, well-lit room</strong></li>
                    <li>Keep your <strong>ID ready</strong> for verification</li>
                    <li>The interview will be <strong>AI-conducted with proctoring</strong></li>
                    <li>Do not switch tabs or leave the interview window</li>
                    <li>This link expires on: <strong>{expires_at}</strong></li>
                </ul>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{interview_link}" 
                       style="background: #1d9bf0; color: white; padding: 14px 32px; 
                              text-decoration: none; border-radius: 8px; font-size: 16px; font-weight: bold;">
                        Start Interview
                    </a>
                </div>
                
                <p style="color: #999; font-size: 12px;">
                    If the button does not work, copy and paste this link into your browser:<br>
                    <a href="{interview_link}">{interview_link}</a>
                </p>
                
                <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
                <p style="color: #999; font-size: 11px;">
                    This is an automated message from AI Interview System. Do not reply to this email.
                </p>
            </div>
        </body>
        </html>
        """

        return self._send_email(to_email, subject, html_body)

    def _send_email(self, to_email: str, subject: str, html_body: str) -> bool:
        try:
            msg = MIMEMultipart("alternative")
            msg["From"] = f"{self.settings.smtp_from_name} <{self.settings.smtp_from_email}>"
            msg["To"] = to_email
            msg["Subject"] = subject
            msg.attach(MIMEText(html_body, "html"))

            if self.settings.smtp_use_tls:
                server = smtplib.SMTP(self.settings.smtp_host, self.settings.smtp_port)
                server.starttls()
            else:
                server = smtplib.SMTP(self.settings.smtp_host, self.settings.smtp_port)

            if self.settings.smtp_username and self.settings.smtp_password:
                server.login(self.settings.smtp_username, self.settings.smtp_password)

            server.sendmail(self.settings.smtp_from_email, to_email, msg.as_string())
            server.quit()
            return True
        except Exception as e:
            print(f"[EmailService] Failed to send email: {e}")
            return False
