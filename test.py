from openai import OpenAI
import json
import re

client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key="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",
)


from flask import Flask, request, jsonify
from io import BytesIO
import pdfplumber

app = Flask(__name__)

def parse_openai_json(content: str):
    """
    Takes OpenAI message content and returns a Python dict.
    Strips code fences and extra whitespace.
    """
    if not content:
        return None

    # Remove triple backticks and optional 'json'
    content = re.sub(r"```json|```", "", content, flags=re.IGNORECASE).strip()

    try:
        data = json.loads(content)
        return data
    except json.JSONDecodeError:
        # Try extracting JSON block from any text
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        else:
            print("No valid JSON found")
            return None

def extract_text_from_pdf(file_storage):
    text = ""
    with pdfplumber.open(BytesIO(file_storage.read())) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def ai_parse_resume(text):
    # Example using OpenAI GPT
    prompt = f"""
        Extract structured information from the following resume text.
        Return the result in valid JSON format with keys:  name, contact number, email, 1 project just name , total exprience in months (all added).
        and the triple backticks and extra characters should not be there and must work with json.loads(structured_json) without error.

        Resume Text:
        {text}
        """    
    response = client.chat.completions.create(
        # model="openai/gpt-4o",
        model="alibaba/tongyi-deepresearch-30b-a3b:free",
        messages=[{"role": "user", "content": prompt}]
    )
    # The AI should return JSON string
    return response.choices[0].message.content

def save_to_sheet(data):
    import gspread
    from oauth2client.service_account import ServiceAccountCredentials
    import json

    scope = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
    client = gspread.authorize(creds)

    sheet = client.open("ResumeData").sheet1  # your sheet name

    # Safely flatten values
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

    clean_data = [stringify(v) for v in data.values()]

    sheet.append_row(clean_data)

@app.route("/receive", methods=["POST"])
def receive_message():
    uploaded_file = request.files.get("file")
    if uploaded_file:
        text = extract_text_from_pdf(uploaded_file)
        structured_json = ai_parse_resume(text)
        parsed_json = parse_openai_json(structured_json)
        save_to_sheet(parsed_json)
        return jsonify({"parsed_data": parsed_json}), 200
    else:
        return "No file found", 400

if __name__ == "__main__":
    app.run(port=5000, debug=True)


