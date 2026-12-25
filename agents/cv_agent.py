import os
import json
from groq import Groq
from dotenv import load_dotenv
from docx import Document

load_dotenv()

client = Groq(api_key=os.getenv("grok_4a205c810839f7eb2b4f23f146a8aa21_369a28908e17938ad5f356fb4abd261cc8f39845604595ec1c4143ce77424acf"))


def extract_docx_text(file_path):
    doc = Document(file_path)
    return "\n".join(p.text for p in doc.paragraphs)


def analyze_cv(cv_text):

    prompt = f"""
    Analyze the following CV.

    Return ONLY a valid JSON object.
    Follow this exact structure and data types:

    {{
        "name": "",
        "education": "",
        "skills": [],
        "experience": [
            {{
                "role": "",
                "company": "",
                "duration": "",
                "description": ""
            }}
        ],
        "projects": [
            {{
                "title": "",
                "description": ""
            }}
        ],
        "suitable_job_roles": [],
        "missing_skills": [],
        "career_suggestions": []
    }}

    Rules:
    - Education must be a string.
    - Skills must be a list of strings.
    - Experience must use the key "role".
    - Projects must use the key "title".
    - Do not add extra keys.
    - Do not use markdown.
    - Do not invent information about the candidate.

    CV:
    {cv_text}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": "You are a CV analysis assistant. Return valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0,
        max_completion_tokens=4000
    )

    result = json.loads(
        response.choices[0].message.content
    )

    return result