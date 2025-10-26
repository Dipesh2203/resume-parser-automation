import pdfplumber
from io import BytesIO
from openai import OpenAI
import os
from dotenv import load_dotenv
import json
import re

load_dotenv()

# need change if api change for ai

client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key= os.getenv("OPENAI_API_KEY")
)

def extract_text_from_pdf(file_storage):
    print("extracting text from pdf")
    text = ""
    with pdfplumber.open(file_storage) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def ai_parse_resume(text):
    print("Resume is sent to ai...")
    prompt = f"""
    Extract structured information from the following resume text.
    Return the result in valid JSON format with keys:  name, contact number, email, 1 project just name , total exprience in months (all added).
    and the triple backticks and extra characters should not be there and must work with json.loads(structured_json) without error.

    Resume Text:
    {text}
    """

    # need change if api change for ai-model
        
    response = client.chat.completions.create(
        # model="openai/gpt-4o",
        model="alibaba/tongyi-deepresearch-30b-a3b:free",
        # model="deepseek/deepseek-chat-v3.1:free",
        messages=[{"role": "user", "content": prompt}]
    )

    # The AI should return JSON string
    print("Resume data extracted.")
    return response.choices[0].message.content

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

def download_pdf_from_url(media_url: str):
    print("Resume received by server.")
    """
    Download a PDF from the given URL and return a BytesIO object.
    """
    response = media_url
    if response.status_code == 200:
        return BytesIO(response.content)  # file-like object for pdfplumbe
    else:
        raise ValueError(f"Failed to download PDF, status code: {response.status_code}")

