# SERVINN — Final Defense Study Guide

**Prepared:** December 9, 2026  
**Audience:** BS Information Technology capstone team  
**Evidence:** inspected project source, configuration, templates, scripts, operational documentation, and the existing automated test suite.

> This document describes the implementation, not a substitute research manuscript. No manuscript, respondent dataset, formal evaluation report, or matching-accuracy experiment was available in the inspected documentation. Objectives and technology rationales below are implementation-based interpretations, not quotations from an approved proposal. Production database contents and confidential credentials were not inspected.

## 1. System Overview

### System title, background, and purpose

The implemented product name is **SERVINN**, a local employment and profile cross-matching web system. Confirm your complete official thesis title against your approved manuscript.

SERVINN connects job seekers and employers through searchable postings, compatibility rankings, applications, and administrator review. It addresses fragmented local opportunities, difficulty finding relevant work, unreviewed postings, and limited application-status visibility. These are intended problems addressed; their measured prevalence must come from your research.

### Objectives

**General objective:** provide a web platform for local employment discovery and recruitment with profile matching and administrative review.

Specific objectives supported by the implementation:

- Register job seekers and employers and collect structured profiles.
- Collect private identity documents for administrator review.
- Hold job submissions for review before publication.
- Rank opportunities using profile and job information.
- Support applications, interview invitations, acceptance, rejection, and hiring updates.
- Send email for supported account/application decisions.
- Provide account review and application reports.
- Offer English, Filipino, and Hiligaynon interface choices.

### Target users and beneficiaries

| Role | Main benefit |
|---|---|
| Visitor | Read information/privacy pages and browse published job search/details |
| Job seeker | Build a profile, discover/save jobs, apply, and track outcomes |
| Employer | Manage company information, submit postings, and review applicants |
| Administrator | Review documents/accounts/jobs and monitor recorded activity |

Beneficiaries include local applicants, households/businesses recruiting workers, and administrators managing the platform.

### Scope and limitations

Implemented occupations include nanny, tutor, plumber, carpenter, cleaner, and related local services. The system manages discovery and recruitment records; it does not guarantee employment, qualification authenticity, or employer conduct.

Internet and third-party services are required. Verification is manual. Payroll, payment processing, built-in video interviews, automated government identity checking, trained machine learning, and comprehensive disaster recovery are not established features. Render Free's local SQLite remains temporary unless separately made durable.

## 2. System Architecture and Technologies

### Architecture

```text
Browser: HTML + CSS + JavaScript
              |
          HTTPS request
              |
Django URL -> view -> forms/permissions -> HTML template response
              |
              +-- Firestore: employment and account records
              +-- SQLite: Django administrators and sessions
              +-- Private Supabase Storage: uploaded file bytes
              +-- Google OAuth/OIDC: Google identity
              +-- Brevo HTTPS or SMTP: email delivery
```

This is a modular, server-rendered Django application. It is not a React application or microservices deployment. Django uses URL routing, views, forms, templates, and middleware. Application collections use the Firestore client rather than custom Django ORM models.

### Technologies and reasons

Rationales are defensible engineering explanations consistent with implementation, not documented comparative-study results.

| Technology | Purpose | Rationale |
|---|---|---|
| HTML5 and Django templates | Server-rendered pages/forms | Straightforward form workflows and reusable components |
| Plain CSS | Responsive cards, grids, buttons, focus states | Direct layout control without a CSS framework |
| JavaScript | Wizard, translations, previews, moderation feedback, ratings | Browser interactivity without SPA complexity |
| Python 3.14 | Server language, `.python-version` | Fits Django and application logic |
| Django 6.1 | Routing, forms, sessions, middleware, admin auth | Reuses established web infrastructure |
| google-cloud-firestore 2.34.1 | Document database access | Flexible account/employment records |
| SQLite | Framework auth/session records | Simple local setup; hosted persistence needs improvement |
| Supabase Storage HTTP API | Private uploaded files | Separates file bytes from database metadata |
| google-auth 2.56.3 | ID-token verification | Checks identity claims through a library |
| requests 2.34.2 | OAuth, storage, Brevo requests | Explicit timeouts and response handling |
| cryptography 50.0.0 | Fernet-encrypted local service settings | Keeps saved credentials out of plaintext files |
| python-dotenv 1.2.4 | Local configuration loading | Keeps deployment values outside source |
| Gunicorn | Linux WSGI process on Render | Runs Django outside development server |
| WhiteNoise | Collected production static files | Serves compressed/versioned CSS and JavaScript |
| Git/GitHub | Version control/source hosting | Reviewable changes and deployment source |
| Render | Hosting | Repository-driven deployment and environment settings |

Versions above come from `requirements.txt`, not inspection of the live deployment. Gunicorn/WhiteNoise use ranges. Some pages load Google Fonts. Current requirements do not use Bootstrap, Tailwind, Firebase Authentication, Prisma, or a PostgreSQL adapter.

### Files and folders

