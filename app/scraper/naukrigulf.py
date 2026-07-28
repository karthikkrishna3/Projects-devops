import logging
import requests
from bs4 import BeautifulSoup
from app.scraper.base import BaseScraper
from datetime import datetime

class NaukriGulfScraper(BaseScraper):
    def fetch_jobs(self, country: str, page=None):
        logging.info(f"NaukriGulfScraper: Fetching jobs for {country}")
        jobs = []
        
        country_slug = country.lower().replace(" ", "-")
        url = f"https://www.naukrigulf.com/devops-jobs-in-{country_slug}"
        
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
            # Try finding standard job tuple/cards
            job_cards = soup.find_all('div', class_='srp-jobtuple-wrapper')
            
            for card in job_cards[:5]:
                title_elem = card.find('h2', class_='title')
                company_elem = card.find('a', class_='info-org')
                location_elem = card.find('li', class_='loc')
                
                if not title_elem:
                    continue
                    
                title = title_elem.text.strip()
                company = company_elem.text.strip() if company_elem else "N/A"
                location = location_elem.text.strip() if location_elem else country
                
                link_elem = title_elem.find('a') if title_elem else None
                apply_url = link_elem['href'] if link_elem and 'href' in link_elem.attrs else url
                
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
                    "source": "NaukriGulf"
                })
        except Exception as e:
            logging.error(f"NaukriGulfScraper: Exception occurred - {e}")
            
        return jobs
