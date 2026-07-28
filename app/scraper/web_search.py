import logging
import urllib.parse
from bs4 import BeautifulSoup
from app.scraper.base import BaseScraper
from datetime import datetime

class WebSearchScraper(BaseScraper):
    def fetch_jobs(self, country: str, page=None):
        logging.info(f"WebSearchScraper: Fetching jobs for {country} across the web via Bing")
        jobs = []
        
        # Searching the web for DevOps jobs. "apply" keyword helps find job descriptions
        query = f"DevOps jobs in {country} apply"
        encoded_query = urllib.parse.quote_plus(query)
        url = f"https://www.bing.com/search?q={encoded_query}"
        
        try:
            if page:
                page.goto(url, timeout=30000)
                page.wait_for_timeout(2000) # Give it a moment to load
                html = page.content()
            else:
                import requests
                headers = {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                }
                response = requests.get(url, headers=headers, timeout=10)
                html = response.text
                
            soup = BeautifulSoup(html, 'html.parser')
            # Bing results
            results = soup.find_all('li', class_='b_algo')
            
            for result in results[:5]: # Limit to 5
                try:
                    title_elem = result.find('h2')
                    if not title_elem:
                        continue
                        
                    link_elem = title_elem.find('a')
                    if not link_elem:
                        continue
                        
                    snippet_elem = result.find('p')
                    
                    title = link_elem.text.strip()
                    apply_url = link_elem.get('href', '').strip()
                    
                    if not apply_url.startswith('http'):
                        continue
                        
                    # Extract domain for company name guess
                    try:
                        domain = urllib.parse.urlparse(apply_url).netloc
                        company = domain.replace('www.', '').split('.')[0].title()
                    except:
                        company = "Unknown Web Source"
                        
                    snippet_text = snippet_elem.text.strip() if snippet_elem else ""
                    
                    # Parse details
                    experience, visa = self.parse_job_details(title + " " + snippet_text)
                    
                    jobs.append({
                        "company": company,
                        "title": title,
                        "country": country,
                        "city": country,  # Default to country if city not found
                        "experience": experience,
                        "salary": "Not specified",
                        "visa_sponsorship": visa,
                        "relocation": "Unknown",
                        "date_posted": datetime.now().strftime("%Y-%m-%d"),
                        "job_type": "Full-time",
                        "skills": "DevOps",
                        "apply_url": apply_url,
                        "source": "WebSearch"
                    })
                except Exception as ex:
                    logging.error(f"WebSearchScraper: Error parsing a search result - {ex}")
                    continue
                    
        except Exception as e:
            logging.error(f"WebSearchScraper: Exception occurred - {e}")
            
        return jobs
