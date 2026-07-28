import logging
import requests
from bs4 import BeautifulSoup
from app.scraper.base import BaseScraper
from datetime import datetime

class JobStreetScraper(BaseScraper):
    def fetch_jobs(self, country: str, page=None):
        logging.info(f"JobStreetScraper: Fetching jobs for {country}")
        jobs = []
        
        # Domain mapping
        domain = ""
        country_lower = country.lower()
        if "singapore" in country_lower:
            domain = "com.sg"
        elif "malaysia" in country_lower:
            domain = "com.my"
        else:
            logging.info(f"JobStreetScraper: Skipping {country} as it is not typically supported by JobStreet directly.")
            return jobs
            
        url = f"https://www.jobstreet.{domain}/devops-jobs"
        
        try:
            if page:
                page.goto(url, timeout=30000)
                page.wait_for_timeout(2000) # Give it a moment to load JS
                html = page.content()
            else:
                headers = {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                    "Accept-Language": "en-US,en;q=0.9"
                }
                response = requests.get(url, headers=headers, timeout=10)
                html = response.text
                
            soup = BeautifulSoup(html, 'html.parser')
            # JobStreet typically uses an article tag or a div with data-automation="normalJob"
            job_cards = soup.find_all('article')
            
            for card in job_cards[:5]:
                title_elem = card.find('a', {'data-automation': 'jobTitle'})
                company_elem = card.find('a', {'data-automation': 'jobCompany'})
                location_elem = card.find('a', {'data-automation': 'jobLocation'})
                
                if not title_elem:
                    continue
                    
                title = title_elem.text.strip()
                company = company_elem.text.strip() if company_elem else "N/A"
                location = location_elem.text.strip() if location_elem else country
                
                apply_url = "https://www.jobstreet." + domain + title_elem['href'] if 'href' in title_elem.attrs else url
                
                experience, visa = self.parse_job_details(title)
                
                jobs.append({
                    "company": company,
                    "title": title,
                    "country": country,
                    "city": location,
                    "experience": experience,
                    "salary": "Not specified",
                    "visa_sponsorship": visa,
                    "relocation": "Unknown",
                    "date_posted": datetime.now().strftime("%Y-%m-%d"),
                    "job_type": "Full-time",
                    "skills": "DevOps",
                    "apply_url": apply_url,
                    "source": "JobStreet"
                })
        except Exception as e:
            logging.error(f"JobStreetScraper: Exception occurred - {e}")
            
        return jobs
