# EventSphere — Event Management System

**Software Engineering ISE | Refactoring and Enhancement Project | 28 November 2026**

## Project Overview

EventSphere is a Flask-based web application for organising events, managing participant registrations and supervising platform activity. This project refactors an existing Event Management System rather than building a new application from scratch. The original project was backed up before modification.

## Original System Analysis and Objectives

The original system used User, Admin and Developer roles, lacked explicit event ownership, had incomplete registration feedback and contained outdated test assumptions. Its baseline suite reported 26 passes and 16 failures out of 42 tests.

The refactoring objectives were to improve separation of responsibilities, maintainability, access control, input validation, event scheduling, participant experience and automated regression testing. Functional enhancements were introduced alongside structural refactoring; not every change is a behaviour-preserving refactoring.

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python (local setup: 3.12.10), Flask 3.0.3 |
| Persistence | SQLAlchemy / Flask-SQLAlchemy, local SQLite |
| Authentication | Flask-Login, password hashing |
| Form security | Flask-WTF, CSRF protection |
| Notifications | Flask-Mailman |
| Frontend | Jinja2, HTML5, CSS3, Bootstrap, JavaScript, Inter and retro pixel typography |
| Testing | Pytest, isolated in-memory SQLite, mocked email delivery |

The original configuration used PostgreSQL/Supabase. The refactored demonstration uses SQLite through the existing `SUPABASE_DB_URL` configuration key. PostgreSQL deployment has not been revalidated.

## Roles and Permissions

| Operation | Administrator | Organiser | User |
|---|---|---|---|
| Browse/filter events | Yes | Yes | Yes |
| Role-specific dashboard | Yes | Yes | Yes |
| Approve/reject Organiser requests | Yes | No | No |
| Suspend/restore non-Administrator accounts | Yes | No | No |
| View platform event totals | Yes | No | No |
| Create events | No | Yes | No |
| Edit/delete own events | No | Yes | No |
| View own event participants | No | Yes | No |
| Register/cancel own registration | No | No | Yes |
| View/print own active pass | No | No | Yes |

Public signup permits User or Organiser requests. An Organiser applicant initially receives User privileges; an Administrator must approve the request before event management is permitted. Administrators are created using the local account creation script. Event deletion is restricted when registration records exist.

## Functional Enhancements

- **Event management:** owner-specific My Events, predefined categories, start/end schedule, registration deadline, venue overlap checks, capacity validation and free/paid fees.
- **Registration:** event information, prefilled name/email, department and class dropdowns, validated participant details, duplicate prevention, capacity and deadline checks, cancellation and re-registration.
- **Digital pass:** registration confirmation, pass ID, participant and event details, printable layout and access restricted to the owner of an active registration.
- **Administrator oversight:** account status controls, Organiser approvals, aggregate event registration counts and limited exposure of participant information.
- **Interface:** role-specific dashboards, purple pixel-grid hero, pixel-art illustration, clickable category tiles, event counts, selected category highlighting and improved contrast/print presentation. The retro design adapts assets from the supplied reference project.

Categories: Conference, Workshop, Seminar, Sports, Cultural, Competition, Other, Webinar, Hackathon and Meetup. A zero fee represents a free event; paid events require separate payment arrangements with the Organiser.

## Architecture and Refactoring

The existing application factory, Blueprint and service-layer architecture is retained and improved.

```text
Browser / Jinja2 templates / CSS / JS
                |
         Flask Blueprints
                |
   Authorization + service layer
                |
       SQLAlchemy models
                |
          SQLite database
```

- Routes handle HTTP requests and responses; services handle validation, business logic and database operations.
- Central role constants and reusable decorators enforce role permissions. Event ownership is checked independently of role membership.
- User-to-Event ownership is represented by `organiser_id`; Registration links User and Event and enforces a unique user/event pair. AdminRequest records Organiser approval decisions.
- Refactoring techniques include Extract Method, Parameterize Function, Replace Magic Strings with Symbolic Constants, Remove Duplicate Code, Remove Dead Code and Replace Deprecated API.
- Internal legacy names such as the `developer` Blueprint and `AdminRequest` model remain for compatibility; they do not represent a public Developer role.

## Project Structure

```text
event-management-system/
├── app/
│   ├── routes/          # auth, events, registrations, dashboard, developer
│   ├── services/        # event, registration and email logic
│   ├── static/          # CSS, JS and image assets
│   ├── templates/       # Jinja2 pages
│   ├── __init__.py      # application factory
│   ├── constants.py     # role constants
│   ├── decorators.py    # authorization
│   ├── exceptions.py
│   ├── extensions.py
│   └── models.py
├── scripts/
├── tests/
├── .env.example
├── .gitignore
├── config.py
├── create_db.py
├── create_role_accounts.py
├── pytest.ini
├── requirements.txt
├── run.py
├── CHANGELOG.md
├── README.md
└── LICENSE
```

## Installation and Local Setup (Windows CMD)

