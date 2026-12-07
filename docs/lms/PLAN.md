# Summary

Implement a first genuine Google Classroom connection and course/assignment
import in macOS. Research the D2L tenant in parallel; no claim of live D2L
connectivity without registration or tenant access. This proposal covers the
public backend and macOS client.

# Patterns to Mirror

| Category | Existing example | Application |
| --- | --- | --- |
| Naming/HTTP | backend/api/classroom.py:31; core/classroom.py:16 | Resource registration and injected httpx transport |
| Errors | backend/core/classroom.py:32 | Sanitized ClassroomError; no upstream payload/token exposure |
| Logging | backend/api/main.py:113 | Path-only error logging; never log OAuth tokens/codes |
| Data access | backend/core/store.py:891 | User-owned parameterized SQLite access |
| Native state | macos/Research/SourcePasteController.swift | MainActor observable state, account binding and stale-result guards |
| Native API/tests | macos/Research/APIClient.swift:84; ResearchTests/APIClientTests.swift | Existing bearer/desktop headers and URLProtocol mocks |
| Backend tests | backend/tests/api/test_classroom.py | Canned provider transport with temporary owned database |

No D2L adapter or native Classroom view currently exists. Do not invent one as a
mirrored pattern. Existing OAuth state is deterministic per user/day; callback
redirects to `/`; native API gate prevents a browser callback. Existing listing helpers do not paginate. Sync preserves undated coursework.

# Files to Change

| File | Change and purpose |
| --- | --- |
| backend/core/classroom.py | Student read-only scopes, validation, pagination, due-time semantics and PKCE URL/exchange support |
| backend/core/store.py | Temporary single-use OAuth grant storage/consumption/finish; safe cancellation and existing token handling |
| backend/api/classroom.py | Consent grant flow, API-only browser completion, course listing and selected import |
| backend/api/main.py | Narrow browser callback exception retaining grant verification; all data routes still gated |
| backend/core/models.py | Course choice/import request/result shapes |
| backend/tests/api/test_classroom.py; new tests/api/test_classroom_connection.py | Lifecycle, selected/undated import, isolation, malformed/failure/race tests |
| macos/Research/{Models,APIClient,MainView,SettingsView}.swift | Typed connector calls and visible entry points |
| new macos/Research/{ClassroomController,ConnectionsView}.swift | Account-bound native connection, course picker and import results |
| new macos/ResearchTests/ClassroomControllerTests.swift; existing API tests/project | Mocked native consent/selection/import/error/lifetime behavior |
| docs/lms/{SPEC,PLAN,PROVIDERS}.md | Evidence, setup, D2L requirements and remaining scope |

Delete none; no new service/dependency. Additive SQLite grant table, not a
Postgres migration or a hosted secret/configuration change.

# Tasks

## Phase 1 — OAuth and import foundation

Goal: an explicitly authorized student connection can import selected coursework
without replay, silent omission or duplicates. Riskiest phase first.

1. RED: prove state randomness/single use/expiry/cancellation, PKCE binding,
   browser callback completion without the removed website, and native gate
   exception limited to the exact GET callback. Provider failures cannot store
   tokens. Foreign/no-account requests cannot start/select/import connections.
2. GREEN: persist hashed random grant state with short expiry, original redirect
   and verifier; consume before exchange, verify grant still exists when storing
   tokens so disconnect wins. No session/desktop token appears in browser URLs.
   Browser completion is plain text under the API route, not a website renderer.
3. RED/GREEN: student scopes; bounded pagination/repeated token/malformed provider
   data; correct midnight/UTC due times; undated coursework retained. Course
   selection must be checked against the connected student's returned courses.
   Stage provider reads before imported-data writes where feasible; no silent
   success marker on failed fetch. Re-import preserves local done/link state.
4. Validate targeted tests, full backend suite, Ruff, Pyright and coverage;
   independent review before a focused commit.

## Phase 2 — Native connection controls

Goal: a student can find the connector, consent in the browser, select courses,
import work and disconnect in the native app. Depends on Phase 1 contract.

1. RED: controller and transport cases for signed-out/unconfigured/connected
   states, validated Google consent URL, account switch/disposal, explicit course
   selection, duplicate taps, errors and import/disconnect status.
2. GREEN: native Connections sheet from the main workspace and Settings. Manual
   Check connection/Load courses/Import selected/Disconnect actions; no automatic
   external sync. Show setup blockers and real import summaries. D2L explains
   school setup requirements rather than a fake working Connect button.
3. Validate full native tests and signed app build; independent review/retest;
   save current checks, remaining real-account/D2L/material-import limitations.

## Phase 3 — D2L and readable material follow-up

Goal: connect the owner's actual tenant and turn authorized material into local
sources. Depends on tenant/app registration, scopes and first connection trial.
Not implemented speculatively in the first milestone. Validate supported API
versions, enrollment/content permissions, refresh-token rotation, safe host
allowlist, file-format/size limits, provenance and idempotency before coding.

# Validation

```bash
# From backend/ (never system python3):
env -u VIRTUAL_ENV uv run pytest tests/api/test_classroom.py tests/api/test_classroom_connection.py
env -u VIRTUAL_ENV uv run pytest
env -u VIRTUAL_ENV uv run ruff check core api scripts tests/platform/test_verification_configuration.py
env -u VIRTUAL_ENV uv run pyright
env -u VIRTUAL_ENV uv run coverage run --branch --source=core,api -m pytest
env -u VIRTUAL_ENV uv run coverage report --fail-under=80
# From repository root:
DEVELOPER_DIR=/Applications/Xcode-26.3.0.app/Contents/Developer xcodebuild -project macos/Research.xcodeproj -scheme Research -configuration Debug -derivedDataPath /tmp/notaeo-lms-unit -destination 'platform=macOS,arch=arm64' CODE_SIGNING_ALLOWED=NO -parallel-testing-enabled NO test
sh scripts/build_macos_app.sh
git diff --check
```

Real OAuth trial is a separate validation using registered operator credentials
and an explicitly authorized school account. Mocked provider success is not a
live integration certification. No paid model or new billing integration.

# Risks and acceptance

| Risk | Control |
| --- | --- |
| Native loopback versus hosted registered callback | Bind validated redirect into grant; document OAuth client type/registration |
| Refresh/disconnect races | Connection-aware writes; do not recreate deleted credentials from stale requests |
| Existing locally stored provider tokens | Keep private DB boundary; document at-rest protection/hosted review before launch |
| Unbounded or hidden partial import | Pagination caps and explicit limits; no read-everything claim |
| School data/Drive attachment permissions | Separate consent, selection and actual material download stages |

- [ ] Phase 1 RED/GREEN and full backend checks.
- [ ] Phase 2 RED/GREEN, native tests/build and meaningful controls.
- [ ] Independent review/retest and focused commits.
- [ ] Actual setup/D2L/material gaps recorded honestly.
