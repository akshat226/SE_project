# EventSphere – Project Change Log

## Original System Baseline

- Total automated tests: 42
- Passed: 26
- Failed: 16
- Warnings: 180
- Initial pass rate: 61.90%
- Execution time: 11.22 seconds

The original project was backed up before starting the refactoring process.

## Change 001 – Centralized Role-Based Authorization

**Date:** 28 November 2026

**Requirement IDs:** F-01, NF-01, R-01

**Existing Problem:**
The existing system used hardcoded role names and separate authorization logic, making future role modifications difficult.

**Implementation:**
- Introduced centralized constants for Administrator, Organiser and User roles.
- Created a reusable role_required() decorator.
- Added dedicated authorization decorators for the three proposed roles.
- Added an active-account verification check.
- Retained temporary compatibility with existing roles.

**Files Modified:**
- app/constants.py (New)
- app/decorators.py (Modified)

**Refactoring Techniques:**
- Replace Magic Strings with Symbolic Constants
- Parameterize Function
- Remove Duplicate Code

**Benefits:**
Improved code readability, maintainability, reusability and authorization consistency.

**Testing Results:**
- Role decorator import: Successful
- Existing admin access test: Passed
- Regular user access restriction test: Passed
- Total tests executed: 2
- Passed: 2
- Failed: 0
- Warnings: 11
- Execution time: 0.92 seconds

**Status:** Implemented and verified for existing authorization tests. New role-specific permissions will be tested after completing role migration.




## Change 002 – Database Model Restructuring and Event Ownership

**Date:** 28 November 2026

**Requirement IDs:** F-01, F-02, F-13, NF-01, R-01

**Existing Problem:**
The existing event model stored the organiser's name as text without maintaining a relationship between the event and its owning user account.

**Implementation:**
- Integrated centralized role constants into the User model.
- Introduced reusable role identification methods.
- Added organiser_id as a foreign key in the Event model.
- Established a one-to-many relationship between users and their organised events.
- Introduced a reusable event ownership verification method.
- Added an index for organiser-specific event queries.
- Replaced the deprecated Query.get() method in the user loader.

**Files Modified:**
- app/models.py

**Refactoring Techniques:**
- Extract Method
- Replace Magic Strings with Symbolic Constants
- Replace Deprecated API

**Database Enhancement:**
Established a foreign key relationship between the User and Event models.

**Benefits:**
Improved database structure, maintainability and support for organiser-specific event management.

**Testing Results:**
- Model import verification: Successful
- Authentication tests: 7/7 passed
- Authorization tests: 2/2 passed
- Event management tests: 5/5 passed
- Total tests executed: 14
- Passed: 14
- Failed: 0
- Warnings: 46
- Combined execution time: 4.06 seconds

**Status:** Implemented and verified against selected existing regression tests. Event ownership enforcement and new role-specific tests are pending.

## Change 003 – Authentication Restructuring and Security Enhancement

**Date:** 28 November 2026

**Requirement IDs:** F-01, NF-01, NF-03, R-01

**Existing Problem:**
The authentication module used outdated role terminology, hardcoded role values and unrestricted login redirection.

**Implementation:**
- Introduced User and Organiser account types.
- Integrated centralized role constants.
- Updated organiser access request messages.
- Restricted public registration to permitted account types.
- Improved email validation using complete regex matching.
- Simplified mandatory field validation.
- Restricted post-login redirection to internal application paths.
- Extended reserved username validation.

**Files Modified:**
- app/routes/auth.py

**Refactoring Techniques:**
- Replace Magic Strings with Symbolic Constants
- Simplify Conditional Expressions

**Security Enhancement:**
Introduced internal URL validation to prevent open redirect vulnerabilities.

**Benefits:**
Improved authentication security, input validation, readability and role consistency.

**Testing Results:** Pending.

**Status:** Implementation provided; verification pending. Administrator approval functionality and frontend role terminology will be updated in the next step.


## Change 004 – Administrator and Organiser Approval System

**Date:** 28 November 2026

**Requirement IDs:** F-01, F-02, NF-01, R-01

**Existing Problem:**
The existing approval system used Developer and Admin roles, which did not clearly represent the responsibilities of event management users.

