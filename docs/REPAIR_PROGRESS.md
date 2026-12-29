# SwipeHire M5–M7 repair

## Repository and baseline

The original checkout is on feature/m5-m6-implementation at 4f833b50598cc732d2ecbbe6f8a289e28c4c4f17 with 19 tracked changes and four untracked files. The remote feature tip matches. PR #7 merged this commit into main at 1f42ba163d0fec63d2cdad8e56ce3a8eb67af1e2 with identical content. The original Git metadata is read-only. The independent checkout under .repair/review uses repair/swipehire-m5-m7 from that main SHA. Latest implementation commit is 3aea4fce657513b1dc61ea260cc8fe046674b65a. The progress update is a separate documentation commit.

The committed backend has duplicate interaction models, missing dependencies, an incomplete repository and incompatible swipe fields. Discover has malformed pagination mocks. Local edits already provide the shared engine import, scoped APIs, tracker and swipe pages, route and service wiring, Discover fixes, dependency updates and tests.

Baseline on local edits using Python 3.15.2 and Node 24.19.0. App and seven tables imported. Pytest returned 46 passes, one failure and two PostgreSQL skips. Separate matching tests returned 29 passes and eight failures. SQLite Alembic round trip passed. Offline SQL requires a configured dialect. npm ci required an isolated copy because existing node_modules is read-only. npm test passed 33 tests and npm audit reported zero vulnerabilities.


## Backend repair

The shared matching engine now handles aliases, available weights, explicit education requirements and an unscored category. Job discovery filters exact skill values and loads source information with jobs. Recommendations rank eligible jobs before slicing pages. Swipes update direction in place, retain chronological history and support owner-only undo. Applications use canonical statuses, capture a server-calculated score when available and record the first applied date. Saving is explicit through Discover. No schema change was required.

## Frontend and integration

Protected Swipe and Tracker routes use the authenticated service. Discover checks the full query and abort signal. The final card can be undone from persisted history. Tracker supports status and notes changes, counts and retry. Real PDF upload and parsing, login, profile, discovery, ranked pagination, like, pass, undo and application persistence passed together through FastAPI TestClient and SQLite. Frontend tests use mocked services. A live browser journey remains unverified.

## Verification and security

- Backend import, seven ORM tables and 20 OpenAPI paths passed. The isolated checkout required a writable pytest basetemp. With the backend CI environment, pytest -v returned 49 passed and two skipped. Set TEST_DATABASE_URL to a disposable PostgreSQL instance to run the skipped integration tests. SQLite migration upgrade, check, downgrade and re-upgrade passed. PostgreSQL offline SQL generation passed.
- python -m pytest ../ai_engine/matching/tests -q returned 39 passed. npm ci succeeded, npm test returned 36 passed and npm run build succeeded with a 522 kB chunk warning.
- npm audit on the base reported one moderate, two high and two critical findings. Direct development dependencies Vitest and jsdom brought in @vitest/mocker, tinypool and parse5. The inherited upgrades to Vitest 5.1.2 and jsdom 31.3.0 passed the suite and audit returned zero. No forced upgrade was run.
- Reviewed FastAPI 0.168.5, SQLAlchemy 2.1.10, Alembic 1.20.1, Pydantic 2.14.4, PyJWT 2.15.1, bcrypt 5.1.0, PyMuPDF 1.28.2, psycopg 3.3.11 and python-multipart 0.0.37. JWT expiry and active-account checks, owner-scoped reads, PDF validation, generated storage names and rollback cleanup are in place. Production requires a configured JWT secret and debug disabled. The browser stores the bearer token in local storage.

## Delivery

GitHub reported failures on the feature tip [backend](https://github.com/Reaper-Stryker/SwipeHire/actions/runs/52273219014) and [frontend](https://github.com/Reaper-Stryker/SwipeHire/actions/runs/52273219220), and on the merge [backend](https://github.com/Reaper-Stryker/SwipeHire/actions/runs/52277040050) and [frontend](https://github.com/Reaper-Stryker/SwipeHire/actions/runs/52277040049). The repair is local. Git Credential Manager could not access wincredman and the browser gate denied GitHub access. No PR or repair CI run exists.

Next task is to restore authenticated GitHub access, push the review branch from .repair/review, open a PR against main using .repair/PR.md and monitor both workflows. Resolve failures and record run links. Leave the PR unmerged. Original files and the removed diagnostics are preserved outside the review checkout.

## Implementation files

- `ai_engine/matching/__init__.py`
- `ai_engine/matching/scoring.py`
- `ai_engine/matching/skills.py`
- `ai_engine/matching/tests/test_matching.py`
- `backend/ai_engine/__init__.py`
- `backend/ai_engine/matching/__init__.py`
- `backend/app/api/v1/endpoints/applications.py`
- `backend/app/api/v1/endpoints/matching.py`
- `backend/app/api/v1/endpoints/matching.py.bak`
- `backend/app/api/v1/endpoints/swipes.py`
- `backend/app/api/v1/endpoints/swipes.py.bak`
- `backend/app/repositories/job_repository.py`
- `backend/app/repositories/job_repository.py.bak`
- `backend/app/schemas/interaction.py`
- `backend/app/services/matching.py`
- `backend/run_test.py`
- `backend/run_tests.py`
- `backend/test_auth_flow.py`
- `backend/tests/test_auth.py`
- `backend/tests/test_interactions.py`
- `backend/verify_test.py`
- `docs/api_contracts.md`
- `frontend/package-lock.json`
- `frontend/package.json`
- `frontend/src/components/layout/Sidebar.jsx`
- `frontend/src/components/ui/Card.jsx`
- `frontend/src/pages/discover/DiscoverPage.jsx`
- `frontend/src/pages/swipe_jobs.jsx`
- `frontend/src/pages/tracker/TrackerPage.jsx`
- `frontend/src/routes/AppRoutes.jsx`
- `frontend/src/services/api.js`
- `frontend/src/test/App.test.jsx`
- `frontend/src/test/Discover.test.jsx`
- `frontend/src/test/SwipeJobs.test.jsx`
- `frontend/src/test/Tracker.test.jsx`
- `frontend/src/utils/constants.js`
- `run_tests.py`
- `run_tests_full.py`
