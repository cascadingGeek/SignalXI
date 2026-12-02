-- Spec _root 0005, migration 1: the revisioned prediction core behind two least privilege login roles.

-- Roles ------------------------------------------------------------------------------------------

do $$
begin
  if not exists (select 1 from pg_roles where rolname = 'signalxi_worker') then
    create role signalxi_worker login noinherit;
  end if;
  if not exists (select 1 from pg_roles where rolname = 'signalxi_api') then
    create role signalxi_api login noinherit;
  end if;
end
$$;

alter role signalxi_worker set lock_timeout = '5s';
alter role signalxi_worker set idle_in_transaction_session_timeout = '60s';
alter role signalxi_api set lock_timeout = '5s';
alter role signalxi_api set idle_in_transaction_session_timeout = '60s';

grant usage on schema public to signalxi_worker, signalxi_api;

alter default privileges for role postgres in schema public
  revoke all on tables from anon, authenticated, service_role;
alter default privileges for role postgres in schema public
  revoke all on sequences from anon, authenticated, service_role;
alter default privileges for role postgres in schema public
  revoke all on functions from anon, authenticated, service_role;

create extension if not exists btree_gist with schema extensions;

create schema if not exists private;
revoke all on schema private from public, anon, authenticated, service_role;
alter default privileges for role postgres in schema private
  revoke execute on functions from public, anon, authenticated, service_role;

-- Shared trigger functions -----------------------------------------------------------------------

create function private.set_updated_at()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  new.updated_at := now();
  return new;
end;
$$;

-- Tables -----------------------------------------------------------------------------------------

create table public.competitions (
  id uuid primary key default gen_random_uuid(),
  provider_league_id integer not null unique,
  name text not null,
  country text not null,
  type text not null check (type in ('LEAGUE', 'CUP', 'CONTINENTAL_CLUB', 'NATIONAL_TEAM')),
  phase smallint not null check (phase between 1 and 3),
  priority smallint not null check (priority between 0 and 100),
  state text not null default 'OFF' check (state in ('OFF', 'SHADOW', 'LIVE')),
  cup_start_rank smallint null,
  shadow_days smallint not null default 28,
  min_shadow_picks smallint not null default 30,
  shadow_started_at timestamptz null,
  live_since timestamptz null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint competitions_cup_start_rank_check check (type <> 'CUP' or cup_start_rank is not null)
);

