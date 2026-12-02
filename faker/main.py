from cacanidate import generate_candidate_skills, generate_candidates, generate_resume
from db import get_connection
from jobs import generate_job_applicants, generate_jobs
from skills import generate_skill_aliases, generate_skills

NUM_SKILLS = 16
NUM_CANDIDATES = 50
NUM_JOBS = 20

# Every seeded table, in foreign-key order (parents first).
TABLES = (
    "skills.skill_keys",
    "skills.skill_aliases",
    "candidates.candidate",
    "candidates.resume",
    "candidates.skills",
    "jobs.job_postings",
    "jobs.skill_requirements",
    "jobs.applications",
)


def insert_rows(cur, table, columns, rows):
    """Insert dict rows; `columns` maps table column -> dict key."""
    if not rows:
        return
    column_list = ", ".join(columns)
    placeholders = ", ".join(f"%({key})s" for key in columns.values())
    cur.executemany(
        f"insert into {table} ({column_list}) values ({placeholders})",
        rows,
    )
    print(f"{table}: {len(rows)} rows")


def reset_sequences(cur):
    """Move each id sequence past the fixture IDs we inserted explicitly."""
    for table in TABLES:
        cur.execute(
            f"select setval(pg_get_serial_sequence('{table}', 'id'), "
            f"coalesce((select max(id) from {table}), 0) + 1, false)"
        )


def main():
    skills = generate_skills(NUM_SKILLS)
    aliases = generate_skill_aliases(skills)
    candidates = generate_candidates(NUM_CANDIDATES)
    candidate_skills = generate_candidate_skills(candidates, skills)
    resumes = generate_resume(candidates, candidate_skills, skills)
    jobs, job_skills = generate_jobs(NUM_JOBS, skills)
    applications = [
        row
        for job in jobs
        for row in generate_job_applicants(job["id"], candidates)
    ]

    # One transaction: commits if everything succeeds, rolls back on any error.
    with get_connection() as conn, conn.cursor() as cur:
        # Re-seed from scratch so the script can be run repeatedly.
        cur.execute(f"truncate {', '.join(TABLES)} restart identity cascade")

        insert_rows(cur, "skills.skill_keys",
                    {"id": "id", "skill_name": "skill_name"}, skills)
        insert_rows(cur, "skills.skill_aliases",
                    {"skill_key_id": "skill_key_id", "alias_name": "alias_name"}, aliases)
        insert_rows(cur, "candidates.candidate",
                    {"id": "id", "name": "name", "email": "email", "phone": "phone_number"},
                    candidates)
        insert_rows(cur, "candidates.resume",
                    {"id": "id", "resume_text": "resume_text", "version": "version",
                     "status": "status", "candidate_id": "candidate_id"},
                    resumes)
        insert_rows(cur, "candidates.skills",
                    {"candidate_id": "candidate_id", "skill_key": "skill_id"}, candidate_skills)
        insert_rows(cur, "jobs.job_postings",
                    {"id": "id", "title": "title", "description": "description",
                     "company": "company", "location": "location"},
                    jobs)
        insert_rows(cur, "jobs.skill_requirements",
                    {"job_posting_id": "job_id", "skill_key": "skill_id"}, job_skills)
        insert_rows(cur, "jobs.applications",
                    {"candidate_id": "candidate_id", "job_posting_id": "job_id"}, applications)

        reset_sequences(cur)


if __name__ == "__main__":
    main()
