from faker import Faker


# Keep canonical names and their English and Vietnamese variants together.
SKILL_ALIASES = {
    "Python": ("Python programming", "Lập trình Python"),
    "Go": ("Golang", "Lập trình Go"),
    "JavaScript": ("JS", "ECMAScript"),
    "TypeScript": ("TS", "Lập trình TypeScript"),
    "C#": ("C Sharp", "Lập trình C#"),
    "PostgreSQL": ("Postgres", "Cơ sở dữ liệu PostgreSQL"),
    "SQL": ("Structured Query Language", "Truy vấn SQL"),
    "Apache Kafka": ("Kafka", "Kafka event streaming"),
    "Kubernetes": ("K8s", "Quản trị Kubernetes"),
    "Docker": ("Docker containers", "Đóng gói ứng dụng với Docker"),
    "Amazon Web Services": ("AWS", "Điện toán đám mây AWS"),
    "Continuous Integration": ("CI", "Tích hợp liên tục"),
    "Machine Learning": ("ML", "Học máy"),
    "Natural Language Processing": ("NLP", "Xử lý ngôn ngữ tự nhiên"),
    "Data Analysis": ("Data analytics", "Phân tích dữ liệu"),
    "Project Management": ("Project planning", "Quản lý dự án"),
}


def generate_skills(nums_skills=10):
    """Return unique skill key rows with fixture IDs starting at 1."""
    if not 0 <= nums_skills <= len(SKILL_ALIASES):
        raise ValueError(f"nums_skills must be between 0 and {len(SKILL_ALIASES)}")

    names = Faker().random.sample(tuple(SKILL_ALIASES), nums_skills)
    return [
        {"id": skill_id, "skill_name": name}
        for skill_id, name in enumerate(names, start=1)
    ]


def generate_skill_aliases(skills):
    """Return alias rows linked to the IDs in the supplied skill key rows."""
    return [
        {"skill_key_id": skill["id"], "alias_name": alias}
        for skill in skills
        for alias in SKILL_ALIASES[skill["skill_name"]]
    ]