| Path | Responsibility |
|---|---|
| `accounts/` | Registration, credentials, OAuth/OTP, verification, privacy, private files |
| `jobseekers/` | Dashboard, profile, applications, saved jobs, document replacement |
| `employers/` | Company settings, postings, applicants, decision emails |
| `jobs/` | Search, matching, publication rules, locations, ratings, employer display |
| `admin_panel/` | Account/job review, reports, sign-in settings |
| `servinn_core/` | Settings, root routes, Firestore client, moderation, shared tests |
| `templates/` | Landing/error pages and shared includes |
| `static/` | Source CSS/JS/images; `css/auth.css` styles login and registration |
| `staticfiles/` | Generated collectstatic output |
| `private_uploads/` | Local private-file fallback; not automatically shared with Render |
| `.runtime/` | Private credentials and encrypted service configuration |
| `backups/` | Recovery material; existence is not proof of automated backups |
| `env/` | Local Python environment, not application source |
| `build.sh` | Install requirements and collect static assets |
| `start.sh` | Migrate SQLite, bootstrap admin, start one Gunicorn worker/four threads |
| `firestore.rules` | Deny direct client access; trusted server uses IAM |
| `docs/` and root setup/workflow documents | Operational guidance, not formal research evaluation |

## 3. System Features and Functionalities

### Feature inventory

| Feature | Status and behavior | Implementation reference |
|---|---|---|
| Email/password registration/login | Implemented; Firestore account, password hashing, session and dashboard routing | `accounts/views.py`: `register_seeker`, `register_employer`, `login_view` |
| Google sign-in | Implemented OAuth/OIDC plus application email code; provider configuration required | `accounts/google_oauth.py`, `email_auth.py` |
| Profile wizard | Implemented as five browser steps in one HTML form | `create_profile.html`, `static/js/profile_steps.js` |
| Identity submission | Photo, ID front/back, selfie, optional resume; human review | `accounts/profile_forms.py`, `create_profile` |
| Skills and Other | Multiple choices and specified custom skills | `jobs/skill_forms.py`, `categories.py` |
| Expanded ID choices | Centralized list including Senior Citizen/PWD; no authenticity API | `accounts/id_types.py` |
| Privacy/agreement | Policy view and stored acceptance/version/time | `accounts/privacy.py`, profile handler/templates |
| Search/filtering | Keyword/location/type; dashboard salary/period/experience/saved/applied filters | `jobs/views.py`, `jobseekers/views.py` |
| Compatibility | Implemented deterministic ranking; different formulas on two routes | `jobs/matching_algorithm.py` |
| Saved jobs | Save/unsave owner/job records | `toggle_save_job` |
| Job ratings | Valid integer 1–5 values and aggregates; per-account hashed document key | `jobs/ratings.py`, `rate_job` |
| Employer profile/photo | Selected business fields through approved-job context | `jobs/employer_profiles.py`, `jobs/views.py` |
| Job moderation | Pending first; approve/reject/corrections; edits return to review | Employer/admin views, `jobs/publication.py` |
| Applications/tracker | Submission, duplicate query, owner tracking/deletion | `jobseekers/views.py` |
| Applicant decisions | Employer ownership, interview information, accepted/rejected/hired | `employers/views.py`, `workflow_forms.py` |
| Application email | Interview Invitation, Accepted, Rejected, Hired; repeat suppression | `employers/notifications.py` |
| Profile review email | Changed Verified/Rejected outcomes for job seekers | `accounts/profile_notifications.py`, admin review view |
| Reports | Counts, breakdowns, search and pagination | `admin_panel/views.py:system_reports` |
| Three languages | Dictionary-based UI; partial coverage | `static/js/language_controller.js`, catalogs |
| Profanity checks | Configured terms and normalization, not contextual AI | `servinn_core/moderation.py` |
| Friendly error popups | Recovery UI; unexpected errors may become generic 503 | `accounts/middleware.py`, error assets |
| Phone login | Retired; old endpoint returns HTTP 410 | `phone_login`, `accounts/test_phone_login.py` |
| Automated backup, password reset, antivirus, live chat/video | Not established as implemented | Do not claim these features |

### Access permissions

| Action | Visitor | Seeker | Employer | Administrator |
|---|---|---|---|---|
| Published search/details | Yes | Yes | Yes | Public route available |
| Apply/save/rate | No | Yes; apply has verification gate | No | Not ordinary admin workflow |
| Submit/edit company postings | No | No | Own records | Review/moderate |
| Decide applicant outcome | No | No | Own applications | Not ordinary hiring workflow |
| Download IDs/selfies | No | Own | Own | Authorized superuser |
| Review accounts/jobs/reports | No | No | No | Yes |

`accounts/decorators.py:role_required` uses session email/role for ordinary users. Admin pages require an authenticated, active Django superuser. `accounts/views.py:profile_file` independently checks owner/admin before retrieving a private file.

### Workflow

