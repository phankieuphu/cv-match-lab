create schema skills;

create table skills.skill_keys (
  id serial primary key,
  skill_name varchar(100) not null
)

create table skills.skill_aliases (
  id serial primary key,
  skill_key_id int references candidates.skill_keys(id),
  alias_name varchar(100) not null
) 