**Implementation:**
- Restricted Organiser approval and rejection operations to Administrators.
- Updated the approval process to assign the Organiser role.
- Introduced applicant eligibility verification.
- Modified the account creation script to create only an Administrator account.
- Updated the approval interface with appropriate role terminology.
- Removed unnecessary email exposure from the approval interface.
- Replaced deprecated database lookup and datetime methods.

**Files Modified:**
- app/routes/developer.py
- create_role_accounts.py
- app/templates/developer/admin_requests.html

**Benefits:**
Improved role clarity, access control, user privacy and code maintainability.

**Testing Results:** Pending.

**Status:** Implementation provided; verification pending. Internal legacy route names are temporarily retained for compatibility.


## Change 005 – Event Ownership and Organiser-Specific Event Management

**Date:** 28 November 2026

**Requirement IDs:** F-02, F-13, NF-01, NF-03, R-01

**Existing Problem:**
The existing system allowed privileged users to manage events without verifying event ownership. Organisers also lacked a separate interface for managing their own events.

**Implementation:**
- Restricted event management operations to Organisers.
- Automatically assigned event ownership during event creation.
- Introduced a reusable event ownership verification method.
- Restricted event editing, deletion and participant access to the respective event owner.
- Introduced a dedicated My Events route and interface.
- Prevented event capacity from being reduced below existing active registrations.
- Prevented deletion of events containing registration records.
- Improved past-event detection in the event details module.
- Replaced deprecated database lookup methods.
- Simplified exception handling.
- Improved notification handling for simultaneous event changes.

**Files Modified:**
- app/routes/events.py
- app/services/event_service.py
- app/templates/my_events.html (New)

**Refactoring Techniques:**
- Extract Method
- Consolidate Exception Handling
- Replace Deprecated API

**Benefits:**
Improved access control, data integrity, privacy, maintainability and organiser experience.

**Testing Results:** Pending.
 **Status:** Implemented and successfully verified through the updated authorization and event management tests documented in Change 006.

**Testing Results:**
- Event module import: Successful
- Total tests executed: 14
- Passed: 9
- Failed: 5
- Warnings: 35
- Execution time: 4.01 seconds

**Failure Analysis:**
All five failed tests returned HTTP 403 Forbidden because the existing test accounts use the legacy Admin role, whereas the updated event management routes require the Organiser role.

**Status:** Implementation completed. Legacy test fixtures require modification, and event ownership functionality requires further verification.

## Change 006 – Automated Test Restructuring and Security Test Expansion

**Date:** 28 November 2026

**Requirement IDs:** F-01, F-02, F-13, NF-01, TST-02, R-01

**Existing Problem:**
The existing automated tests used legacy Admin accounts and event fixtures without ownership information, resulting in authorization failures after role restructuring.

**Implementation:**
- Introduced Organiser and Administrator test fixtures.
- Extracted repeated test account creation logic into a reusable function.
- Assigned ownership to test events.
- Updated existing event management tests.
- Added cross-organiser access restriction tests.
- Added Administrator permission restriction tests.
- Added automatic event ownership verification.
- Added My Events isolation testing.
- Replaced deprecated database lookup methods in event tests.

**Files Modified:**
- tests/conftest.py
- tests/test_authorization.py
- tests/test_events.py

**Refactoring Techniques:**
- Extract Method
- Remove Duplicate Code
- Replace Magic Strings with Symbolic Constants
- Replace Deprecated API

**Test Coverage Expansion:**
- Authentication: 7 tests retained
- Authorization: Increased from 2 to 8 tests
- Event management: Increased from 5 to 6 tests
- Total selected tests: Increased from 14 to 21
- Additional tests: 7

**Benefits:**
Improved automated verification of role permissions, event ownership, privacy and event management functionality.

**Testing Results:**
- Authentication tests: 7/7 passed
- Authorization tests: 8/8 passed
- Event management tests: 6/6 passed
- Total tests executed: 21
- Passed: 21
- Failed: 0
- Warnings: 74
- Execution time: 7.23 seconds
- Pass rate: 100%

**Observation:**
The previous five authorization failures were resolved by restructuring the test fixtures according to the new role and event ownership requirements. All seven additional test cases passed successfully. The updated tests verified cross-organiser access restrictions, automatic ownership assignment and organiser-specific event isolation.

**Status:** Implemented and successfully verified against all 21 selected tests. Remaining legacy test modules will be updated during subsequent development phases.


## Change 007 – Registration Access Control and Security Enhancement

**Date:** 28 November 2026

