"""Email address validator with MX and SMTP checks."""

import re
import dns.resolver
import smtplib
import socket
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class ValidationResult:
    """Email validation result."""
    email: str
    is_valid_format: bool
    has_mx_record: bool
    is_deliverable: Optional[bool]
    details: Dict[str, Any]


class EmailValidator:
    """
    Comprehensive email validator.
    
    Performs format validation, MX record checks, and SMTP verification.
    """
    
    EMAIL_REGEX = re.compile(
        r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    )
    
    DISPOSABLE_DOMAINS = {
        'tempmail.com', 'throwaway.email', 'guerrillamail.com',
        'mailinator.com', 'yopmail.com', 'temp-mail.org',
    }
    
    def __init__(self, check_smtp: bool = False, timeout: int = 5):
        """
        Initialize the validator.
        
        Args:
            check_smtp: Whether to perform SMTP verification.
            timeout: Timeout for network operations.
        """
        self.check_smtp = check_smtp
        self.timeout = timeout
    
    def validate(self, email: str) -> ValidationResult:
        """
        Validate an email address.
        
        Args:
            email: Email address to validate.
            
        Returns:
            ValidationResult with validation details.
        """
        email = email.strip().lower()
        
        # Format validation
        is_valid_format = bool(self.EMAIL_REGEX.match(email))
        
        # MX record check
        has_mx = False
        is_deliverable = None
        mx_records = []
        
        if is_valid_format:
            domain = email.split('@')[1]
            has_mx, mx_records = self._check_mx_records(domain)
            
            # SMTP check (optional and slow)
            if has_mx and self.check_smtp:
                is_deliverable = self._check_smtp(email, mx_records)
        
        return ValidationResult(
            email=email,
            is_valid_format=is_valid_format,
            has_mx_record=has_mx,
            is_deliverable=is_deliverable,
            details={
                'mx_records': mx_records,
                'is_disposable': self._is_disposable(email),
                'domain': email.split('@')[1] if is_valid_format else None,
            }
        )
    
    def _check_mx_records(self, domain: str) -> tuple:
        """Check MX records for a domain."""
        try:
            mx_records = dns.resolver.resolve(domain, 'MX')
            return True, [str(r.exchange) for r in mx_records]
        except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN):
            return False, []
        except Exception:
            return False, []
    
    def _check_smtp(self, email: str, mx_records: list) -> Optional[bool]:
        """Verify email via SMTP."""
        if not mx_records:
            return None
        
        try:
            server = smtplib.SMTP(timeout=self.timeout)
            server.connect(mx_records[0], 25)
            server.helo('test.com')
            server.mail('test@test.com')
            code, _ = server.rcpt(email)
            server.quit()
            
            return code == 250
        except Exception:
            return None
    
    def _is_disposable(self, email: str) -> bool:
        """Check if email uses a disposable domain."""
        domain = email.split('@')[1]
        return domain in self.DISPOSABLE_DOMAINS
    
    def batch_validate(self, emails: list) -> list:
        """Validate multiple emails."""
        return [self.validate(email) for email in emails]
