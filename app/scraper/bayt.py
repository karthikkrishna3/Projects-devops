import logging
import requests
from bs4 import BeautifulSoup
from app.scraper.base import BaseScraper
from datetime import datetime

class BaytScraper(BaseScraper):
    def fetch_jobs(self, country: str, page=None):
        logging.info(f"BaytScraper: Fetching jobs for {country}")
        jobs = []
        country_slug = country.lower().replace(" ", "-")
        url = f"https://www.bayt.com/en/{country_slug}/jobs/q/devops/"
        
        try:
            if page:
                page.goto(url, timeout=30000)
                page.wait_for_timeout(2000) # Give it a moment to load JS
                html = page.content()
            else:
                # Fallback to requests if page not provided
                headers = {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                    "Accept-Language": "en-US,en;q=0.9"
                }
                response = requests.get(url, headers=headers, timeout=10)
                html = response.text
                
            soup = BeautifulSoup(html, 'html.parser')
            job_cards = soup.find_all('li', class_='has-pointer-d')
            
            for card in job_cards[:5]:
                title_elem = card.find('h2', class_='m0')
                company_elem = card.find('b', class_='p10r')
                location_elem = card.find('span', class_='t-mute')
                link_elem = title_elem.find('a') if title_elem else None
                
                if not title_elem:
                    continue
                    
                title = title_elem.text.strip()
                company = company_elem.text.strip() if company_elem else "N/A"
                location = location_elem.text.strip() if location_elem else country
                apply_url = "https://www.bayt.com" + link_elem['href'] if link_elem and 'href' in link_elem.attrs else url
                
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
                    "source": "Bayt"
                })
        except Exception as e:
            logging.error(f"BaytScraper: Exception occurred - {e}")
            
        return jobs
