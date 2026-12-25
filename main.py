from agents.cv_agent import extract_docx_text, analyze_cv
from agents.job_agent import search_jobs
from agents.matching_agent import match_jobs

import json

print("Analyzing CV...")

cv_text = extract_docx_text("data/cv.docx")

profile = analyze_cv(cv_text)

print("\nCV Analysis Completed!")

print("\nSearching live jobs...")

jobs = search_jobs(profile)

print(f"\nTotal search results: {len(jobs)}")

print("\nMatching CV with jobs...")

matched_jobs = match_jobs(profile, jobs)

for i, job in enumerate(matched_jobs, start=1):

    print("\n" + "=" * 50)

    print(f"Job {i}")
    print("Title:", job["title"])
    print("Company:", job["company"])
    print("Role:", job["searched_role"])
    print("Location:", job["location"])
    print("Experience:", job["experience"])
    print("Required Skills:", job["required_skills"])

    if job["match_score"] is not None:
        print("Match Score:", job["match_score"], "%")
    else:
        print("Match Score: Insufficient job details")

    print("Matched Skills:", job["matched_skills"])
    print("Missing Skills:", job["missing_skills"])
    print("Apply Link:", job["link"])

print("\nJob search completed!")

from agents.skill_agent import generate_skill_roadmap

print("\nGenerating Skill Improvement Roadmap...")

roadmap = generate_skill_roadmap(profile, matched_jobs)

if roadmap:

    print("\n" + "=" * 50)
    print("PERSONALIZED SKILL ROADMAP")
    print("=" * 50)

    for section, items in roadmap.items():

        print(f"\n{section.replace('_', ' ').upper()}:")

        for i, item in enumerate(items, start=1):
            print(f"{i}. {item}")

else:
    print("Unable to generate roadmap.")
    
from agents.career_agent import career_counseling

print("\nGenerating Career Counseling...")

career = career_counseling(
    profile,
    matched_jobs,
    roadmap
)

if career:

    print("\n" + "=" * 50)
    print("AI CAREER COUNSELING")
    print("=" * 50)

    for section, items in career.items():

        print(f"\n{section.replace('_', ' ').upper()}:")

        if isinstance(items, list):

            for i, item in enumerate(items, start=1):
                print(f"{i}. {item}")

        else:
            print(items)

else:
    print("Unable to generate career advice.")