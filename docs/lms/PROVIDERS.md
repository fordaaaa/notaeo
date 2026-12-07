# LMS access requirements — checked 2026-10-24

Research only. No school account was connected, OAuth project registered, school
credentials read, provider material downloaded or hosted configuration changed.
The D2L school URL is pending an owner reply. SPEC.md defines the bounded first
implementation milestone; PLAN.md is not a completed feature.

## Google Classroom

Use read-only consent from the student. For the first milestone, request course
listing and the student's own coursework scope, rather than the current
teacher-oriented `classroom.coursework.students.readonly`. Google explicitly
distinguishes student and teacher/administrator coursework scopes.
[Scope reference](https://developers.google.com/workspace/classroom/guides/auth),
[coursework guide](https://developers.google.com/workspace/classroom/guides/manage-coursework).

Courses, assignments, due information and published material metadata are useful
separate resources. The course-work-material endpoint has its own read-only
scope. This should be requested when material listing is actually implemented,
not silently added to the first assignment-only flow.
[Materials API](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWorkMaterials/list).

Attachment references do not imply download access. Drive files/Google Docs
need their own permission-aware read/export path; YouTube/external links may
require different handling. Do not claim that connecting Classroom downloads
and reads every attachment. Google explicitly warns that submission access
does not imply attachment access in its coursework guide above.

Operator setup needs a Google OAuth application, the relevant API enabled,
correct client type/redirect registration and consent settings permitted by the
school. Native loopback versus hosted callback registration must match the
actual app flow. This repo must not embed hosted client secrets or ask students
to paste school passwords/provider refresh tokens. Real connection testing is
pending authorized configuration, not proven by canned HTTP tests.

## D2L Brightspace

Brightspace supports OAuth 2 and requires application registration before API
access. The official endpoints are `https://auth.brightspace.com/oauth2/auth`
and `https://auth.brightspace.com/core/connect/token`. Scopes must match the
registered app. API access depends on both the granted scopes and the user's
Brightspace permissions.
[OAuth reference](https://docs.valence.desire2learn.com/basic/oauth2.html).

App registration through Manage Extensibility requires the school's
"Can Manage API Applications" permission. A student's ordinary login alone
does not establish that Notaeo can register an API app.
[Manage Extensibility permissions](https://community.d2l.com/brightspace/kb/articles/27522-manage-extensibility-permissions).

Course content is a hierarchy of modules and topics. Topics may be files,
links or other activity types, and availability/lock/hidden fields matter.
Listing that hierarchy is separate from obtaining readable file content.
[Content reference](https://docs.valence.desire2learn.com/res/content.html).

Before implementing a live D2L connector, confirm:

1. The actual school URL, supported API versions and authorized test student.
2. Who can register the app and which read-only enrollment/content/assignment
   scopes and user permissions the school allows.
3. Approved callback registration and secure handling of rotating refresh tokens.
4. A fixed approved HTTPS tenant origin, safe redirects and strict credential
   forwarding rules; a school URL field must not become an arbitrary-token-fetch
   or server-side request surface.
5. Which visible items can actually be read/downloaded, with format/size caps,
   provenance and a clear unsupported/inaccessible item summary.

Do not implement an "import everything" scrape, school-password form or fake
Connected state while these requirements are unknown. A calendar feed, if later
offered, can help with dates but is not a substitute for course-content access.

## Student-facing first flow

Connections → select platform → consent in its browser → choose courses →
preview/import assignments → see a real summary and last-sync state. Disconnect
stops future access; already imported student work is preserved. Content import
comes after this connection contract, using deliberate selections and proven
read permissions. No school write, submission or grading is part of this flow.
