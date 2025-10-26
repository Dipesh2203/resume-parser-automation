import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os
from dotenv import load_dotenv
import json

load_dotenv()   

def get_sheet():
    scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/drive.file"
    ]
    creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
    client = gspread.authorize(creds)
    sheet_name = os.getenv("GOOGLE_SHEET_NAME")
    return client.open(sheet_name).sheet1


def save_to_sheet(data):

    # need change if permission changed for google sheet
    scope = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
    client = gspread.authorize(creds)

    sheet = client.open("ResumeData").sheet1  # shared sheet name ResumeData

    def stringify(value):
        if isinstance(value, list):
            # Convert list of dicts or list of strings
            return ", ".join(
                json.dumps(v) if isinstance(v, dict) else str(v)
                for v in value
            )
        elif isinstance(value, dict):
            # Convert dict to JSON string
            return json.dumps(value)
        else:
            return str(value)

    clean_data = [stringify(v) for v in data[2].values()]
    row = [data[0], data[1]] + clean_data

    sheet.append_row(row)
    print("Basic details saved to google sheet" , sheet)

