# Verify: data model · spec 0005 · updated 2026-12-02
_Steps derived from spec 0005 acceptance criteria. `/check verify` runs these; `/test` locks the durable ones._

Setup: `supabase start` from the repo root (applies the migrations and `seed.sql`), then work in `backend/`. On a machine without Docker, run these in CI (the `backend` workflow's `integration` job) or against a separate dev project.

## Thin thread (build plan task 1)

### Commands
- [ ] `supabase db reset` → migration `20261202120000_prediction_core.sql` and `seed.sql` apply with no error → AC-1
- [ ] `uv run pytest tests/integration` → 22 pass → AC-1, AC-2, AC-4, AC-5, AC-6, AC-7, AC-13
- [ ] `uv run pytest tests/unit tests/architecture` → pass, including `test_markets.py` and `test_hashing.py` → AC-7, AC-12
- [ ] CI: the `backend / integration` job is green on the PR → all of the above on real Supabase

### Database checks (psql on port 54322 as `postgres`)
- [ ] `select relname, relrowsecurity from pg_class where relname in ('competitions','teams','fixtures','fixture_reports','prediction_picks')` → all `true` → AC-1
- [ ] `set role anon; select 1 from public.fixtures;` → `permission denied` (same for `authenticated` and `service_role`) → AC-2
- [ ] `select has_function_privilege('anon', 'private.guard_report_insert()', 'execute')` → `false` → AC-2
- [ ] Studio or `curl http://127.0.0.1:54321/rest/v1/fixtures -H "apikey: <anon key>"` → no rows and an error, never data → AC-2
- [ ] As `signalxi_worker`: `update public.competitions set priority = 1` → `permission denied` → AC-3

### Real project (manual, once per environment)
- [ ] Set both role passwords by hand (`alter role signalxi_worker password '…'`, never in git), then log in through Supavisor session mode as `signalxi_worker.<project-ref>` and `signalxi_api.<project-ref>` → both connect, and `select current_user` names the role → AC-3

## Value sourcing checks
- [ ] `input_hash`: the same engine snapshot with its keys in a different order gives the same hash; a change of `1e-6` in one float, the prompt version or the model id gives a new hash (`test_hashing.py`)
- [ ] `revision`: the first save is 1; a new hash gives current + 1; the same hash gives the existing revision with `created = false`
- [ ] `visibility`, `is_free_preview`: revision 2 keeps revision 1's values even when the caller passes different ones
- [ ] `locks_at`: equals `fixtures.kickoff_at` at insert; moving the kickoff a day later leaves it unchanged and the report stays locked
- [ ] `slate_date`: a rescheduled fixture gets a fresh revision 1 under the next slate date, with `locks_at` set to the new kickoff

## Acceptance criteria coverage
- AC-1: reset step, RLS query, the integration suite runs against the migrated schema
- AC-2: client role select and function privilege steps, `test_client_roles_cannot_read_the_prediction_core`
- AC-3 (partial, full matrix is task 3): worker cannot write `competitions`, Supavisor login per role
- AC-4: `test_same_hash_writes_nothing`, `test_concurrent_saves_write_one_revision`
- AC-5: `test_new_hash_supersedes_and_copies_visibility`, `test_superseded_at_is_set_once`
- AC-6: `test_report_after_kickoff_is_refused`, `test_later_kickoff_never_reopens_but_a_new_slate_date_can_report`
- AC-7: `test_invalid_shapes_are_refused_inside_the_call` (7 cases), `test_reasoning_bullets_check` (4 cases)
- AC-13: `test_ingest_upserts_teams_by_provider_id_and_rejects_same_team_fixture`