1. Register with email/password or start Google sign-in.
2. Password accounts log in after registration; Google users complete OAuth and the extra email code.
3. New users complete Personal details, Address, Skills and resume, Identity documents, and Confirmation.
4. Accepted agreement/version/time are recorded; profile becomes Under Review.
5. Admin reviews documents and changes the account decision.
6. Employer with completed profile submits a job; admin separately reviews the posting.
7. Active + Approved jobs become searchable. Compatibility ranks suggestions; filters narrow them.
8. Verified/Approved seeker applies; employer reads qualifications and saves a decision/interview.
9. Tracker reflects stored state; supported emails are attempted after saving.
10. Closing/archiving hides a job; editing content returns it to review.

**Important:** `employers/views.py:post_job` requires authentication, employer role, and profile completion. It does not explicitly require the employer account's clearance status to be Verified. Job publication approval is a separate gate.

### Dashboard differences

- **Seeker:** ranked opportunities, filters, application/saved/accepted counts, profile status, recent applications.
- **Employer:** company summary, own postings and dedicated postings page, application summaries, applicant review and status actions.
- **Admin:** platform counts, pending accounts/jobs, recent reviews, directory, private documents, reports and service settings.

## 4. Database Management

### Storage structure

Firestore is a document database, not SQL tables. Supabase is used for file storage, not as the application's PostgreSQL database. SQLite remains separate framework storage.

| Collection/storage | Identifier | Important fields |
|---|---|---|
| `users` | Normalized email document ID | role, names/company, password hash/Google identity, profile completion, skills, address, preferences, review fields, file metadata |
| `job_postings` | Generated document ID | employer_email, title, category, skills, location, type, salary/pay period, experience, publication/review states and times |
| `applications` | Generated ID | job_id, applicant_email, employer_email, snapshot names/job details, status, interview, history, email fingerprint |
| `saved_jobs` | Generated ID | user_email, job_id, saved_at |
| `job_postings/{job_id}/ratings` | SHA-256 account key | rating value and related update metadata |
| Private Supabase bucket | Random object name | Actual bytes; path/name/content type live in Firestore metadata |
| SQLite | Django-managed IDs/session keys | Default administrator/auth/session/framework migration records |

Exact deployed SQLite tables were not queried. Standard Django migrations manage framework tables; inspected application records are not custom SQL models.

### Relationships

```text
Employer 1 -- many Jobs
Job      1 -- many Applications
Seeker   1 -- many Applications
Seeker   1 -- many Saved-job records -- 1 Job
Job      1 -- many Rating documents
User     1 -- multiple metadata fields -- private file objects
```

Email fields and job IDs are logical references, not database-enforced foreign keys. Firestore does not automatically enforce cascading deletion. Email-as-ID simplifies lookup but complicates email changes and can expose identifiers in URL/access logs.

### Retrieval and integrity

- `servinn_core/firestore_config.py:get_client` lazily initializes a service-account client and refreshes it when configuration/key-file version changes.
- Views use `.get()`, `.create()`, `.update()`, `.add()`, and filtered `.where(...).stream()` queries.
- Applications store snapshot names/job details; applicant review also reads current qualifications. Historical and current values may differ.
- Account `.create()` rejects duplicate IDs. Application/save duplicate checks are query-before-insert and can race under simultaneous requests.
- Forms validate supported fields; a flexible document schema still needs application discipline.
- `jobs/publication.py:update_snapshot` uses update-time preconditions for selected job/application changes.
- No transaction spans Firestore and Supabase. `discard_uploads` performs best-effort rollback, but orphaned objects remain possible.

### Backup and recovery

No inspected scheduled export/restore workflow proves automatic recovery. Existing backup material must be verified.

Recommended operational procedure, **not an implemented automatic feature**:

1. Back up/export Firestore through an approved administrative process.
2. Preserve bucket bytes and metadata together.
3. Back up SQLite consistently; protect service configuration separately.
4. Define retention/access and rehearse restore into an isolated environment.
5. Verify relationships and private downloads after restoration.

An upload record cannot recreate missing bytes. Connecting Supabase does not transfer old local files. Missing originals need restore or owner re-upload. Admin bootstrap recreates one configured administrator if absent; it does not restore every administrator/session.

## 5. Algorithms and System Logic

### Main dashboard: `score_job(profile, job)`

Reference: `jobs/matching_algorithm.py`; called by `jobseekers/views.py:dashboard`.

1. Trim and case-fold skills; split comma strings where supported.
2. Skill component = `70 × matched required skills / total required skills`; no requirements gives zero.
3. Compare meaningful job-title words with profile skill/category-alias words. All retained title words must match. Longer words permit limited typo matching: same first character, both length at least four, `SequenceMatcher` ratio at least 0.85.
4. A title match raises the skill/title component to at least 70.
5. Add 20 for a nonempty case-insensitive location substring match.
6. Add 10 for exact preferred job-type equality; round and rank descending.

Example: Nanny title matches Nanny skill, location matches, Full-time matches: `70 + 20 + 10 = 100`. Without a title match, two of four required skills plus matching location/type gives `35 + 20 + 10 = 65`.

**A score is compatibility with entered data, not probability of hiring.** Do not promise every typo matches. Location text matching is not distance measurement.

### Separate recommendations: `generate_smart_matches`

Used by `jobs/views.py:job_recommendations`:

`score = 60 × Jaccard + category points + experience points`

