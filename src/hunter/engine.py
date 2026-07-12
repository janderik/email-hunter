"""Core email discovery engine."""

import re
from typing import List, Set, Dict, Any, Optional
from pathlib import Path
from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass
class EmailResult:
    """Represents a discovered email address."""
    email: str
    source: str
    confidence: float
    metadata: Optional[Dict[str, Any]] = None


class EmailHunter:
    """
    Main engine for email address discovery.
    
    Combines multiple sources and techniques to find email addresses.
    """
    
    # Common email patterns
    EMAIL_PATTERN = re.compile(
        r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    )
    
    # Common email obfuscation patterns
    OBFUSCATED_PATTERNS = [
        (r'\[at\]', '@'),
        (r'\[dot\]', '.'),
        (r' at ', '@'),
        (r' dot ', '.'),
        (r' \(at\) ', '@'),
        (r' \(dot\) ', '.'),
    ]
    
    def __init__(self):
        """Initialize the email hunter."""
        self._found_emails = set()
        self._sources = []
    
    def search_domain(
        self,
        domain: str,
        max_depth: int = 2,
        include_subdomains: bool = False
    ) -> List[EmailResult]:
        """
        Search for email addresses associated with a domain.
        
        Args:
            domain: Target domain to search.
            max_depth: Maximum crawl depth.
            include_subdomains: Whether to include subdomains.
            
        Returns:
            List of discovered email addresses.
        """
        results = []
        
        # Search common pages
        common_pages = [
            '/',
            '/contact',
            '/about',
            '/team',
            '/staff',
            '/people',
            '/about-us',
            '/contact-us',
        ]
        
        for page in common_pages:
            url = f"https://{domain}{page}"
            page_results = self._extract_emails_from_url(url)
            results.extend(page_results)
        
        # Search for email in page content
        from src.sources.web import WebSource
        web_source = WebSource()
        
        for page in common_pages:
            url = f"https://{domain}{page}"
            content = web_source.fetch_page(url)
            if content:
                emails = self._extract_emails_from_text(content, f"web:{domain}")
                results.extend(emails)
        
        return self._deduplicate(results)
    
    def search_name(
        self,
        name: str,
        domain: Optional[str] = None
    ) -> List[EmailResult]:
        """
        Generate and search for email patterns based on a name.
        
        Args:
            name: Full name (e.g., "John Doe").
            domain: Optional domain to generate patterns for.
            
        Returns:
            List of possible email addresses.
        """
        results = []
        
        # Parse name
        parts = name.lower().split()
        if len(parts) < 2:
            return results
        
        first = parts[0]
        last = parts[-1]
        
        # Generate common patterns
        patterns = [
            f"{first}.{last}",
            f"{first}{last}",
            f"{first[0]}{last}",
            f"{first}.{last[0]}",
            f"{last}.{first}",
            f"{last}{first}",
            f"{first}",
        ]
        
        if domain:
            for pattern in patterns:
                email = f"{pattern}@{domain}"
                results.append(EmailResult(
                    email=email,
                    source="pattern_generation",
                    confidence=0.5,
                    metadata={"pattern": pattern, "name": name}
                ))
        
        return results
    
    def search_text(
        self,
        text: str,
        source: str = "text"
    ) -> List[EmailResult]:
        """
        Extract email addresses from text.
        
        Args:
            text: Text to search.
            source: Source identifier.
            
        Returns:
            List of discovered emails.
        """
        # Deobfuscate common patterns
        deobfuscated = text
        for pattern, replacement in self.OBFUSCATED_PATTERNS:
            deobfuscated = re.sub(pattern, replacement, deobfuscated, flags=re.IGNORECASE)
        
        # Extract emails
        return self._extract_emails_from_text(deobfuscated, source)
    
    def _extract_emails_from_url(self, url: str) -> List[EmailResult]:
        """Extract emails from a URL."""
        try:
            from src.sources.web import WebSource
            source = WebSource()
            content = source.fetch_page(url)
            
            if content:
                return self._extract_emails_from_text(content, f"url:{url}")
        except Exception:
            pass
        
        return []
    
    def _extract_emails_from_text(
        self,
        text: str,
        source: str
    ) -> List[EmailResult]:
        """
        Extract email addresses from text content.
        
        Args:
            text: Text content.
            source: Source identifier.
            
        Returns:
            List of EmailResult objects.
        """
        results = []
        
        # Find all email matches
        emails = self.EMAIL_PATTERN.findall(text)
        
        for email in emails:
            email = email.lower().strip()
            
            # Basic validation
            if self._is_valid_email(email):
                results.append(EmailResult(
                    email=email,
                    source=source,
                    confidence=0.8,
                    metadata={"raw_match": email}
                ))
        
        return results
    
    def _is_valid_email(self, email: str) -> bool:
        """Basic email validation."""
        if len(email) > 254:
            return False
        
        if '..' in email:
            return False
        
        # Check for common false positives
        false_positives = [
            'example.com',
            'test.com',
            'domain.com',
            'email.com',
            'user@localhost',
        ]
        
        for fp in false_positives:
            if fp in email:
                return False
        
        return True
    
    def _deduplicate(self, results: List[EmailResult]) -> List[EmailResult]:
        """Remove duplicate emails."""
        seen = set()
        unique = []
        
        for result in results:
            if result.email not in seen:
                seen.add(result.email)
                unique.append(result)
        
        return unique
    
    def extract_from_file(self, file_path: str) -> List[EmailResult]:
        """
        Extract emails from a file.
        
        Args:
            file_path: Path to the file.
            
        Returns:
            List of discovered emails.
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        content = path.read_text(encoding='utf-8', errors='ignore')
        return self.search_text(content, source=f"file:{file_path.name}")
