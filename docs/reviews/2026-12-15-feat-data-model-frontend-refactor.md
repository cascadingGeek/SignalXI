# Review, feat/data-model (frontend refactor), 2026-12-15

**Reviewed by**: Claude Sonnet 5.5 (author on same family, fresh context)
**Scope**: ~51 files under frontend/, uncommitted vs HEAD
**Verdict**: Approve with nits

## Summary
A pure folder reorganisation of frontend/src with mixed files split by kind. I found no behaviour change: providers, theme config, error mapping, ad sizes, badge styles and the showcase data are moved verbatim. Imports all use the @/ alias, there are no import cycles (types/errors -> constants/errors is type-only; utils/error-kind -> lib/api-error does not loop back), and "use client" sits on every file that needs it. The only real issues are stale doc references and a colour guard that scans a hand-listed set of folders.

## Minor
### 🟡 Stale paths in design.md, `frontend/design.md:15`, `frontend/design.md:53`
**Problem**: Line 15 still says copy lives in `src/lib/error-copy.ts`; line 53 still says `BrandMark` is at `src/components/brand-mark.tsx`.
**Why it matters**: design.md is the stated source for UI work and now points to missing files.
**Suggested fix**: Point them at `src/data/error-copy.ts` and `src/components/brand/brand-mark.tsx`.

### 🟡 Spec 0001 component table lists old paths, `docs/specs/frontend/0001-design-system-ui-foundation/index.md:87,164-177`
**Problem**: The table still gives the old locations (`src/app/globals.css`, `src/components/theme-toggle.tsx`, `src/app/providers.tsx`, `src/features/predictions/classification-badge.tsx`, `src/lib/error-copy.ts`, `src/components/{error-state,empty-state,ad-slot,...}.tsx`, `ThemeProvider`/`Providers` naming).
**Why it matters**: The spec is the decision record, and its file locations no longer exist.
**Suggested fix**: Update the paths, or add a note that /sync owns the update. Do not leave them silently stale.

### 🟡 Colour guard scans a fixed folder list, `frontend/tests/architecture/colour-literals.test.ts:6`
**Problem**: ROOTS is now app, components, features, layouts and providers. Coverage widened (layouts and providers added) and the globals.css exemption was correctly dropped because styles/ is not scanned. But data/, hooks/, utils/, constants/ and any new top-level folder are unscanned. `data/` holds copy and could easily gain class strings, and constants files (such as `predictions.constants.ts` badge classes) are only covered because they sit under features/.
**Why it matters**: A new folder silently escapes the guard.
**Suggested fix**: Scan all of `src` and exempt only `src/styles`, `src/components/ui` and the two ALLOWED files, or add a check that every top-level src folder is either in ROOTS or on an explicit skip list.

### 🟡 Layering rule in frontend/AGENTS.md is slightly inconsistent, `frontend/AGENTS.md:26,39`
**Problem**: `utils/` is described as "pure functions with no React or I/O", yet `utils/error-kind.ts` imports `lib/api-error` (a lib class). The line "components, layouts, lib, hooks, utils carry zero domain knowledge" is also loose, because error-kind encodes the API error taxonomy.
**Why it matters**: The dependency direction (utils -> lib) is not stated, so the next person will not know which way imports should point.
**Suggested fix**: State the allowed direction (for example utils may use lib/api-error), or move `toErrorKind` next to `ApiError` in lib.

### 🟡 No tests for the new units, `frontend/src/hooks/use-mounted.ts`, `frontend/src/features/predictions/components/signal-bars.tsx`
**Problem**: `useMounted` has no direct test (it is only covered through the theme-toggle test), and `SignalBars` has no direct test.
**Why it matters**: Minor. Behaviour is covered indirectly by the existing ThemeToggle and ClassificationBadge tests.
**Suggested fix**: Optional, add small tests mirroring the paths. Playwright e2e was not run, so the `/dev/ui` route move is verified only by build and unit tests.

## Nits
- ⚪ `frontend/src/constants/theme.ts:1`, no doc comment, and `theme-toggle.tsx` still hardcodes "light"/"dark" instead of using `THEMES`.
- ⚪ `frontend/src/features/ui-showcase/ui-showcase.constants.ts:42`, `DISPLAY_ERROR_KINDS` is derived from `errorCopy` at module load. This is fine, but it ties a constants file to the data layer.
- ⚪ `frontend/AGENTS.md:31`, the `src/app/dev/ui/` row sits at the end of the "Key files" table, though it is a route in `app/`, which is not what that table lists elsewhere.

## Strengths
- No behaviour drift: moved code is verbatim, `Providers` -> `AppProviders` is updated at its only call site, and `components.json` and `.prettierrc.json` are updated for the css and utils moves.
- No stale references to the old paths in src, tests, configs, CI or root AGENTS.md. The only misses are design.md and the spec.
- Client/server boundaries are kept: "use client" stays on AppProviders, ThemeToggle, ThemeColorSync, the showcase and the error pages, and `useMounted` is only consumed from client components.
- Tests were moved to mirror src, and the error-copy tests were split to match the new modules.

## Test coverage
79 unit tests pass per the author. The moved tests mirror src, and `utils/error-kind.test.ts` and `data/error-copy.test.ts` cover the split. Playwright e2e was not run (no Docker locally), so any e2e that hits `/dev/ui` or imports moved modules is unverified. I found no old-path references in tests/e2e.