- Jaccard = intersection size / union size; empty sets give zero.
- Category = 25 for nonempty exact category equality, otherwise zero.
- Experience = 15 when an experience value exists, otherwise 5. It does not validate years or quality.
- Keep scores at least 15, then sort descending.

This differs from dashboard scoring. Category strings may differ between occupational preferences and posting categories. Consolidation and experimental calibration are future improvements, not completed work.

### Publication state machine

`is_published(job)` requires `status == Active` **and** `review_status == Approved`.

| Event | Result |
|---|---|
| Employer submits | Pending Review / Pending |
| Admin approves | Active / Approved |
| Admin rejects | Rejected / Rejected |
| Admin requests corrections | Changes Requested / Changes Requested |
| Employer edits content | Back to Pending Review / Pending |
| Close/archive | Hidden; existing applications retained |

### Applications and notifications

`apply_job` checks seeker clearance, published job, and existing seeker/job records before creating an application. `update_applicant_status` checks ownership, validates interview data, and requires Accepted/Hired before Hired. Other state transitions are less strictly constrained.

Supported email outcomes: Interview Invitation, Accepted, Rejected, Hired. A SHA-256 fingerprint of status/message/interview details suppresses normally repeated sends. Decision persistence precedes delivery. Unsent notifications can be retried by saving again. Provider acceptance is not proof of inbox delivery; sending followed by delivery-record failure can cause a duplicate retry.

### Other algorithms

- **Haversine:** `jobs/location_engine.py` calculates geographic distance from coordinates. Missing-coordinate jobs remain with unknown distance. Normal forms do not establish automatic geocoding, and `job_search` subsequently sorts by title/latest. Do not claim a complete nearest-first GIS service.
- **Ratings:** `jobs/ratings.py` averages valid integer 1–5 values; display width = average × 20. Account hash identifies repeat ratings; it is not strong anonymization.
- **Profanity:** Unicode normalization, substitutions, repeated-letter reduction and configured term patterns. No trained harassment classifier or contextual understanding.
- **Translation:** dictionaries/localStorage and MutationObserver update selected UI. User content and some messages are excluded. Unknown phrases remain unchanged; not AI translation.
- **Wizard:** JavaScript shows/hides sections in one form and builds confirmation; server validation still decides acceptance.

| Input | Process | Output |
|---|---|---|
| Credentials | Hash verification or OAuth + email challenge | Session or safe error |
| Profile/files | Form validation, private save, metadata persistence | Under Review profile |
| Job | Validate, hold, admin review | Published job or feedback |
| Skills/preferences/jobs | Rule-based scoring/filtering | Ordered suggestions |
| Applicant decision | Ownership/state validation, save, email attempt | Tracker state and supported notification |

**AI answer:** this is explainable rule-based matching with fuzzy string comparison. No model training, neural network, predictive hiring, or measured AI accuracy is established.

## 6. System Security

### Implemented protections

| Area | Actual mechanism | Boundary |
|---|---|---|
| Password | Django `make_password`/`check_password`; legacy upgrade | Historical plaintext fallback still exists |
| Google identity | State, nonce, PKCE, audience/issuer/identity claims and subject checks | Google identity does not verify qualifications |
| Email code | Six digits, 600 seconds, 60-second cooldown, five attempts, hourly request limit | Not admin MFA or universal MFA |
| Sessions | Django server-backed sessions; rotation/flush at auth boundaries | Firestore ordinary users are not Django auth users |
| Admin | Active authenticated superuser | Session role alone is insufficient |
| Private files | Owner/admin checks, private bucket, random names, no-store/nosniff | Random URL alone is not authorization |
| Uploads | 5 MB, extension/signature/type restrictions | Not antivirus, OCR, or authenticity checking |
| Requests/rendering | CSRF middleware/tokens, template escaping, frame middleware | Not immunity to every attack |
| Deployment | HTTPS redirect, explicit hosts, proxy HTTPS, secure cookies | Development settings must not serve production |
| Credentials | Environment/private files; encrypted saved settings | Not encryption of all application records |
| Firestore | Deny direct client rules | Server SDK bypasses rules; IAM/views are essential |
| Storage HTTP | HTTPS host validation, server-only key, no redirects, timeouts, download limit | Live permissions and key validity still matter |

Fernet saved-settings encryption derives its key from the Django secret. Protect and preserve that secret; changing it can make saved settings unreadable. Never project `.env`, key files, token responses or encrypted-config recovery material.

### Weaknesses worth acknowledging