**Requirement IDs:** F-01, F-02, F-11, NF-01, NF-03, TST-02, R-01

**Existing Problem:**
The registration module restricted only legacy privileged roles and did not explicitly enforce Normal User permissions across all registration routes. The existing implementation also had limitations in event timing validation, unauthorized cancellation handling and registration confirmation.

**Implementation:**
- Restricted registration, cancellation and personal registration history to active Normal Users.
- Introduced reusable service-level authorization verification.
- Improved past-event detection using both date and time.
- Added service-level mandatory participant field validation.
- Simplified participant detail assignment using a loop.
- Separated confirmation email failures from successful database transactions.
- Introduced HTTP 403 responses for unauthorized cancellation.
- Improved post-registration redirection to My Registrations.
- Removed unnecessary referrer-based redirection.
- Replaced deprecated database lookup and datetime methods within the registration module.
- Added five dedicated registration permission test cases.

**Files Modified:**
- app/routes/registrations.py
- app/services/registration_service.py
- tests/test_registration_permissions.py (New)

**Refactoring Techniques:**
- Extract Method
- Replace Magic Strings with Symbolic Constants
- Remove Duplicate Code
- Replace Deprecated API
- Simplify Conditional Logic

**Security Principles:**
- Role-Based Access Control (RBAC)
- Defence in Depth
- Principle of Least Privilege
- Resource Ownership-Based Authorization

**Benefits:**
- Improved registration security and authorization consistency.
- Prevented privileged accounts from accessing Normal User registration functionality.
- Protected users against unauthorized cancellation of their registrations.
- Improved data validation and error handling.
- Reduced code duplication and improved maintainability.
- Improved registration feedback and navigation.

**Testing Results:**
- Authentication tests: 7/7 passed
- Authorization tests: 8/8 passed
- Event management tests: 6/6 passed
- Registration permission tests: 5/5 passed
- Total tests executed: 26
- Passed: 26
- Failed: 0
- Pass rate: 100%

**Observation:**
All five newly introduced registration permission tests passed successfully. The tests verified restrictions on Administrator and Organiser accounts, Normal User access to registration functionality and prevention of unauthorized cancellation. All 21 previous regression tests also passed, confirming that the tested authentication, authorization and event management functionality remained unaffected.

**Remaining Limitations:**
- Complete registration functionality and service-level authorization testing remain pending.
- Detailed email and mobile number validation will be implemented in subsequent phases.
- Registration deadlines and digital event passes are yet to be introduced.
- Concurrent registration capacity enforcement requires further improvement.

**Status:** Registration access control implemented and all 26 selected automated tests passed successfully. Complete registration functionality testing remains pending.


## Change 008 – Organiser Approval Workflow Testing

**Date:** 28 November 2026

**Requirement IDs:** F-01, F-02, NF-01, TST-02

**Existing Problem:**
The newly implemented Administrator and Organiser approval workflow required dedicated automated testing to verify role promotion, request processing and authorization restrictions.

**Implementation:**
- Added dedicated automated tests for Organiser account registration.
- Verified prevention of direct Administrator account creation.
- Verified Administrator approval and rejection functionality.
- Verified automatic role promotion and request status updates.
- Tested unauthorized request processing restrictions.
- Verified prevention of repeated request processing.
- Tested inactive account promotion restrictions.
- Verified prevention of Administrator self-approval.
- Verified review timestamps and reviewer identification.

**Files Added:**
- tests/test_organiser_approval.py

**Testing Techniques:**
- Functional Testing
- Authorization Testing
- Negative Testing
- Database State Verification
- Regression Testing

**Security Principles:**
- Role-Based Access Control (RBAC)
- Principle of Least Privilege
- Prevention of Privilege Escalation

**Benefits:**
- Improved reliability of the Organiser approval workflow.
- Verified controlled account privilege management.
- Prevented unauthorized role promotion.
- Improved administrative accountability.
- Expanded automated security test coverage.

**Test Coverage Expansion:**
- Previous selected tests: 26
- Additional test cases: 10
- Updated selected tests: 36

**Testing Results:**
- Authentication tests: 7/7 passed
- Authorization tests: 8/8 passed
- Event management tests: 6/6 passed
- Registration permission tests: 5/5 passed
- Organiser approval tests: 10/10 passed
- Total tests executed: 36
- Passed: 36
- Failed: 0
- Pass rate: 100%

