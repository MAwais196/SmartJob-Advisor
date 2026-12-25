
def normalize_skill(skill):

    skill = skill.lower().strip()

    aliases = {
        "llm integration": "llm",
        "large language models": "llm",
        "large language model": "llm",
        "ai agents": "ai",
        "artificial intelligence": "ai",
        "machine learning": "ml",
        "scikit-learn": "sklearn",
        "rest apis": "api",
        "api integration": "api"
    }

    return aliases.get(skill, skill)


def match_jobs(profile, jobs):

    cv_skills = {
        normalize_skill(skill)
        for skill in profile.get("skills", [])
    }

    matched_jobs = []

    for job in jobs:

        required_skills = job.get("required_skills", [])

        matched_skills = []
        missing_skills = []

        for skill in required_skills:

            normalized = normalize_skill(skill)

            if normalized in cv_skills:
                matched_skills.append(skill)

            else:
                missing_skills.append(skill)

        if required_skills:

            score = round(
                len(matched_skills)
                / len(required_skills) * 100,
                2
            )

        else:
            score = None

        job["match_score"] = score
        job["matched_skills"] = matched_skills
        job["missing_skills"] = missing_skills

        matched_jobs.append(job)

    matched_jobs.sort(
        key=lambda x: (
            x["match_score"]
            if x["match_score"] is not None
            else -1
        ),
        reverse=True
    )

    return matched_jobs