1. Ordinary custom registration checks required values but does not explicitly call Django password-strength validators or server email syntax validation. Browser validation is not enough. Admin bootstrap does validate strength.
2. `accounts/passwords.py` accepts unrecognized stored hashes as possible legacy plaintext and upgrades after successful login. Historical records need auditing/migration.
3. No general password/admin brute-force limiter or account lockout is established. OTP limits apply only to that challenge workflow.
4. Default cache is process-local. OTP state/limits disappear on restart and do not coordinate across multiple workers/instances.
5. `register_employer` initially sets verified true; profile submission resets false/Under Review. Public badge requires both Verified status and true. This is an inconsistent initial flag.
6. Shared profile submission accepts a role choice; stronger account-type consistency checks are a hardening priority. Admin is not an allowed form role.
7. File checks inspect lightweight signatures, not complete safe decoding/malware content.
8. Review records/history are not a comprehensive immutable audit trail.
9. Broad error middleware can present programming errors as generic 503 service failures; better safe diagnostics are needed.
10. Email identifiers in document URLs can appear in logs. Opaque identifiers would improve privacy.
11. No fixed automatic retention, complete self-service erasure, or coordinated provider/backup purge is established.
12. Production HSTS subdomain/preload settings are disabled, resulting in two earlier deployment-check warnings. Change only after validating domain requirements.

Suggested wording: **“These controls reduce risk. We do not claim independent security certification or complete protection.”** A policy page is not by itself proof of legal compliance.

## 7. System Development and Testing

### Methodology and process

No formal research manuscript/SDLC evidence was supplied. Do not invent Scrum, Waterfall, RAD, sample size, expert validation, or questionnaire results.

The repository supports describing modular development, iterative changes, and regression testing. A practical observed workflow is requirements -> forms/views/templates -> tests -> review -> Git commit -> deployment -> live configuration checks. That is not independent proof of a named research methodology.

### Actual test evidence

Run during guide preparation:

```text
python manage.py test --noinput
Ran 236 tests in 15.083s
OK
System check identified no issues (0 silenced).
```

Tests use isolated data, mocks, and local email capture. Intentional error tests emit recovery/rollback warnings. Passing tests do not prove provider credentials, inbox delivery, live upload persistence, full accessibility or production performance.

| Area | Example test files |
|---|---|
| Accounts/access | `accounts/test_password_login.py`, `test_role_access.py`, `test_admin_bootstrap.py` |
| OAuth/email | `accounts/test_social_login.py`, `test_email_configuration.py`, `test_brevo_backend.py` |
| Profile/files/privacy | `accounts/test_verification.py`, `test_uploads.py`, `test_supabase_storage.py`, `test_privacy.py` |
| Matching/publication/search | `jobs/test_matching.py`, `test_publication.py`, `test_search_flow.py` |
| Employer decisions | `employers/tests.py`, `test_edit_job.py`, `test_notifications.py` |
| Seeker workflows | `jobseekers/test_workflow.py`, `test_dashboard_filters.py` |
| Admin | `admin_panel/tests.py`, `test_account_profile.py`, `test_reports.py` |
| Shared | `servinn_core/test_languages.py`, `test_form_labels.py`, `test_routes.py`, `test_settings.py` |

Earlier audit results also reported parsing 96 Python files, compiling 39 templates, parsing 18 JS blocks, dependency consistency and no missing literal static references. These are earlier checks, not performance benchmarks or a code coverage percentage.

No documented matching accuracy, user evaluation score, load-test measurement, respondent count, or penetration-test certification was available.

### ISO/IEC 25010

