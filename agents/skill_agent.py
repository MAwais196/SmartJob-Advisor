from groq import Groq
from dotenv import load_dotenv
import os
import json

load_dotenv()

client = Groq(api_key=os.getenv("grok_4a205c810839f7eb2b4f23f146a8aa21_369a28908e17938ad5f356fb4abd261cc8f39845604595ec1c4143ce77424acf"))


def generate_skill_roadmap(profile, matched_jobs):

    skills = profile.get("skills", [])
    roles = profile.get("suitable_job_roles", [])
    missing = profile.get("missing_skills", [])

    job_gaps = []

    for job in matched_jobs:
        job_gaps.extend(job.get("missing_skills", []))

    all_missing = list(set(missing + job_gaps))

    prompt = f"""
    You are an AI career skill improvement advisor.

    Current Skills: {skills}
    Target Roles: {roles}
    Missing Skills: {all_missing}

    Create a practical learning roadmap for a university student.

    Return JSON in this format:

    {{
        "priority_skills": [],
        "30_days": [],
        "60_days": [],
        "90_days": [],
        "project_ideas": [],
        "learning_resources": []
    }}

    Rules:
    - Focus on free learning resources.
    - Prioritize missing skills.
    - Suggest practical projects.
    - Return JSON only.
    """

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
            max_completion_tokens=2500
        )

        return json.loads(
            response.choices[0].message.content
        )

    except Exception as error:
        print("Skill roadmap error:", error)
        return {}