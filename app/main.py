# --- 1. Standard Library & Environment Setup ---
import os
import sys
# Add the project root to the system path so modules can be imported correctly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
#28-07-2026
import logging
from datetime import datetime
import time

# Load environment variables from the .env file (e.g. email credentials, sheet IDs)
from dotenv import load_dotenv
load_dotenv()

# --- 2. Custom Scraper Modules ---
from app.scraper.linkedin import LinkedInScraper
from app.scraper.bayt import BaytScraper
from app.scraper.naukrigulf import NaukriGulfScraper
from app.scraper.jobstreet import JobStreetScraper
from app.scraper.web_search import WebSearchScraper

# --- 3. Output Handlers ---
from app.sheets import update_google_sheets
from app.email_service import send_job_email

# Constants
LOG_PATH = os.path.join(os.getcwd(), 'logs', 'jobs.log')
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

# Setup Logging
logging.basicConfig(filename=LOG_PATH, level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

from playwright.sync_api import sync_playwright

def run_job_aggregation():
    """Main process function that orchestrates the job scraping and reporting."""
    logging.info("Running job aggregation task...")
    start_time = time.time()
    try:
        # --- 4. Initialize Scrapers ---
        # Instantiate all the different job board scrapers
        scrapers = [
            LinkedInScraper(),
            BaytScraper(),
            NaukriGulfScraper(),
            JobStreetScraper()
        ]
        
        # Define the target countries/regions to search in
        countries = ["UAE", "Singapore", "Malaysia", "Chennai, India", "Bangalore, India"]
        
        # A master list to hold all the job dictionaries gathered from every source
        all_jobs = []
        
        # --- 5. Browser Automation Setup ---
        # Launch Playwright to run a headless Chromium browser instance
        # This allows scrapers to load JavaScript-heavy pages if necessary
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            # --- 6. Execution Loop ---
            # Loop through every configured scraper
            for scraper in scrapers:
                scraper_name = scraper.__class__.__name__
                
                # Loop through every configured region for the current scraper
                for country in countries:
                    elapsed = int(time.time() - start_time)
                    print(f"[{elapsed}s elapsed] Currently processing scraper: {scraper_name} in {country}...")
                    logging.info(f"[{scraper_name}] Searching in {country}...")
                    try:
                        # Fetch the jobs and extend the master list with the results
                        jobs = scraper.fetch_jobs(country, page=page)
                        all_jobs.extend(jobs)
                    except Exception as e:
                        logging.error(f"Error fetching jobs from {scraper_name} for {country}: {e}")
            
            # Gracefully close the browser after all scraping is complete
            browser.close()
            
        logging.info(f"Successfully aggregated {len(all_jobs)} jobs.")
        
        # --- 7. Data Output (Google Sheets) ---
        # Push all the gathered jobs to the configured Google Spreadsheet
        update_google_sheets(all_jobs)
        
        # --- 8. Notification (Email Trigger) ---
        # Send an email notification summarizing the newly found jobs
        send_job_email(all_jobs)
        
        logging.info("Job aggregation cycle completed successfully.")
        
        total_time = int(time.time() - start_time)
        print(f"Aggregation complete in {total_time} seconds! Total jobs found: {len(all_jobs)}")
    except Exception as e:
        logging.error(f"Error during job aggregation: {e}")

if __name__ == "__main__":
    print("Starting DevOps Job Aggregator...")
    run_job_aggregation()
    print("DevOps Job Aggregator finished successfully.")
