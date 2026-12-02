from faker import Faker

from skills import SKILL_ALIASES


RESUME_STATUSES = ("draft", "submitted", "archived")


def generate_candidates(num_candidates=10):
    """Return unique candidate rows with fixture IDs starting at 1."""
    if not 0 <= num_candidates <= 100:
        raise ValueError("num_candidates must be between 0 and 100")

    fake = Faker()
    candidates = []
    for candidate_id in range(1, num_candidates + 1):
        candidates.append({
            "id": candidate_id,
            "name": fake.name().lower(),
            "email": fake.unique.email(),
            # candidate.phone is varchar(15); keep the number short and digit-only.
            "phone_number": fake.numerify("0#########"),
            "address": fake.address(),
        })
    return candidates

def generate_candidate_skills(candidates, skills):
    """Return candidate skill rows linked to the IDs in the supplied candidate and skill key rows."""
    candidate_skills = []
    for candidate in candidates:
        # Randomly assign 1 to 5 skills to each candidate
        num_skills = Faker().random.randint(1, 5)
        assigned_skills = Faker().random.sample(skills, num_skills)
        for skill in assigned_skills:
            candidate_skills.append({
                "candidate_id": candidate["id"],
                "skill_id": skill["id"],
            })
    return candidate_skills



def generate_resume(candidates, candidate_skills, skills):
    """Return one resume row per candidate, with text mentioning that candidate's skills.

    Each skill is written as its canonical name or one of its aliases, so the
    matcher has to resolve aliases back to skill keys.
    """
    fake = Faker()
    skill_names = {skill["id"]: skill["skill_name"] for skill in skills}

    skills_by_candidate = {}
    for row in candidate_skills:
        skills_by_candidate.setdefault(row["candidate_id"], []).append(
            skill_names[row["skill_id"]]
        )

    resumes = []
    for resume_id, candidate in enumerate(candidates, start=1):
        mentioned = [
            fake.random.choice((name, *SKILL_ALIASES[name]))
            for name in skills_by_candidate.get(candidate["id"], [])
        ]
        years = fake.random.randint(1, 15)
        resume_text = "\n".join([
            candidate["name"].title(),
            f"{candidate['email']} | {candidate['phone_number']}",
            "",
            "Summary",
            f"{fake.job()} with {years} years of experience. {fake.paragraph(nb_sentences=2)}",
            "",
            "Skills",
            ", ".join(mentioned) if mentioned else "N/A",
            "",
            "Experience",
            f"{fake.company()} ({fake.year()} - present): {fake.sentence(nb_words=12)}",
        ])
        resumes.append({
            "id": resume_id,
            "resume_text": resume_text,
            "version": 1,
            "status": fake.random.choice(RESUME_STATUSES),
            "candidate_id": candidate["id"],
        })
    return resumes
