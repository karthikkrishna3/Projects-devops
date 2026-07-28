import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import logging

def send_job_email(jobs_data):
    """
    Sends an HTML email containing the aggregated DevOps jobs.
    jobs_data: list of dicts with job details.
    """
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    sender_email = os.getenv("SMTP_USER", "karthirosy041@gmail.com")
    sender_password = os.getenv("SMTP_PASSWORD", "")
    recipient_email = os.getenv("RECIPIENT_EMAIL", "karthirosy041@gmail.com")

    if not sender_password:
        logging.warning("SMTP_PASSWORD not set. Skipping email sending.")
        return

    total_jobs = len(jobs_data)
    
    # Group by country & prioritize visa sponsorship
    jobs_by_country = {}
    for job in jobs_data:
        country = job.get("country", "Unknown")
        if country not in jobs_by_country:
            jobs_by_country[country] = []
        jobs_by_country[country].append(job)

    # Sort each country's jobs: Visa sponsorship (Yes) first
    for country in jobs_by_country:
        jobs_by_country[country].sort(
            key=lambda x: 0 if str(x.get("visa_sponsorship", "")).lower() in ["yes", "true", "sponsor"] else 1
        )

    # Build HTML content
    html_content = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; color: #333; }}
            h2 {{ color: #0056b3; }}
            h3 {{ color: #333; border-bottom: 2px solid #0056b3; padding-bottom: 5px; }}
            table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
            th, td {{ padding: 8px 12px; border: 1px solid #ddd; text-align: left; font-size: 14px; }}
            th {{ background-color: #f4f4f4; }}
            .visa-yes {{ background-color: #e6f4ea; }}
        </style>
    </head>
    <body>
        <h2>DevOps Job Aggregator Report</h2>
        <p><b>Total Jobs Found:</b> {total_jobs}</p>
    """

    for country, jobs in jobs_by_country.items():
        html_content += f"<h3>{country} ({len(jobs)} jobs)</h3>"
        if not jobs:
            html_content += "<p>No jobs found for this region in this run.</p>"
            continue
        
        html_content += """
        <table>
            <tr>
                <th>Provider</th>
                <th>Company</th>
                <th>Title</th>
                <th>Experience</th>
                <th>Visa Sponsorship</th>
                <th>Apply</th>
            </tr>
        """
        for job in jobs:
            is_visa = str(job.get("visa_sponsorship", "")).lower() in ["yes", "true", "sponsor"]
            row_class = "visa-yes" if is_visa else ""
            
            provider = job.get('source', 'Unknown')
            
            html_content += f"""
            <tr class="{row_class}">
                <td>{provider}</td>
                <td>{job.get('company', 'N/A')}</td>
                <td>{job.get('title', 'N/A')}</td>
                <td>{job.get('experience', 'N/A')}</td>
                <td>{job.get('visa_sponsorship', 'Unknown')}</td>
                <td><a href="{job.get('apply_url', '#')}" target="_blank">Apply Link</a></td>
            </tr>
            """
        html_content += "</table>"

    html_content += """
    </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"DevOps Job Report - {total_jobs} New Jobs"
    msg["From"] = sender_email
    msg["To"] = recipient_email

    msg.attach(MIMEText(html_content, "html"))

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        logging.info(f"Email successfully sent to {recipient_email}")
    except Exception as e:
        logging.error(f"Failed to send email: {e}")
