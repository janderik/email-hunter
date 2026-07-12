#!/usr/bin/env python3
"""
Email Hunter CLI.

A command-line tool for email address discovery.
"""

import argparse
import json
import sys
from pathlib import Path

from src.hunter.engine import EmailHunter
from src.validators.validator import EmailValidator


def search_command(args):
    """Execute the search command."""
    hunter = EmailHunter()
    
    print(f"[*] Searching for emails on: {args.domain}")
    
    try:
        results = hunter.search_domain(args.domain)
        
        print(f"[+] Found {len(results)} email addresses\n")
        
        for i, result in enumerate(results, 1):
            print(f"{i}. {result.email}")
            print(f"   Source: {result.source}")
            print(f"   Confidence: {result.confidence:.1%}")
            print()
        
        if args.output:
            output_data = [
                {'email': r.email, 'source': r.source, 'confidence': r.confidence}
                for r in results
            ]
            Path(args.output).write_text(json.dumps(output_data, indent=2))
            print(f"[+] Results saved to: {args.output}")
    
    except Exception as e:
        print(f"[-] Error: {e}")
        sys.exit(1)


def patterns_command(args):
    """Execute the patterns command."""
    hunter = EmailHunter()
    
    print(f"[*] Generating email patterns for: {args.name}")
    
    results = hunter.search_name(args.name, args.domain)
    
    print(f"\n[+] Generated {len(results)} patterns:\n")
    
    for result in results:
        print(f"  {result.email}")
    
    if args.output:
        output_data = [r.email for r in results]
        Path(args.output).write_text(json.dumps(output_data, indent=2))
        print(f"\n[+] Patterns saved to: {args.output}")


def validate_command(args):
    """Execute the validate command."""
    validator = EmailValidator(check_smtp=args.smtp_check)
    
    # Read emails from file
    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"[-] File not found: {args.input_file}")
        sys.exit(1)
    
    emails = [line.strip() for line in input_path.read_text().splitlines() if line.strip()]
    
    print(f"[*] Validating {len(emails)} email addresses...\n")
    
    results = validator.batch_validate(emails)
    
    valid = sum(1 for r in results if r.is_valid_format and r.has_mx_record)
    
    for result in results:
        status = "VALID" if (result.is_valid_format and result.has_mx_record) else "INVALID"
        print(f"[{status}] {result.email}")
        if args.verbose:
            print(f"  Format: {'OK' if result.is_valid_format else 'FAIL'}")
            print(f"  MX Records: {', '.join(result.details.get('mx_records', [])) or 'None'}")
            print()
    
    print(f"\n[+] Summary: {valid}/{len(emails)} valid emails")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Email Address Discovery Tool"
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Search command
    search_parser = subparsers.add_parser('search', help='Search for emails')
    search_parser.add_argument('domain', help='Domain to search')
    search_parser.add_argument('--output', '-o', help='Output file')
    search_parser.set_defaults(func=search_command)
    
    # Patterns command
    patterns_parser = subparsers.add_parser('patterns', help='Generate email patterns')
    patterns_parser.add_argument('--name', required=True, help='Name to generate patterns for')
    patterns_parser.add_argument('--domain', help='Domain for patterns')
    patterns_parser.add_argument('--output', '-o', help='Output file')
    patterns_parser.set_defaults(func=patterns_command)
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate emails')
    validate_parser.add_argument('input_file', help='File with emails')
    validate_parser.add_argument('--smtp-check', action='store_true')
    validate_parser.add_argument('--verbose', '-v', action='store_true')
    validate_parser.set_defaults(func=validate_command)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    args.func(args)


if __name__ == '__main__':
    main()
