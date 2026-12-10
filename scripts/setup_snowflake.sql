use role accountadmin;

create warehouse if not exists retail_wh
    warehouse_size = 'xsmall'
    auto_suspend = 60
    auto_resume = true;

create database if not exists raw;
create schema if not exists raw.retail;

create database if not exists analytics;
create schema if not exists analytics.marts;

create role if not exists bi_reader;
grant usage on warehouse retail_wh to role bi_reader;
grant usage on database analytics to role bi_reader;
grant usage on schema analytics.marts to role bi_reader;
grant select on all tables in schema analytics.marts to role bi_reader;
grant select on future tables in schema analytics.marts to role bi_reader;
