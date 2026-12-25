from ddgs import DDGS
from groq import Groq
from dotenv import load_dotenv
import os
import json
import re

load_dotenv()

client = Groq(api_key=os.getenv("grok_4a205c810839f7eb2b4f23f146a8aa21_369a28908e17938ad5f356fb4abd261cc8f39845604595ec1c4143ce77424acf"))


def extract_job_details(title, description):

    prompt = f"""
    Extract job information from this search result.

    Title: {title}
    Description: {description}

    Return JSON in this exact format:

    {{
        "job_title": "",
        "company": "",
        "required_skills": [],
        "experience": "",
        "location": "",
        "job_type": ""
    }}

    Rules:
    - Extract only information available in the text.
    - Do not invent skills or company names.
    - Use empty strings for unknown information.
    - required_skills must be a list of strings.
    - Return JSON only.
    """

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={"type": "json_object"},
            temperature=0,
            max_completion_tokens=2000
        )

        return json.loads(
            response.choices[0].message.content
        )

    except Exception as error:
        print("Job extraction error:", error)

        return {
            "job_title": title,
            "company": "",
            "required_skills": [],
            "experience": "",
            "location": "",
            "job_type": ""
        }


def search_jobs(profile, location="Lahore, Pakistan"):

    roles = profile.get("suitable_job_roles", [])

    if not roles:
        raise ValueError("No suitable job roles found.")

    jobs = []
    seen_links = set()

    for role in roles[:3]:

        query = (
            f"{role} jobs {location} "
            "hiring requirements Python"
        )

        print(f"\nSearching: {query}")

        try:
            results = DDGS().text(
                query,
                max_results=8
            )

            for item in results:

                link = item.get("href", "")
                title = item.get("title", "")
                description = item.get("body", "")

                if not link.startswith(("https://", "http://")):
                    continue

                if link in seen_links:
                    continue

                seen_links.add(link)

                details = extract_job_details(
                    title,
                    description
                )

                jobs.append({
                    "searched_role": role,
                    "title": details.get("job_title") or title,
                    "company": details.get("company", ""),
                    "description": description,
                    "required_skills": details.get(
                        "required_skills", []
                    ),
                    "experience": details.get("experience", ""),
                    "location": details.get("location", ""),
                    "job_type": details.get("job_type", ""),
                    "link": link
                })

        except Exception as error:
            print(f"Search failed for {role}: {error}")

    return jobs