**Observation:**
All ten newly introduced Organiser approval tests passed successfully. The tests verified account registration, request approval and rejection, automatic role promotion and prevention of unauthorized administrative actions. All 26 previous regression tests also passed successfully.

**Remaining Limitations:**
Concurrent request processing and production CSRF protection require further verification.

**Status:** Implemented and successfully verified through all 36 selected automated tests.

## Change 009 – Role-Based Dashboard and Navigation Restructuring

**Date:** 28 November 2026

**Requirement IDs:** F-01, F-02, F-12, F-13, NF-01, R-01

**Existing Problem:**
The original dashboard displayed identical platform-wide statistics to all authenticated accounts. Navigation links and account registration options were also based on the legacy Admin and Developer role structure.

**Implementation:**
- Introduced role-specific dashboard statistics.
- Restricted platform-wide statistics to Administrator accounts.
- Restricted Organiser statistics to personally owned events.
- Restricted personal registration statistics to the respective Normal User.
- Excluded cancelled registrations from active registration counts.
- Improved upcoming event calculation using both date and time.
- Introduced role-specific dashboard quick actions.
- Replaced repeated dashboard HTML with data-driven Jinja template rendering.
- Introduced role-specific navigation links.
- Added account role identification to the navigation dropdown.
- Replaced legacy Admin registration with Organiser account registration.
- Updated account selection guidance to explain Administrator approval requirements.
- Replaced unnecessary innerHTML usage with textContent.
- Retained existing EventSphere styling and responsive layout classes.

**Files Modified:**
- app/routes/dashboard.py
- app/templates/dashboard.html
- app/templates/base.html
- app/templates/register.html

**Refactoring Techniques:**
- Remove Duplicate Code
- Data-Driven Template Rendering
- Simplify Conditional Logic
- Separation of Concerns
- Replace Magic Strings with Symbolic Constants

**Security Principles:**
- Role-Based Access Control
- Principle of Least Privilege
- Data Minimization
- Resource Ownership-Based Access

**Benefits:**
- Improved user experience through personalized dashboards.
- Reduced exposure of unnecessary platform information.
- Improved consistency between backend permissions and frontend navigation.
- Reduced repeated template code.
- Improved readability and maintainability.
- Clearer account registration and approval process.

**Testing Results:**
- Authentication tests: 7/7 passed
- Authorization tests: 8/8 passed
- Event management tests: 6/6 passed
- Registration permission tests: 5/5 passed
- Organiser approval tests: 10/10 passed
- Total tests executed: 36
- Passed: 36
- Failed: 0
- Pass rate: 100%

**Observation:**
All 36 existing regression tests passed successfully after restructuring the dashboard, navigation and account registration interface. No regressions were detected in the previously tested functionality.

**Remaining Limitations:**
- Dedicated dashboard and navigation tests are pending.
- Legacy role references in other templates and modules require further review.
- Administrator account management and event oversight functionality are yet to be implemented.
- Browser-based visual verification is pending.

**Status:** Implemented and selected regression tests passed successfully. Dedicated dashboard and navigation verification remains pending.


## Change 010 – Role-Based Dashboard and Navigation Testing

**Date:** 28 November 2026

**Requirement IDs:** F-01, F-02, F-12, F-13, NF-01, TST-02

**Existing Problem:**
The newly introduced role-specific dashboards and navigation required dedicated automated testing to verify correct information display, resource ownership restrictions and consistency with backend authorization.

**Implementation:**
- Added dedicated Administrator, Organiser and Normal User dashboard tests.
- Verified role-specific dashboard content and quick actions.
- Verified permitted and restricted navigation links for all three roles.
- Verified that Organiser statistics exclude events and registrations belonging to other Organisers.
- Verified that cancelled registrations are excluded from active registration statistics.
- Verified the Administrator's pending Organiser request count.
- Verified prevention of unauthenticated dashboard access.
- Verified that public registration offers only User and Organiser account types.

**Files Added:**
- tests/test_dashboard.py

**Testing Techniques:**
- Functional Testing
- Authorization Testing
- Negative Testing
- Data Isolation Testing
- Template Rendering Testing
- Regression Testing

**Security Principles:**
- Role-Based Access Control (RBAC)
- Principle of Least Privilege
- Data Minimization
- Resource Ownership-Based Access

