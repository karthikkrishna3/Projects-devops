import os
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import logging

def update_google_sheets(jobs_data):
    """
    Appends job rows to respective worksheets (UAE, Singapore, Malaysia) in Google Sheets.
    """
    creds_path = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
    sheet_name = os.getenv("GOOGLE_SHEET_NAME", "DevOps Abroad Jobs")

    if not os.path.exists(creds_path):
        logging.warning(f"Google Sheets credentials file not found at {creds_path}. Skipping sheets update.")
        return

    try:
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name(creds_path, scope)
        client = gspread.authorize(creds)

        spreadsheet = client.open(sheet_name)
        
        # Organize jobs by country
        jobs_by_country = {"UAE": [], "Singapore": [], "Malaysia": []}
        for job in jobs_data:
            country = job.get("country", "UAE")
            if country in jobs_by_country:
                row = [
                    job.get("company", ""),
                    job.get("title", ""),
                    job.get("country", ""),
                    job.get("city", ""),
                    job.get("experience", ""),
                    job.get("salary", ""),
                    job.get("visa_sponsorship", ""),
                    job.get("relocation", ""),
                    job.get("date_posted", ""),
                    job.get("job_type", ""),
                    job.get("skills", ""),
                    job.get("apply_url", ""),
                    job.get("source", "")
                ]
                jobs_by_country[country].append(row)

        for country, rows in jobs_by_country.items():
            if not rows:
                continue
            try:
                worksheet = spreadsheet.worksheet(country)
            except gspread.exceptions.WorksheetNotFound:
                worksheet = spreadsheet.add_worksheet(title=country, rows="1000", cols="20")
                # Add headers
                headers = [
                    "Company", "Job Title", "Country", "City", "Experience", 
                    "Salary", "Visa Sponsorship", "Relocation", "Date Posted", 
                    "Job Type", "Skills", "Direct Apply URL", "Source Website"
                ]
                worksheet.append_row(headers)

            # Append rows
            for row in rows:
                worksheet.append_row(row)
        
        logging.info("Google Sheets updated successfully.")
    except Exception as e:
        logging.error(f"Failed to update Google Sheets: {e}")
