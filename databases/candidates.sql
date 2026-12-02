create schema candidates;



create table candidates.candidate (
    id serial primary key,
    name varchar(100) not null,
    email varchar(100) unique not null,
    phone varchar(15),
    resume serial references candidates.resume(id),
    created_at timestamp default current_timestamp
);

create table candidates.resume (
    id serial primary key,
    resume_text text,
    version int default 1,
    status varchar(20) default 'draft',
    candidate_id int references candidates.candidate(id),
    created_at timestamp default current_timestamp
);

create table candidates.skills (
  id serial primary key,
  candidate_id int references candidates.candidate(id),
  skill_key serial references skills.skill_keys(id)
);