Open CMD in the extracted project root. Create and activate a virtual environment if one is not already configured:

```cmd
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
```

Create a `.env` file in the root using the following local configuration. Replace the secret with a unique random value (generate one with `python -c "import secrets; print(secrets.token_hex(32))"`).

```env
SUPABASE_DB_URL=sqlite:///event_management.db
SECRET_KEY=replace_with_unique_random_secret
MAIL_SERVER=localhost
MAIL_PORT=1025
MAIL_USE_TLS=False
MAIL_USE_SSL=False
MAIL_USERNAME=
MAIL_PASSWORD=
MAIL_DEFAULT_SENDER=noreply@example.com
```

Do not commit `.env`, real credentials, personal data or the local database. The SMTP settings above are placeholders for local development, not a working mail server.

### Initialize a fresh database

**Warning: the following script drops and recreates tables in the configured local SQLite database. Back up existing data first. Skip this step for an already initialized demonstration database.**

```cmd
python create_db.py
```

Enter `RESET` only after checking the displayed database path. Then create the Administrator account:

```cmd
python create_role_accounts.py
```

Follow the prompts for email and password. The Administrator username is `administrator`. Do not publish the password.

### Run the application

```cmd
python run.py
```

Open http://127.0.0.1:5000. Use the Flask development server only for local demonstration.

## Demonstration Workflow

1. Register an Organiser applicant and verify initial User privileges.
2. Login as Administrator, open Organiser Requests and approve the applicant.
3. Login again as Organiser; create an event with a future start/end time and registration deadline. Attempt an overlapping booking at the same venue to test rejection.
4. Register a separate User account, browse/filter events and register for an event. View and print the digital pass.
5. As Organiser, view participants for the owned event. As Administrator, view Platform Oversight.
6. Test restricted URLs, suspension/restoration, cancellation, seat restoration and re-registration. Confirm that a cancelled pass cannot be accessed.

## Testing and Validation

Run the configured automated suite from the root:

```cmd
python -m pytest -q
```

Final reported result after Change 017: **102 passed, 0 failed**.

| Metric | Original baseline | Final configured suite |
|---|---:|---:|
| Tests executed | 42 | 102 |
| Passed | 26 | 102 |
| Failed | 16 | 0 |
| Pass rate | 61.90% | 100% |

The suite was modernized and expanded by 60 tests; the pass rate increased by 38.10 percentage points. Because the suite changed, this is not a comparison of identical tests. Final code coverage, runtime and warning count were not recorded. To measure coverage separately, if pytest-cov is installed, run `python -m pytest --cov=app --cov-report=term-missing`.

Automated tests cover authentication, role restrictions, ownership, event validation, registration, email mocks, frontend rendering and oversight. Test configuration uses isolated in-memory SQLite; legacy scripts were revised to avoid destructive operations on the application database.

### Manual verification evidence

| Workflow | Evidence |
|---|---|
| Administrator login, dashboard and empty requests | Screenshots reviewed |
| Organiser approval and conditional privileges | User confirmed |
| Paid event creation, schedule and fee display | Screenshot reviewed |
| Venue overlap rejection | User confirmed |
| Registration and digital pass print preview | Screenshot reviewed |
| Platform oversight and registration count | Screenshot reviewed |
| Participant and restricted-route checks | User reported completion of preceding checks |
| Final retro UI | User confirmed verification |
| Free event creation, suspension/restoration, cancellation and re-registration | Guided; individual outcomes not separately confirmed |

## Before and After

| Area | Original | Refactored |
|---|---|---|
| Roles | User, Admin, Developer | User, Organiser, Administrator |
| Event ownership | Organiser name text | Account relationship and ownership checks |
| Scheduling | Start date/time | Start/end, deadline and venue overlap validation |
| Fees | Not part of original event form | Free/paid fee display |
| Registration | Limited feedback | Structured participant inputs and printable pass |
| Oversight | Legacy privileged management | Separate approval and platform supervision |
| UI | Standard Bootstrap theme | Retro purple theme and category tiles |
| Test suite | 26/42 passed | 102/102 passed |

## Known Limitations and Future Scope

- Payment is collected separately by the Organiser; no payment gateway, payment verification or refund system is implemented.
- Live SMTP delivery is not verified. Email mocks validate selected notification behaviour, not delivery to an inbox.
- Venue and capacity checks are application-level checks; simultaneous booking/registration race conditions are not guaranteed to be prevented.
- A printed pass is not proof of payment or current registration status. The Organiser must verify registration status at the event.
- Local SQLite and the Flask development server are intended for demonstration; production deployment, responsive device coverage and security auditing are outside the verified scope.
- Future work may include QR attendance, secure password recovery, event images, calendar integration, payment integration and production deployment.

## Change History and License

See [CHANGELOG.md](CHANGELOG.md) for the chronological implementation record, requirements and verification results. The original project README identifies the license as MIT; retain the original `LICENSE` file and applicable attribution for reused assets.
