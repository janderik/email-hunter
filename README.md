# Email Hunter

[![Python 3.8+](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](http://makeapullrequest.com)

A powerful email address discovery tool for OSINT investigations. Find email addresses across websites, social media platforms, and public databases.

## Features

- **Multi-source discovery** - Search websites, social media, and public records
- **Email validation** - Verify email addresses with MX and SMTP checks
- **Pattern generation** - Generate common email patterns from names
- **Domain enumeration** - Find all email addresses for a domain
- **Export formats** - JSON, CSV, and text output
- **Rate limiting** - Built-in throttling for responsible use

## Architecture

```
email-hunter/
├── src/
│   ├── hunter/           # Core discovery engine
│   │   ├── engine.py     # Main search engine
│   │   └── scraper.py    # Web scraper
│   ├── sources/          # Data sources
│   │   ├── web.py        # Website scraping
│   │   ├── social.py     # Social media
│   │   └── breach.py     # Breach databases
│   └── validators/       # Email validation
│       └── validator.py  # Validation checks
├── cli.py               # Command line interface
└── requirements.txt     # Python dependencies
```

## Installation

```bash
git clone https://github.com/janderik/email-hunter.git
cd email-hunter
pip install -r requirements.txt
```

## Usage

### Search a website

```bash
python cli.py search example.com
```

### Search social media

```bash
python cli.py social --platform twitter --query "john doe"
```

### Validate emails

```bash
python cli.py validate emails.txt
```

### Generate patterns

```bash
python cli.py patterns --name "John Doe" --domain example.com
```

### Export results

```bash
python cli.py search example.com --output results.json --format json
```

## Email Sources

| Source | Type | Notes |
|--------|------|-------|
| Websites | Direct | Scrape web pages for email patterns |
| Social Media | API/Scrape | LinkedIn, Twitter, GitHub |
| Public Records | Search | Government, business directories |
| DNS Records | MX/SPF | Mail server verification |

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This tool is intended for educational and legitimate OSINT purposes only. Users are responsible for compliance with applicable laws and regulations.
