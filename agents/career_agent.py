from groq import Groq
from dotenv import load_dotenv
import os
import json

load_dotenv()

client = Groq(api_key=os.getenv("grok_4a205c810839f7eb2b4f23f146a8aa21_369a28908e17938ad5f356fb4abd261cc8f39845604595ec1c4143ce77424acf"))


def career_counseling(profile, matched_jobs, roadmap):

    job_summary = []

    for job in matched_jobs:
        job_summary.append({
            "title": job.get("title"),
            "company": job.get("company"),
            "match_score": job.get("match_score"),
            "missing_skills": job.get("missing_skills", [])
        })

    prompt = f"""
    You are a professional AI career counselor.

    Student CV Profile:
    {json.dumps(profile, ensure_ascii=False)}

    Job Matching Results:
    {json.dumps(job_summary, ensure_ascii=False)}

    Skill Roadmap:
    {json.dumps(roadmap, ensure_ascii=False)}

    Provide realistic career guidance for a university
    student based on their education, skills and experience.

    Return JSON in this exact format:

    {{
        "best_career_path": "",
        "recommended_roles": [],
        "internship_suggestions": [],
        "short_term_goals": [],
        "long_term_goals": [],
        "interview_preparation": [],
        "career_advice": []
    }}

    Rules:
    - Keep recommendations practical.
    - Consider the student's experience level.
    - Focus on entry-level opportunities.
    - Do not invent job vacancies or salaries.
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
        print("Career Counseling Error:", error)
        return {}