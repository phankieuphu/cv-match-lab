create schema jobs;

create table jobs.job_postings (
    id serial primary key,
    title varchar(100) not null,
    description text,
    company varchar(100),
    location varchar(100),
    created_at timestamp default current_timestamp
);
-- fs in description


create table jobs.skill_requirements (
    id serial primary key,
    job_posting_id int references jobs.job_postings(id),
    skill_key serial references skills.skill_keys(id),
    proficiency_level varchar(50)
);

create table jobs.applications (
    id serial primary key,
    candidate_id int references candidates.candidate(id),
    job_posting_id int references jobs.job_postings(id),
    application_date timestamp default current_timestamp,
    matching_score float, -- present matching
    status varchar(20) default 'pending'
);
