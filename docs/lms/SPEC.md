# School connections — read-only course import

## Problem

A student should be able to connect their learning platform, choose the courses
they want in Notaeo, and use authorized coursework alongside planning and study.
Manually copying every assignment and reading breaks the connected workspace.

## Evidence and users

Owner request, 2026-10-24: start a D2L/Google Classroom connection that can import
and read course information. Repository inspection found an incomplete Google
connector with no native controls, teacher-oriented scopes, undated assignment
loss and a callback pointing at the removed website. Adoption and time saved
are assumptions; no student trial has been conducted.

For students enrolled in courses on Google Classroom or D2L Brightspace. Not for
teachers administering classes, other students' records, grading, submitting work
or managing school accounts.

## Hypothesis and success metrics

We believe a read-only, course-selective connection will reduce copying and let
students act on their coursework within Notaeo.

| Metric | Target | How measured |
| --- | --- | --- |
| Connection safety | Explicit consent; expired/replayed/cancelled grants cannot connect | OAuth lifecycle tests and operator account trial |
| Course choice | Only selected authorized courses are imported | Controlled multi-course API tests and native state tests |
| Assignment coverage | Dated and undated valid assignments persist; repeated imports do not duplicate records | API/storage regression cases |
| Source integrity | Imported records retain platform identifiers; unavailable/limited data is explained | Fixture inspection and import summaries |
| Account isolation | Other accounts cannot reuse a connection or access imported records | Cross-account API tests |
| Practical benefit | TBD — needs validation via timed student import/planning trial | No invented adoption or time-saving claim |

## Scope

First implementation milestone: Google Classroom connection status, browser
consent, explicit course selection, bounded read-only assignment import, repeat
import and disconnect, exposed in the native macOS app. Preserve existing local
work on repeat import. No import occurs just because a student connects.
Connection/setup failures must be distinct from an empty course list.

D2L and subsequent material import belong to this feature's roadmap. D2L live
connection configuration is **TBD — needs validation via the owner's school
URL, school app registration and authorized test account**. Do not represent a
planned connector as connected or guarantee every school exposes every object.

Next milestone: list accessible content/attachments and deliberately import
supported readable material into notebooks, preserving provenance and clearly
reporting inaccessible/unsupported items. Attachment metadata does not imply
permission to download or read the underlying file.

Out of scope for the first milestone: grades, other students' records, submission
or LMS writes, automatic background sync, teacher rosters, arbitrary file/browser
scraping, school-password collection, paid services, website restoration,
Windows/mobile UI parity, push notifications and private hosted deployment.
Basic study and source management must remain useful without any school or AI
connection.

## Delivery milestones

| Outcome | Status |
| --- | --- |
| Safe Google consent and bounded import contract | Pending |
| Student can select courses and import from native macOS | Pending |
| D2L school access and content-read permissions established | TBD — needs validation via school configuration |
| Readable materials become notebook sources | Future milestone; permissions/format validation required |

## Open questions and risks

Which D2L school/tenant? Can its administrators register the app? Which files
should be imported first? Google OAuth project/client registration and school
consent restrictions are TBD — needs validation via operator setup and test
account. No real provider credentials or school data have been supplied.

| Risk | Likelihood × impact | Mitigation |
| --- | --- | --- |
| School restricts app consent/API access | Plausible × connection unavailable | Honest setup status; no password/scraping workaround |
| OAuth replay or disconnect race | Plausible × unwanted connection | Short-lived single-use grants, verifier binding and commit-time cancellation guard |
| Partial/large provider responses | Plausible × missing work or long operation | Bounded pagination, explicit limit/error reporting, no silent completeness claim |
| Deadline shifted or undated work lost | Observed risk × wrong plan | UTC contract tests; preserve no-date assignments; no guessed local deadline |
| Repeat import destroys student's local progress | Plausible × lost work | Stable external IDs and preservation tests |
| Imported text treated as trusted commands | Plausible × unintended actions | Treat course content as data; no autonomous LMS writes or AI requirement |

Validation status: owner problem observed; users concrete; technical metrics
defined; student outcome targets TBD. Next: grounded implementation PLAN.
