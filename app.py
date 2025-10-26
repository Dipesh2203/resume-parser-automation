import requests
from flask import Flask, request
from parser import extract_text_from_pdf, ai_parse_resume,parse_openai_json, download_pdf_from_url
from sheet import save_to_sheet
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv
import os


load_dotenv()   
app = Flask(__name__)
ACCOUNT_SID = os.getenv("ACCOUNT_SID")
AUTH_TOKEN = os.getenv("AUTH_TOKEN")


@app.route("/receive", methods=["POST"])
def receive_message():
    # WhatsApp message body
    sender = request.form.get("From")
    msg_body = request.form.get("Body")
    media_url = request.form.get("MediaUrl0")
    if sender and sender.startswith("whatsapp:"):
        sender = sender.replace("whatsapp:", "")
    if media_url:
        # Download the file from Twilio’s media URL
        file_resp = requests.get(media_url, auth=HTTPBasicAuth(ACCOUNT_SID, AUTH_TOKEN), stream=True)
        if file_resp:
            pdf_file = download_pdf_from_url(file_resp)
            text = extract_text_from_pdf(pdf_file)  
            parsed_json = ai_parse_resume(text)
            s_parsed_json = parse_openai_json(parsed_json)
            row = [sender,msg_body, s_parsed_json]
            save_to_sheet(row)
            return "Resume processed successfully", 200
        else:
            return "no file found",400
    elif msg_body:
        # Optional: handle plain text messages (e.g., “hi”)
        print("Received text:", msg_body)
        return "Text received", 200
    else:
        return "No file or text found", 400

if __name__ == "__main__":
    app.run(port=5000, debug=True)





