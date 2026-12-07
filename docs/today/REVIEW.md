# Review and verification — 2026-10-30

## Backend foundation

Committed logical units:

- `13ab139`: import undated Classroom work, preserve local progress on resync,
  continue rejecting malformed non-null deadlines; refresh/recovery coverage.
- `ad6b5d9`: only filelock/setuptools lock updates; installed strict audit found no advisories.
- `c8bbe68`: assignment target/notebook ownership before writes, owned relinking
  and unlinking, matching rejection of foreign/missing/malformed notebook links.

Full backend release verifier: build/types/lint/security PASS, 686/686 tests,
89.31% combined application coverage, zero security findings. `READY` describes
this local backend gate; external beta is still not approved. Initial ownership
regressions had 5 initial failures and 8 passes. The final classes target passed all 14 cases. Full gate initially
refused touched-route branch coverage; explicit class-link/foreign-class API
cases resolved the missing coverage without changing thresholds.

## Native candidate

Behaviour RED: five Today tests failed against explicit empty implementations.
GREEN: all five pass. One URLSession transport test checks actual account and
desktop headers, snake-case bodies, list/create/complete and undated decoding.
An initial test used `request.httpBody` directly and crashed; switching to the
existing stream-aware `bodyData` helper fixed the test harness. Final native
suite 112/112 passes, no skips. Scope includes local day buckets, disposal/account
guards, duplicate-save suppression, retry and persisted completion.

Signed arm64 app/sidecar build and the canonical real packaged workflow pass.
The runner compiles production Today controller/API types and proves linked
undated create/complete/reload plus cross-account link rejection against a
disposable backend. Owned processes stop and scratch is removed. This is not
full native GUI automation or release signing/notarisation.

Native implementation is in commit `70836a9`.

## Mobile candidate

Five behaviour cases initially failed. They passed after implementation and the
coverage expanded to seven cases, including late reads and failed-completion
retry. All 196 unit tests pass, type checks pass and
the actual disposable-backend workflow includes coursework/ownership. All 24
phone-browser interface cases pass after explicitly navigating Library where
older tests assumed it was the landing screen. Existing assertions and guest
no-network checks remain. New Today case runs on WebKit/iPhone and Chromium/Pixel.
Both native Hermes bundles export successfully.

Final measured whole-app coverage:
49.64% lines / 43.66% branches. Browser checks are not native device validation;
no release build, device SecureStore/restart or live school connection is claimed.
Independent mobile review is pending. The add form was subsequently collapsed
by default to keep saved coursework visible; the final 24 UI cases pass.
A final mobile regression exposed notebook-library errors being hidden on the
Today tab. Both phone scenarios failed first; the common header now shows the
error and a library retry action, which clears stale errors before reloading.
All 24 interface cases pass afterward, as do 196 unit tests, type checks, the backend integration check and both
Hermes exports. Mobile review remains pending.

## Remaining gates

Independent mobile approval before its commit; current native/mobile GUI/device
coverage; mobile dependency/release floors and toolchain; full course creation,
assignment editing, due-review/resume links and course overview. No deployment,
push, real-account write, telemetry, AI service or school credential was added.