**Benefits:**
- Improved reliability of role-specific dashboards.
- Verified appropriate information visibility for each account type.
- Verified consistency between frontend navigation and backend permissions.
- Improved confidence in dashboard statistics.
- Expanded automated test coverage.

**Test Coverage Expansion:**
- Previous selected tests: 36
- Additional test cases: 11
- Updated selected tests: 47

**Testing Results:**
- Authentication tests: 7/7 passed
- Authorization tests: 8/8 passed
- Event management tests: 6/6 passed
- Registration permission tests: 5/5 passed
- Organiser approval tests: 10/10 passed
- Dashboard and navigation tests: 11/11 passed
- Total tests executed: 47
- Passed: 47
- Failed: 0
- Pass rate: 100%

**Observation:**
All eleven newly introduced dashboard and navigation tests passed successfully. The tests verified role-specific content, navigation restrictions, Organiser data isolation, registration statistics and permitted account selection. All 36 previous regression tests also passed successfully.

**Remaining Limitations:**
Browser-based visual testing, responsive layout verification and complete project regression testing remain pending.

**Status:** Implemented and successfully verified through all 47 selected automated tests.


## Change 011 — Removal of Legacy Role Dependencies

**Date:** 28 November 2026

**Requirements:** F-01, F-02, NF-01, TST-02, R-01

### Existing Problem
Several templates and scripts continued to use the original Admin and Developer roles, resulting in incorrect visibility of event management and registration options.

### Implementation
- Removed obsolete authorization decorators.
- Removed legacy Admin registration compatibility.
- Retired the Developer account promotion script.
- Introduced ownership-based event management buttons.
- Restricted registration options to normal Users.
- Improved the unauthorized access message.
- Corrected the event details template regression.
- Added eight dedicated interface and legacy role rejection tests.

### Files Modified
- app/decorators.py
- app/routes/auth.py
- make_developer.py
- app/templates/events.html
- app/templates/event_details.html
- app/templates/403.html
- tests/test_event_interface.py (New)

### Refactoring Techniques
- Remove Dead Code
- Simplify Conditional Expressions
- Remove Obsolete Dependencies

### Testing Results
- Previous verified tests: 47
- New tests: 8
- Total tests executed: 55
- Passed: 55
- Failed: 0
- Pass percentage: 100%

### Observation
An initial regression caused the event update success message to disappear due to incomplete template replacement. The complete template was restored and all 55 selected tests passed successfully.

### Status
Implemented and verified through selected regression tests. Full-suite testing and manual browser verification remain pending.

## Change 012 – Event Scheduling and Validation

**Date:** 28 November 2026

**Requirement IDs:** F-03–F-07, F-14, NF-03, R-01

**Existing Problem:**
Events lacked structured categories, end times, registration deadlines and fees.

**Implementation:**
Added predefined categories, end date/time, deadline and decimal fee; validated schedules and overlapping bookings at the same venue; shared event form fields; added category filtering and guarded local SQLite reset; replaced deprecated timestamp generation.

**Files Modified:**
- app/models.py
- app/services/event_service.py
- app/routes/events.py
- app/templates/create_event.html
- app/templates/edit_event.html
- app/templates/event_form_fields.html
- app/templates/events.html
- create_db.py

**Testing Results / Observation:**
Application import succeeded; venue conflict and paid event display verified in browser.

**Status:** Implemented; see verification evidence above and final regression results.


## Change 013 – Registration Improvements and Digital Pass

**Date:** 28 November 2026

**Requirement IDs:** F-08–F-11, NF-01, NF-03

**Existing Problem:**
Registration lacked sufficient feedback and structured participant inputs.

**Implementation:**
Added event information, name/email prefill, department/class dropdowns, participant validation, deadline enforcement and owner-only printable passes; redirected successful registration to the pass; updated fixtures.

**Files Modified:**
- app/routes/registrations.py
- app/templates/register_event.html
- app/templates/my_registrations.html
- tests/test_events.py
- tests/conftest.py
- app/services/registration_service.py
- app/templates/event_pass.html

**Testing Results / Observation:**
Digital pass ES-1 and print preview observed; payment is not verified by the application.

**Status:** Implemented; see verification evidence above and final regression results.


## Change 014 – Administrator Oversight

**Date:** 28 November 2026

**Requirement IDs:** F-02, F-12, NF-01, NF-02

**Existing Problem:**
Administrators needed platform supervision without access to unnecessary participant information.