Use the edition named by your approved manuscript/instrument. ISO identifies ISO/IEC 25010:2023 as a product-quality model with nine characteristics; do not mix it silently with an older eight-characteristic questionnaire. See [official ISO edition information](https://www.iso.org/standard/78176.html).

The following are candidate evaluation topics, **not completed scores or a complete reproduction of an ISO model**:

| Topic | Evidence or proposed measurement |
|---|---|
| Functional suitability | Demonstrate required workflows and negative cases |
| Performance efficiency | Measure latency/read counts; no benchmark established |
| Compatibility | Test target browsers and integrations |
| Usability/interaction capability | Evaluate labels, focus, forms, mobile tasks with users |
| Reliability | Failure tests and provider/restart recovery exercises |
| Security | Review access, uploads, secrets and request protections |
| Maintainability | Modular code/tests; measure change effort |
| Portability/flexibility | Test hosting/environment migration |

### Manuscript discrepancies to check

No actual manuscript comparison was possible. Reconcile any claims about:

- Firestore records versus Supabase files versus SQLite infrastructure.
- Direct OAuth, not Firebase Authentication.
- Two deterministic scoring formulas, not a trained model.
- Three dictionary-based languages, with partial coverage.
- One server form presented as five steps.
- Employer profile review versus separate job approval.
- Specific email triggers, not every status change.
- No automatic fraud checking, payroll or documented experimental accuracy.

## 8. Possible Final Defense Questions and Answers

These are suggested oral answers. Use verified manuscript details for research-specific questions.

### A. General system questions

**1. What is SERVINN?**  
“It is a local employment website connecting job seekers and employers through reviewed postings, profile matching, applications and decision tracking.”

**2. What problem does it address?**  
“It organizes local opportunities and application information, and adds administrator review before publishing jobs.”

**3. Who benefits?**  
“Applicants discover relevant work, employers manage recruitment, and administrators review records and content.”

**4. What is your main objective?**  
“To support local employment discovery and recruitment using structured profiles, explainable matching and review workflows.”

**5. How is it more than a job board?**  
“It adds compatibility ranking, private document review, moderated postings and application decisions with supported email notifications.”

**6. Does it guarantee employment?**  
“No. Employers still assess candidates and decide whom to hire.”

**7. What is outside scope?**  
“Payroll, payments, built-in video interviews, automated government identity checking and predictive hiring are not implemented.”

**8. Is it offline?**  
“No. Cloud records, authentication services and email require internet connectivity.”

### B. Technical questions

**9. What framework do you use?**  
“Django with Python. It handles routing, forms, sessions, middleware and server-rendered pages.”

**10. What is the frontend?**  
“HTML5 templates, plain CSS and JavaScript. It is not a React SPA.”

**11. Explain one request.**  
“Django routes the URL to a view, checks permissions, reads or validates data, and renders an HTML response.”

**12. Why Django?**  
“It provides established web tools so we can focus on employment workflows rather than rebuilding sessions and form handling.”

**13. Is matching machine learning?**  
“No trained model is implemented. It uses explicit rules, skill overlap and limited fuzzy string comparison.”

**14. How does dashboard matching work?**  
“Up to 70 points come from skills/title, 20 from location and 10 from employment preference.”

**15. Why two matching formulas?**  
“The dashboard and separate recommendations route currently call different functions. Consolidation would improve consistency.”

**16. How do languages work?**  
“JavaScript applies a dictionary for three languages and remembers the choice in localStorage.”

### C. Database questions

**17. What database do you use?**  
“Firestore holds application data. SQLite holds Django administrators and sessions; Supabase stores file bytes.”

**18. Is Supabase your PostgreSQL database?**  
“No. Here we use Supabase Storage through its HTTP API, not its database as our application store.”

**19. What collections exist?**  
“Users, job postings, applications, saved jobs, and ratings nested under individual jobs.”

**20. What are your keys?**  
“Firestore document IDs identify records. User documents use email; jobs and applications have generated IDs.”

**21. Are there foreign keys?**  
“We store logical job/user references. Firestore does not enforce SQL foreign keys or cascades.”

**22. Why separate files and metadata?**  
“The database tracks a file's path and details; the private bucket holds its actual bytes.”

**23. Can metadata recover a missing ID?**  
“No. We need the original bytes, a valid backup, or a replacement upload.”

**24. How do you prevent duplicate applications?**  
“We check existing seeker/job records before insertion. Concurrent submissions need stronger atomic uniqueness.”

### D. Security questions

**25. How are passwords protected?**  
“New passwords use Django hashes. Legacy values can be upgraded after successful login, so historical records need auditing.”

**26. Is hashing encryption?**  
“No. Hashing supports verification without recovering the original; encryption is reversible with a key.”

**27. How does Google sign-in work?**  
“OAuth authorization code flow uses PKCE and verified identity claims, followed by our extra email challenge.”

**28. How long does a code last?**  
“Ten minutes, with a resend cooldown, hourly request limit and limited verification attempts.”

**29. Can an employer download applicant IDs?**  
“Not through the private endpoint. Identity files are limited to the owner and authorized administrators.”

**30. What protects the admin portal?**  
“An active authenticated Django superuser is required; an ordinary role string is insufficient.”

**31. How are uploads checked?**  
“By size, extension and initial signature. That is basic validation, not antivirus or proof of authenticity.”

**32. What do Firestore rules protect?**  
“They block direct client access. The trusted server uses IAM, so server authorization remains essential.”

### E. Research and methodology questions

**33. What methodology did you use?**  
“We must answer using our approved manuscript. The code shows modular iterative engineering, but does not prove a named research methodology.”

**34. How many respondents evaluated it?**  
“We will provide the number from actual evaluation records; source code does not establish that number.”

**35. What testing evidence exists?**  
“The current run passed 236 automated tests covering major workflows and failure conditions.”

**36. Does that mean 100% accuracy?**  
“No. Test success is not statistical matching accuracy or proof of complete real-world reliability.”

**37. Is it ISO certified?**  
“No certification is established. A quality model can structure evaluation without implying certification.”

**38. How would you evaluate usability?**  
“With a documented instrument and representative users doing real tasks, reporting only collected results.”

**39. How do you justify matching weights?**  
“They prioritize skill/occupation relevance. They are design choices, not weights learned from employment outcomes.”

**40. What proves effectiveness?**  
“We can show implemented workflows and tests. Claims of improved employment outcomes require separate research evidence.”

### F. Difficult and critical questions

**41. A 100% match candidate performed poorly. Why?**  
“The score compares entered information. It does not prove competence or predict employment success.”

**42. Must the employer be verified before submission?**  
“Current submission checks role, login and profile completion. Job approval is required for publication, but account Verified status is not explicitly checked by that view.”

**43. Why does employer registration initially set verified true?**  
“It is an inconsistent initial flag. Profile submission resets it, and the public badge checks status plus flag. We identify it as a correction priority.”

**44. Are all passwords strong?**  
“Admin bootstrap validates strength; ordinary custom registration does not explicitly invoke the configured strength validators.”

**45. Can moderation detect all harassment?**  
“No. It catches configured terms and some obfuscation. Context and new slang can cause misses or false positives.”

**46. Are backups automatic?**  
“No complete automated backup/restore workflow was established in the inspected code.”

**47. What happens on a Render restart?**  
“External Firestore/Supabase persist independently. Temporary local SQLite/uploads may be lost, and in-memory email challenges are cleared.”

**48. Is it completely secure?**  
“No system can be honestly described that way. We implemented specific safeguards and acknowledge remaining risks.”

### G. Scenario-based questions

**49. Why is a new job invisible?**  
“It is pending review. Visibility requires Active and Approved.”

**50. What happens after editing a published job?**  
“It returns to review and becomes hidden until approved again.”

**51. Email fails after acceptance. Is acceptance lost?**  
“No. The decision is saved first, and delivery failure is reported separately for retry.”

**52. Will saving twice send two emails?**  
“The stored fingerprint normally suppresses unchanged repeats. A failure to save the delivery record after sending can still cause duplication.”

**53. Someone guesses another user's download URL.**  
“The endpoint checks owner/admin access before retrieving the file. Guessing should not authorize it.”

**54. Repeated wrong email codes?**  
“Attempts are limited and the challenge is removed at the threshold; the user must restart sign-in.”

**55. Two admins review an edited posting.**  
“Version checks and update-time preconditions prevent silent approval of stale content.”

**56. Does changing language alter records?**  
“No. It translates selected browser interface text, preserving form values and excluded user content.”

### H. Limitations and future improvements

**57. What should improve first?**  
“Durable admin/session storage, registration validation, login throttling and unified matching rules.”

**58. How would it scale?**  
“Shared cache/session services, database-level pagination, fewer repeated reads, background email jobs and measured load testing.”

**59. Would you add AI?**  
“Only with suitable consented data, a clear need and evaluated fairness/accuracy. Current rules are easier to explain.”

**60. How would you improve location?**  
“Validated coordinates, consented geocoding and consistent distance sorting.”

**61. How would you improve recovery?**  
“Coordinate database/file backups, define retention, and rehearse restores in isolation.”

**62. Why retain a phone-login test?**  
“It ensures old authentication tokens cannot reactivate a retired feature.”

**63. Why not delete every old folder?**  
“Folders may contain recovery material or deployment assets. Purpose and references must be checked first.”

**64. What is your strongest honest claim?**  
“We implemented and tested a local recruitment workflow with moderated jobs, explainable matching, private documents and tracked decisions, while identifying operational limits.”

## 9. System Demonstration Guide

### Preparation

- Use synthetic/consented demo profiles and documents; do not project real IDs or secret settings.
- Prepare separate seeker, employer and admin browser sessions.
- Confirm deployed commit, OAuth callback, mail sender, private storage and administrator access.
- Prepare an approved job and a new pending job, with a simple known scoring example.
- Use a future Asia/Manila interview date and safe sample meeting link.
- Prepare labeled fallback screenshots/local tests for network-dependent steps.
- Do not run destructive examples against real records.

### Suggested 15–20 minute script

| Step | Show | Suggested narration |
|---|---|---|
| 1 | Landing/users | “SERVINN supports local applicants, employers and administrators.” |
| 2 | Privacy policy | “This explains collection, use, visibility and user choices.” |
| 3 | Registration/login | “Email/password and direct Google sign-in are available; Google also requires an email code.” |
| 4 | Profile steps | “These steps share one form. We collect structured details and privately store documents.” |
| 5 | Admin review | “Human review produces a recorded decision; format validation is not authenticity checking.” |
| 6 | Employer submits job | “Submission does not publish immediately.” |
| 7 | Admin approves | “Only approved active content becomes available.” |
| 8 | Seeker matching/filtering | “Here is the 70/20/10 calculation; it is a suggestion, not hiring probability.” |
| 9 | Save and apply | “The application references the seeker and job.” |
| 10 | Employer applicant review/interview | “The employer checks qualifications and records a future schedule and location/link.” |
| 11 | Tracker/mailbox | “The saved decision is authoritative; inbox delivery must be verified separately.” |
| 12 | Accept then Hired | “Hiring requires prior acceptance; supported decisions trigger notification attempts.” |
| 13 | Admin reports/permissions | “Reports summarize recorded states; private IDs are not exposed to ordinary employers.” |
| 14 | Limitations | “Priorities include durable infrastructure, stronger validation and calibrated consistent matching.” |

Useful negative cases: unauthenticated protected URL, unsupported file, pending job absent from search, correction feedback, and a prepared safe email-failure example.

If a live step fails, say: “The service call failed. We will distinguish saved state from integration delivery, show our prepared evidence, and not claim success without confirmation.” Never bypass authorization to make a demonstration appear successful.

## 10. Quick Review and Cheat Sheet

### Technical terms

| Term | Meaning |
|---|---|
| Framework | Reusable tools and structure for application development |
| View/template | Request-handling function / HTML filled with data |
| Session | State connecting requests to signed-in activity |
| Authentication/authorization | Checking identity / checking allowed actions |
| Hash/encryption | One-way verification value / reversible protection with key |
| OAuth/OIDC | Authorization flow / identity layer with verified claims |
| PKCE | Binds code exchange to the initiating authentication flow |
| CSRF | Forged request through another person's browser session |
| XSS | Untrusted content executed as browser code |
| IAM | Cloud identity/service permissions |
| Document/collection | Firestore record / group of records |
| Logical reference | Stored ID linking records without SQL enforcement |
| Optimistic concurrency | Reject write if data changed since read |
| Jaccard | Intersection divided by union |
| Haversine | Geographic coordinate distance formula |
| Regression test | Checks old behavior still works after changes |
| Idempotency | Repeat operation without unintended duplicate effects |
| Metadata | File information rather than actual bytes |

### Memorize these facts

- Main score: **70 skill/title + 20 location + 10 employment type**.
- Separate route: **60 Jaccard + 25 category + 15/5 experience**, threshold 15.
- Public job: **Active AND Approved**.
- Google code: **6 digits, 10 minutes, 60-second cooldown, 5 attempts**.
- Uploads: **5 MB**; JPG/PNG photos/selfies, PDF resumes, permitted documents JPG/PNG/PDF.
- Languages: **English, Filipino, Hiligaynon**, dictionary-based.
- Test evidence: **236 passing tests**, not matching accuracy.
- Persistence: **Firestore records, Supabase bytes, SQLite admin/sessions**.
- Employment decisions are **human**, not automated hiring.

### Strengths and weaknesses

| Strength | Limitation |
|---|---|
| Approval before publication | Separate employer-account verification gap |
| Explainable matching | Two formulas, no measured predictive accuracy |
| Private document controls | Lightweight validation; old bytes may be missing |
| Modular code/tests | Not proof of all live integrations or full coverage |
| Email retry/suppression | No durable queue/exactly-once guarantee |
| Three-language UI | Partial dictionary coverage |
| Production settings separation | Temporary SQLite and process-local OTP cache |

### Rapid answers

1. Framework: **Django/Python**.
2. Frontend: **HTML5, plain CSS, JavaScript, Django templates**.
3. Database: **Firestore; SQLite for framework accounts/sessions**.
4. Uploads: **private Supabase when configured**.
5. AI: **rule-based ranking, no trained model**.
6. Publication: **admin-approved and active**.
7. Hiring authority: **employer**.
8. Private ID access: **owner/authorized admin**.
9. Evaluation evidence: **automated tests; no supplied survey scores**.
10. Future work: **durability, validation/throttling, unified evaluated matching**.

## Source Reference Index

Use filenames and function names while rehearsing; line numbers change as code evolves.

- `accounts/views.py`: registration/login, profile, OAuth completion, admin login, `profile_file`.
- `accounts/google_oauth.py`: `authorization`, `exchange`, configuration handling.
- `accounts/email_auth.py`: `issue`, `consume`, `resend`, code lifecycle.
- `accounts/passwords.py`: `verify_account_password`; legacy behavior.
- `accounts/decorators.py`: `role_required`.
- `accounts/profile_forms.py`, `id_types.py`: identity validation/options.
- `accounts/uploads.py`, `supabase_storage.py`: storage and rollback.
- `accounts/mail_settings.py`, `brevo_backend.py`, `profile_notifications.py`: mail configuration/delivery.
- `accounts/privacy.py`, privacy and agreement templates: disclosures/consent.
- `accounts/management/commands/ensure_admin.py`: bootstrap without resetting/promoting existing users.
- `jobseekers/views.py`, forms/workflow forms: dashboard, filters, apply/save/rate/tracker/documents.
- `employers/views.py`, forms/workflow forms, `notifications.py`: company/jobs/decisions/emails.
- `jobs/matching_algorithm.py`, `location_engine.py`, `ratings.py`, `publication.py`: core algorithms and eligibility predicate.
- `jobs/categories.py`, `skill_forms.py`, `employer_profiles.py`: normalization/skills/public projection.
- `admin_panel/views.py`, `signin_settings.py`: review/reports/configuration.
- `servinn_core/settings.py`, `render_settings.py`, `firestore_config.py`, `moderation.py`: infrastructure/rules.
- Each app's `urls.py`: routes under `/accounts/`, `/jobseeker/`, `/employer/`, `/jobs/`, `/portal-admin/`.
- `static/js/profile_steps.js`, language controller/catalogs, moderation/rating scripts: browser logic.
- `static/css/auth.css`, app templates/shared includes: responsive UI.
- `requirements.txt`, `.python-version`, `build.sh`, `start.sh`, `firestore.rules`: dependency/deployment/access configuration.
- `JOB_REVIEW_WORKFLOW.md`, `SOCIAL_SIGNUP_SETUP.md`, `docs/RENDER_PREVIEW.md`, `FIRESTORE_SECURITY.md`, `BREVO_EMAIL_SETUP.md`, `SUPABASE_UPLOADS.md`: operational instructions.

**Final rehearsal reminder:** show what the code does, distinguish test evidence from live confirmation, acknowledge limitations, and use the approved manuscript for research claims. Proposed improvements are not completed features.
