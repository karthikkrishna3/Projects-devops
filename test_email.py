
import os
import sys
sys.path.append(os.path.abspath('C:/c/Users/acer/DevOpsJobAggregator'))

from dotenv import load_dotenv
from app.email_service import send_job_email

load_dotenv(os.path.join(os.path.abspath('C:/c/Users/acer/DevOpsJobAggregator'), '.env'))

sample_jobs = [
    {
        "company": "CloudTech Solutions UAE",
        "title": "Senior DevOps Engineer",
        "country": "UAE",
        "city": "Dubai",
        "experience": "3-4 years",
        "salary": "$80,000 / yr",
        "visa_sponsorship": "Yes",
        "relocation": "Provided",
        "date_posted": "2026-07-23",
        "job_type": "Full-time",
        "skills": "AWS, Kubernetes, Terraform, Docker",
        "apply_url": "https://example.com/apply/uae-devops",
        "source": "LinkedIn"
    },
    {
        "company": "SingaCloud Pte Ltd",
        "title": "Platform Engineer",
        "country": "Singapore",
        "city": "Singapore",
        "experience": "3 years",
        "salary": "SGD 100,000 / yr",
        "visa_sponsorship": "Employment Pass",
        "relocation": "Yes",
        "date_posted": "2026-07-23",
        "job_type": "Full-time",
        "skills": "GCP, Kubernetes, CI/CD, Python",
        "apply_url": "https://example.com/apply/sg-platform",
        "source": "Indeed"
    },
    {
        "company": "KL Infra Systems",
        "title": "Site Reliability Engineer",
        "country": "Malaysia",
        "city": "Kuala Lumpur",
        "experience": "4 years",
        "salary": "MYR 120,000 / yr",
        "visa_sponsorship": "Work permit sponsored",
        "relocation": "Negotiable",
        "date_posted": "2026-07-23",
        "job_type": "Full-time",
        "skills": "Azure, Prometheus, Grafana, Linux",
        "apply_url": "https://example.com/apply/my-sre",
        "source": "Wellfound"
    }
]

print("Triggering test email dispatch to karthirosy041@gmail.com...")
try:
    send_job_email(sample_jobs)
    print("Test email execution finished. Check your inbox!")
except Exception as e:
    print(f"Error sending test email: {e}")
