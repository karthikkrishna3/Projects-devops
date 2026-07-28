from abc import ABC, abstractmethod
import re

class BaseScraper(ABC):
    @abstractmethod
    def fetch_jobs(self, country: str, page=None):
        pass

    def parse_job_details(self, text: str):
        """Attempts to parse experience and visa sponsorship from text (e.g. title or snippet)"""
        text_lower = text.lower()
        
        # Visa Sponsorship
        visa = "Unknown"
        if any(word in text_lower for word in ["visa", "sponsor", "relocation"]):
            if "no visa" in text_lower or "no sponsor" in text_lower:
                visa = "No"
            else:
                visa = "Yes"
                
        # Experience
        experience = "Not specified"
        exp_match = re.search(r'(\d+)\s*(?:-|to)\s*(\d+)\s*years?', text_lower)
        if exp_match:
            experience = f"{exp_match.group(1)}-{exp_match.group(2)} years"
        else:
            exp_match_single = re.search(r'(\d+)\+?\s*years?', text_lower)
            if exp_match_single:
                experience = f"{exp_match_single.group(1)}+ years"
            elif "senior" in text_lower or "sr." in text_lower or "lead" in text_lower:
                experience = "Senior (5+ years)"
            elif "junior" in text_lower or "jr." in text_lower or "fresh" in text_lower:
                experience = "Junior (0-2 years)"
                
        return experience, visa
