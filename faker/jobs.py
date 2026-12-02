from faker import Faker

def generate_jobs(num_jobs=10,skills=[]):
    """Return (job rows, job skill rows) with fixture IDs starting at 1."""
    if not 0 <= num_jobs <= 100:
        raise ValueError("num_jobs must be between 0 and 100")
    if not skills:
        raise ValueError("skills list cannot be empty")
    fake = Faker()
    jobs = []
    jobs_skills = []
    for job_id in range(1, num_jobs + 1):
        # Sample without replacement so a job never requires the same skill twice.
        descrpiton_skils = fake.random.sample(skills, fake.random.randint(1, min(len(skills), 20)))
        descrpiton_skils_text = ', '.join([skill['skill_name'] for skill in descrpiton_skils])
        job_description = f"{fake.text(max_nb_chars=2000)}\n\nRequired skills: {descrpiton_skils_text}"
        jobs_skills.extend(generate_job_skills([{"id": job_id}], descrpiton_skils))
        jobs.append({
            "id": job_id,
            "title": fake.job(),
            "description": job_description,
            "location": fake.city(),
            "company": fake.company(),
        })
    return jobs, jobs_skills


def generate_job_skills(job_id, skills):
    job_skills = []
    for skill in skills:
        job_skills.append({
            "job_id": job_id[0]["id"],
            "skill_id": skill["id"],
        })
    return job_skills

def generate_job_applicants(job_id, candidates):
    """Return job applicant rows linked to the IDs in the supplied job and candidate rows."""
    job_applicants = []
    for candidate in candidates:
        # Randomly decide if the candidate applies to the job
        if Faker().random.choice([True, False]):
            job_applicants.append({
                "job_id": job_id,
                "candidate_id": candidate["id"],
            })
    return job_applicants
