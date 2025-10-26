# WhatsApp Resume Parser

Automates extraction of key details from resumes sent via WhatsApp and stores them in Google Sheets for easy tracking and management.

## Features

- Parses resumes in PDF format.
- Extracts key information such as:
  - Name
  - Email
  - Phone number
  - Skills
- Supports both structured and unstructured resumes.
- Automatically updates a Google Sheet for easy access and tracking.

## Tools & Technologies

- Python
- Google Sheets API
- WhatsApp API / Automation
- PDF parsing libraries

## Setup & Installation

1. Clone the repository:
```bash
git clone git@github.com:Dipesh2203/resume-parser-automation.git
```

2. Navigate into the project folder:
```bash
cd resume-parser-automation
```

3. Install required packages:
```bash
pip install -r requirements.txt
```

4. Configure credentials:
- Google Sheets API credentials
- WhatsApp API integration

5. Run the parser:
```bash
python app.py
```