create table public.teams (
  id uuid primary key default gen_random_uuid(),
  provider_team_id integer not null unique,
  name text not null,
  short_name text null,
  country text null,
  is_national boolean not null default false,
  logo_url text null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.fixtures (
  id uuid primary key default gen_random_uuid(),
  provider_fixture_id integer not null unique,
  competition_id uuid not null references public.competitions (id) on delete restrict,
  provider_season integer not null,
  provider_round text null,
  home_team_id uuid not null references public.teams (id) on delete restrict,
  away_team_id uuid not null references public.teams (id) on delete restrict,
  kickoff_at timestamptz not null,
  status text not null default 'SCHEDULED' check (status in (
    'SCHEDULED', 'LIVE_1H', 'HALF_TIME', 'LIVE_2H', 'EXTRA_TIME', 'PENALTIES',
    'SUSPENDED', 'FINISHED', 'POSTPONED', 'ABANDONED'
  )),
  ht_home_score smallint null check (ht_home_score >= 0),
  ht_away_score smallint null check (ht_away_score >= 0),
  ft_home_score smallint null check (ft_home_score >= 0),
  ft_away_score smallint null check (ft_away_score >= 0),
  live_updated_at timestamptz null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint fixtures_distinct_teams_check check (home_team_id <> away_team_id)
);

create index fixtures_competition_id_kickoff_at_idx on public.fixtures (competition_id, kickoff_at);
create index fixtures_kickoff_at_idx on public.fixtures (kickoff_at);
create index fixtures_home_team_id_idx on public.fixtures (home_team_id);
create index fixtures_away_team_id_idx on public.fixtures (away_team_id);

create table public.fixture_reports (
  id uuid primary key default gen_random_uuid(),
  fixture_id uuid not null references public.fixtures (id) on delete restrict,
  slate_date date not null,
  revision smallint not null check (revision >= 1),
  visibility text not null check (visibility in ('SHADOW', 'PUBLISHED')),
  is_free_preview boolean not null default false,
  overall_classification text not null check (overall_classification in (
    'STRONG', 'MODERATE', 'HIGH_RISK_AVOID', 'INSUFFICIENT_DATA'
  )),
  avoid_tooltip text null,
  input_hash text not null check (input_hash ~ '^[0-9a-f]{64}$'),
  prompt_version text not null,
  llm_model text not null,
  engine_snapshot jsonb not null,
  model_inputs jsonb null,
  locks_at timestamptz not null,
  published_at timestamptz not null default now(),
  superseded_at timestamptz null,
  created_at timestamptz not null default now(),
  constraint fixture_reports_revision_key unique (fixture_id, slate_date, revision),
  constraint fixture_reports_free_preview_check check (visibility = 'PUBLISHED' or not is_free_preview),
  constraint fixture_reports_avoid_tooltip_check check (
    overall_classification <> 'HIGH_RISK_AVOID' or coalesce(length(trim(avoid_tooltip)), 0) > 0
  )
);

create unique index fixture_reports_current_key
  on public.fixture_reports (fixture_id, slate_date) where superseded_at is null;
create index fixture_reports_slate_idx
  on public.fixture_reports (slate_date, visibility) where superseded_at is null;

create table public.prediction_picks (
  id uuid primary key default gen_random_uuid(),
  report_id uuid not null references public.fixture_reports (id) on delete restrict,
  is_primary boolean not null,
  section text not null check (section in ('main', 'goals', 'half', 'specials')),
  market text not null check (market in (
    'HOME_WIN_1', 'AWAY_WIN_2', 'DOUBLE_CHANCE_1X', 'DOUBLE_CHANCE_X2', 'DRAW_NO_BET_HOME',
    'DRAW_NO_BET_AWAY', 'HOME_1UP', 'AWAY_1UP',
    'OVER_1_5_GOALS', 'OVER_2_5_GOALS', 'UNDER_3_5_GOALS', 'UNDER_4_5_GOALS', 'BTTS_YES',
    'BTTS_NO', 'GOAL_IN_BOTH_HALVES', 'HOME_OVER_0_5', 'HOME_OVER_1_5', 'AWAY_OVER_0_5',
    'AWAY_OVER_1_5',
    'HT_DRAW_X', 'HT_DNB_HOME', 'HT_DNB_AWAY', 'HT_OVER_0_5_GOALS', 'HT_DOUBLE_CHANCE_1X',
    'HT_DOUBLE_CHANCE_X2', 'SECOND_HALF_BTTS_YES', 'SECOND_HALF_OVER_0_5',
    'HOME_WIN_AND_OVER_1_5', 'AWAY_WIN_AND_OVER_1_5', 'DOUBLE_CHANCE_1X_AND_OVER_1_5',
    'DOUBLE_CHANCE_X2_AND_OVER_1_5', 'HOME_SCORE_BOTH_HALVES', 'AWAY_SCORE_BOTH_HALVES',
    'HOME_OR_OVER_2_5', 'AWAY_OR_OVER_2_5'
  )),
  classification text not null check (classification in (
    'STRONG', 'MODERATE', 'HIGH_RISK_AVOID', 'INSUFFICIENT_DATA'
  )),
  reasoning_bullets text[] not null,
  model_probability numeric(5, 4) null check (model_probability between 0 and 1),
  settlement_status text not null default 'PENDING' check (settlement_status in (
    'PENDING', 'WON', 'LOST', 'VOID'
  )),
  settled_at timestamptz null,
  first_settled_at timestamptz null,
  created_at timestamptz not null default now(),
  constraint prediction_picks_market_key unique (report_id, market),
  constraint prediction_picks_reasoning_bullets_check check (
    array_ndims(reasoning_bullets) = 1
    and array_lower(reasoning_bullets, 1) = 1
    and cardinality(reasoning_bullets) between 1 and 3
    and coalesce(reasoning_bullets[1] ~ '\S', false)
    and (cardinality(reasoning_bullets) < 2 or coalesce(reasoning_bullets[2] ~ '\S', false))
    and (cardinality(reasoning_bullets) < 3 or coalesce(reasoning_bullets[3] ~ '\S', false))
  ),
  constraint prediction_picks_market_section_check check (case section
    when 'main' then market in (
      'HOME_WIN_1', 'AWAY_WIN_2', 'DOUBLE_CHANCE_1X', 'DOUBLE_CHANCE_X2', 'DRAW_NO_BET_HOME',
      'DRAW_NO_BET_AWAY', 'HOME_1UP', 'AWAY_1UP'
    )
    when 'goals' then market in (
      'OVER_1_5_GOALS', 'OVER_2_5_GOALS', 'UNDER_3_5_GOALS', 'UNDER_4_5_GOALS', 'BTTS_YES',
      'BTTS_NO', 'GOAL_IN_BOTH_HALVES', 'HOME_OVER_0_5', 'HOME_OVER_1_5', 'AWAY_OVER_0_5',
      'AWAY_OVER_1_5'
    )
    when 'half' then market in (
      'HT_DRAW_X', 'HT_DNB_HOME', 'HT_DNB_AWAY', 'HT_OVER_0_5_GOALS', 'HT_DOUBLE_CHANCE_1X',
      'HT_DOUBLE_CHANCE_X2', 'SECOND_HALF_BTTS_YES', 'SECOND_HALF_OVER_0_5'
    )
    when 'specials' then market in (
      'HOME_WIN_AND_OVER_1_5', 'AWAY_WIN_AND_OVER_1_5', 'DOUBLE_CHANCE_1X_AND_OVER_1_5',
      'DOUBLE_CHANCE_X2_AND_OVER_1_5', 'HOME_SCORE_BOTH_HALVES', 'AWAY_SCORE_BOTH_HALVES',
      'HOME_OR_OVER_2_5', 'AWAY_OR_OVER_2_5'
    )
    else false
  end)
);

create unique index prediction_picks_primary_key
  on public.prediction_picks (report_id) where is_primary;
create index prediction_picks_pending_idx
  on public.prediction_picks (settlement_status) where settlement_status = 'PENDING';

-- Kickoff lock and shape triggers (SX001 locked, SX003 invalid shape) ------------------------------

create function private.guard_report_insert()
returns trigger
language plpgsql
set search_path = ''
as $$
declare
  kickoff timestamptz;
begin
  select f.kickoff_at into kickoff from public.fixtures f where f.id = new.fixture_id;
  if kickoff is null then
    return new;  -- the foreign key reports the missing fixture
  end if;
  new.locks_at := kickoff;
  if clock_timestamp() >= kickoff or exists (
    select 1 from public.fixture_reports r
    where r.fixture_id = new.fixture_id
      and r.slate_date = new.slate_date
      and clock_timestamp() >= least(r.locks_at, kickoff)
  ) then
    raise exception 'report for fixture % on % is locked', new.fixture_id, new.slate_date
      using errcode = 'SX001';
  end if;
  return new;
end;
$$;

create function private.guard_report_update()
returns trigger
language plpgsql
set search_path = ''
as $$
declare
  kickoff timestamptz;
  unchanged public.fixture_reports;
begin
  unchanged := new;
  unchanged.superseded_at := old.superseded_at;
  if unchanged is distinct from old then
    raise exception 'only superseded_at may change on a report' using errcode = 'SX003';
  end if;
  if old.superseded_at is not null or new.superseded_at is null then
    raise exception 'superseded_at is set once and never changed' using errcode = 'SX003';
  end if;
  select f.kickoff_at into kickoff from public.fixtures f where f.id = old.fixture_id;
  if clock_timestamp() >= least(old.locks_at, kickoff) then
    raise exception 'report % is locked', old.id using errcode = 'SX001';
  end if;
  return new;
end;
$$;

create function private.guard_pick_insert()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  if exists (
    select 1
    from public.fixture_reports r
    join public.fixtures f on f.id = r.fixture_id
    join public.fixture_reports s on s.fixture_id = r.fixture_id and s.slate_date = r.slate_date
    where r.id = new.report_id
      and clock_timestamp() >= least(s.locks_at, f.kickoff_at)
  ) then
    raise exception 'report % is locked', new.report_id using errcode = 'SX001';
  end if;
  return new;
end;
$$;

create function private.check_one_primary()
returns trigger
language plpgsql
set search_path = ''
as $$
declare
  report uuid;
  primaries integer;
begin
  if tg_table_name = 'fixture_reports' then
    report := new.id;
  else
    report := new.report_id;
  end if;
  select count(*) into primaries
  from public.prediction_picks p
  where p.report_id = report and p.is_primary;
  if primaries <> 1 then
    raise exception 'report % has % primary picks, needs exactly 1', report, primaries
      using errcode = 'SX003';
  end if;
  return null;
end;
$$;

revoke execute on function
  private.set_updated_at(),
  private.guard_report_insert(),
  private.guard_report_update(),
  private.guard_pick_insert(),
  private.check_one_primary()
from public, anon, authenticated, service_role;

create trigger competitions_set_updated_at before update on public.competitions
  for each row execute function private.set_updated_at();
create trigger teams_set_updated_at before update on public.teams
  for each row execute function private.set_updated_at();
create trigger fixtures_set_updated_at before update on public.fixtures
  for each row execute function private.set_updated_at();

create trigger fixture_reports_guard_insert before insert on public.fixture_reports
  for each row execute function private.guard_report_insert();
create trigger fixture_reports_guard_update before update on public.fixture_reports
  for each row execute function private.guard_report_update();
create trigger prediction_picks_guard_insert before insert on public.prediction_picks
  for each row execute function private.guard_pick_insert();

create constraint trigger fixture_reports_one_primary after insert on public.fixture_reports
  deferrable initially deferred
  for each row execute function private.check_one_primary();
create constraint trigger prediction_picks_one_primary after insert on public.prediction_picks
  deferrable initially deferred
  for each row execute function private.check_one_primary();

-- Privileges and row level security -------------------------------------------------------------

revoke all on all tables in schema public from anon, authenticated, service_role;
revoke all on all sequences in schema public from anon, authenticated, service_role;
revoke all on all functions in schema public from anon, authenticated, service_role;

grant select on public.competitions to signalxi_worker, signalxi_api;
grant select, insert, update on public.teams, public.fixtures to signalxi_worker;
grant select, insert on public.fixture_reports, public.prediction_picks to signalxi_worker;
grant update (superseded_at) on public.fixture_reports to signalxi_worker;
grant update (settlement_status, settled_at) on public.prediction_picks to signalxi_worker;
grant select on public.teams, public.fixtures, public.fixture_reports, public.prediction_picks
  to signalxi_api;

alter table public.competitions enable row level security;
alter table public.teams enable row level security;
alter table public.fixtures enable row level security;
alter table public.fixture_reports enable row level security;
alter table public.prediction_picks enable row level security;

create policy worker_select on public.competitions for select to signalxi_worker using (true);
create policy api_select on public.competitions for select to signalxi_api using (true);

create policy worker_select on public.teams for select to signalxi_worker using (true);
create policy worker_insert on public.teams for insert to signalxi_worker with check (true);
create policy worker_update on public.teams for update to signalxi_worker
  using (true) with check (true);
create policy api_select on public.teams for select to signalxi_api using (true);

create policy worker_select on public.fixtures for select to signalxi_worker using (true);
create policy worker_insert on public.fixtures for insert to signalxi_worker with check (true);
create policy worker_update on public.fixtures for update to signalxi_worker
  using (true) with check (true);
create policy api_select on public.fixtures for select to signalxi_api using (true);

create policy worker_select on public.fixture_reports for select to signalxi_worker using (true);
create policy worker_insert on public.fixture_reports for insert to signalxi_worker
  with check (true);
create policy worker_update on public.fixture_reports for update to signalxi_worker
  using (true) with check (true);
create policy api_select on public.fixture_reports for select to signalxi_api using (true);

create policy worker_select on public.prediction_picks for select to signalxi_worker using (true);
create policy worker_insert on public.prediction_picks for insert to signalxi_worker
  with check (true);
create policy worker_update on public.prediction_picks for update to signalxi_worker
  using (true) with check (true);
create policy api_select on public.prediction_picks for select to signalxi_api using (true);
