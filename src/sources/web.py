"""Web source for email discovery."""

import requests
from typing import Optional
from urllib.parse import urljoin, urlparse


class WebSource:
    """
    Web source for discovering email addresses.
    
    Scrapes web pages to extract email addresses.
    """
    
    HEADERS = {
        'User-Agent': (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/120.0.0.0 Safari/537.36'
        )
    }
    
    def __init__(self, timeout: int = 10):
        """Initialize the web source."""
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)
    
    def fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch a web page and return its content.
        
        Args:
            url: URL to fetch.
            
        Returns:
            Page content or None on error.
        """
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            return response.text
        except requests.RequestException:
            return None
    
    def search_domain(self, domain: str) -> list:
        """Search common pages on a domain."""
        pages = [
            '/',
            '/contact',
            '/about',
            '/contact.html',
            '/contactus.html',
        ]
        
        results = []
        for page in pages:
            url = f"https://{domain}{page}"
            content = self.fetch_page(url)
            if content:
                results.append({
                    'url': url,
                    'content': content
                })
        
        return results
