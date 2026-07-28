import logging
import requests
from bs4 import BeautifulSoup
from app.scraper.base import BaseScraper
from datetime import datetime

class LinkedInScraper(BaseScraper):
    def fetch_jobs(self, country: str, page=None):
        logging.info(f"LinkedInScraper: Fetching jobs for {country}")
        jobs = []
        url = f"https://www.linkedin.com/jobs/search?keywords=DevOps&location={country}"
        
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
            job_cards = soup.find_all('div', class_='base-card')
            
            for card in job_cards[:5]:  # Limit to 5 jobs per country for now
                title_elem = card.find('h3', class_='base-search-card__title')
                company_elem = card.find('h4', class_='base-search-card__subtitle')
                location_elem = card.find('span', class_='job-search-card__location')
                link_elem = card.find('a', class_='base-card__full-link')
                
                title = title_elem.text.strip() if title_elem else "N/A"
                company = company_elem.text.strip() if company_elem else "N/A"
                location = location_elem.text.strip() if location_elem else "N/A"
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
                    "source": "LinkedIn"
                })
        except Exception as e:
            logging.error(f"LinkedInScraper: Exception occurred - {e}")
            
        return jobs