**Implementation:**
Added account suspension/restoration and event registration totals; restricted oversight to Administrators; improved event title contrast and pass navigation; added oversight tests.

**Files Modified:**
- app/routes/developer.py
- app/templates/developer/admin_requests.html
- app/templates/developer/oversight.html
- app/templates/event_details.html
- app/models.py
- tests/test_oversight.py

**Testing Results / Observation:**
Oversight page observed with one Organiser, one User and 1/100 registrations. Suspension/restoration were guided but not individually evidenced.

**Status:** Implemented; see verification evidence above and final regression results.


## Change 015 – Final Test Suite Modernization

**Date:** 28 November 2026

**Requirement IDs:** TST-02, R-01

**Existing Problem:**
Legacy tests used obsolete roles, incomplete registration data and old UI assumptions; a CRUD script could drop the configured database.

**Implementation:**
Updated service, frontend, participant and email tests; introduced reusable test helpers and registration flow tests; isolated automated tests using pytest configuration; replaced unsafe legacy scripts.

**Files Modified:**
- pytest.ini
- scripts/test_crud.py
- scripts/manual_email_test.py
- tests/helpers.py
- tests/test_services.py
- tests/test_frontend.py
- tests/__init__.py
- tests/test_emails.py
- tests/test_participants.py
- tests/test_registration_flow.py

**Testing Results / Observation:**
Full configured suite: 102 passed, 0 failed, reported by user. Email tests use mocks, not live SMTP.

**Status:** Implemented; see verification evidence above and final regression results.


## Change 016 – Local Database Setup and Browser Verification

**Date:** 28 November 2026

**Requirement IDs:** F-01–F-14, NF-01–NF-03

**Existing Problem:**
Updated models required a fresh local demonstration database and end-to-end verification.

**Implementation:**
Reset local SQLite database with confirmation; created Administrator account; launched application; guided role approval, event creation, conflict detection, registration, pass printing, oversight, security and cancellation workflows.

**Files Modified:**
- No source changes; local database and demonstration data initialized.

**Testing Results / Observation:**
Database setup and approval confirmed by user; screenshots show Administrator dashboard, event details, pass print preview and oversight. Venue conflict confirmed. Free event creation and individual suspension/cancellation/re-registration outcomes were not separately confirmed.

**Status:** Implemented; see verification evidence above and final regression results.


## Change 017 – Retro UI Enhancement and Final Polishing

**Date:** 28 November 2026

**Requirement IDs:** F-03, F-14, NF-02, R-01

**Existing Problem:**
Existing UI had contrast, filter layout and print presentation issues.

**Implementation:**
Adapted CSS and pixel-art SVG from supplied reference project; added category tiles and counts, selected-category styling, retro typography and three categories (Webinar, Hackathon, Meetup); improved dashboard contrast, oversight shortcut and print layout while retaining role checks and category query parameter.

**Files Modified:**
- app/templates/events.html
- app/routes/events.py
- app/services/event_service.py
- app/templates/dashboard.html
- app/templates/base.html
- app/templates/event_pass.html
- app/static/css/styles.css
- app/static/img/pixel-hero.svg

**Testing Results / Observation:**
Final regression: 102 passed, 0 failed. Updated UI verified by user.

**Status:** Implemented; see verification evidence above and final regression results.


## Change 018 – Final Documentation and Project Closure

**Date:** 28 November 2026

**Requirement IDs:** R-01, TST-02

**Existing Problem:**
Original README described obsolete roles, database setup and unsupported coverage claims.

**Implementation:**
Preserved historical Changes 001–011; appended remaining implementation and verification records; updated setup, architecture, permissions, features, test results and limitations.

**Files Modified:**
- README.md
- CHANGELOG.md

**Testing Results / Observation:**
Documentation reviewed against existing changelog, README, change packages and reported results. No application code changed.

**Status:** Documentation completed.

## Final Verification Summary

| Metric | Original | Final |
|---|---:|---:|
| Tests executed | 42 | 102 |
| Passed | 26 | 102 |
| Failed | 16 | 0 |
| Pass rate | 61.90% | 100% |

The configured suite grew by 60 tests; the pass rate improved by 38.10 percentage points. These are different versions of the test suite, not a code coverage comparison. Final runtime, warning count and coverage were not measured here. Historical pending statuses above describe their respective implementation stages, not the final regression status. Live SMTP, payment processing, production deployment and concurrent booking guarantees are not verified.
