import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import logging
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from dotenv import load_dotenv

from app.scraper.linkedin import LinkedInScraper
from app.scraper.bayt import BaytScraper
from app.scraper.naukrigulf import NaukriGulfScraper
from app.scraper.jobstreet import JobStreetScraper
from app.scraper.web_search import WebSearchScraper
from app.sheets import update_google_sheets
from app.email_service import send_job_email

load_dotenv()

# Constants
LOG_PATH = os.path.join(os.getcwd(), 'logs', 'jobs.log')
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

# Setup Logging
logging.basicConfig(filename=LOG_PATH, level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

from playwright.sync_api import sync_playwright

def run_job_aggregation():
    logging.info("Running job aggregation task...")
    try:
        scrapers = [
            LinkedInScraper(),
            BaytScraper(),
            NaukriGulfScraper(),
            JobStreetScraper(),
            WebSearchScraper()
        ]
        countries = ["UAE", "Singapore", "Malaysia", "Chennai, India", "Bangalore, India"]
        all_jobs = []
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            for scraper in scrapers:
                scraper_name = scraper.__class__.__name__
                for country in countries:
                    logging.info(f"[{scraper_name}] Searching in {country}...")
                    try:
                        jobs = scraper.fetch_jobs(country, page=page)
                        all_jobs.extend(jobs)
                    except Exception as e:
                        logging.error(f"Error fetching jobs from {scraper_name} for {country}: {e}")
            
            browser.close()
            
        logging.info(f"Successfully aggregated {len(all_jobs)} jobs.")
        
        # Update Google Sheets
        update_google_sheets(all_jobs)
        
        # Send Email notification
        send_job_email(all_jobs)
        
        logging.info("Job aggregation cycle completed successfully.")
    except Exception as e:
        logging.error(f"Error during job aggregation: {e}")

if __name__ == "__main__":
    # Schedule twice daily
    scheduler = BlockingScheduler()
    scheduler.add_job(run_job_aggregation, 'cron', hour=20, minute=0)
    scheduler.add_job(run_job_aggregation, 'cron', hour=8, minute=0)
    logging.info("Scheduler started.")
    print("DevOps Job Aggregator Scheduler is running... (Press Ctrl+C to exit)")
    
    # Run once immediately for verification if desired, otherwise let scheduler wait
    # run_job_aggregation()
    
    scheduler.start()
