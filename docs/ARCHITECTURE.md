# Automation Studio: technical architecture

| | |
|---|---|
| Describes | Commit `d7f6b5f` (13 November 2026), branch `main` |
| Updated | 30 November 2026 |
| Replaces | [Automation_Studio_Technical_Description.pdf](Automation_Studio_Technical_Description.pdf) (25 September 2026, version 0.1.0). Section 14 lists what changed. |
| Audience | Developers and maintainers. For using the studio, see the [README](../README.md). |

## Contents

1. [Overview](#1-overview)
2. [Components](#2-components)
3. [Runtime model](#3-runtime-model)
4. [Main flows](#4-main-flows)
5. [Replay engine](#5-replay-engine)
6. [Test data](#6-test-data)
7. [Data and storage](#7-data-and-storage)
8. [Security and access](#8-security-and-access)
9. [HTTP interface](#9-http-interface)
10. [Configuration](#10-configuration)
11. [Deployment](#11-deployment)
12. [Diagnostics](#12-diagnostics)
13. [Tests and known limits](#13-tests-and-known-limits)
14. [Changes since the September document](#14-changes-since-the-september-document)

## 1. Overview

Automation Studio records a person performing a test once in a real browser, then replays it
automatically. A run produces a log line per action, a screenshot per step and a copy of the Excel
test script with the results filled in.

It is one Python process (FastAPI on Uvicorn) that serves the dashboard and the API, and drives
Chromium through Playwright. There is no database, message queue or separate worker service: state is
kept in files under `data/`, and sessions in progress are kept in memory.

### Architecture diagram

```mermaid
flowchart TB
    user["User's browser<br/>dashboard + live view"]
    caddy["Caddy (optional)<br/>HTTPS, certificate"]

    subgraph container["Studio container"]
        subgraph server["FastAPI + Uvicorn, one process, port 8010"]
            guard["Sign-in and access checks<br/>auth, users, audit"]
            api["REST API and dashboard files<br/>main"]
            sse["Live log, SSE<br/>events"]
            relay["Live view relay, WebSocket<br/>main /vnc/websockify"]
            manager["Session manager<br/>events"]
        end
        subgraph workers["Worker threads, one per session"]
            signin["Sign-in<br/>recorder"]
            record["Recorder<br/>recorder + recorder.js"]
            replay["Replayer<br/>replayer + actions"]
        end
        chromium["Chromium via Playwright<br/>one profile per user and site"]
        screens["Virtual screens<br/>Xvfb + x11vnc, one per shown browser"]
        data[("data/<br/>suites, recordings, runs,<br/>profiles, users, logs")]
    end

    target["Application under test<br/>Oracle Fusion, Outlook, ..."]

    user -->|"HTTPS"| caddy
    caddy -->|"HTTP :8010"| guard
    guard --> api
    guard --> sse
    guard --> relay
    api --> manager
    manager --> signin
    manager --> record
    manager --> replay
    signin --> chromium
    record --> chromium
    replay --> chromium
    workers -.->|"events"| sse
    chromium -->|"draws on"| screens
    relay <-->|"VNC"| screens
    chromium -->|"HTTPS"| target
    api --> data
    workers --> data
```

Without Docker (development) there are no virtual screens or relay: Chromium opens as a normal window.
With `start_container.bat` there is no Caddy: the dashboard is on `http://localhost:8010` only.

### Technology

| Layer | Choice |
|---|---|
| Server | Python 3.12, FastAPI 0.159.1, Uvicorn 0.54.0 |
| Browser automation | Playwright 1.64.0 (sync API), Chromium |
| Excel | openpyxl 3.1.5 |
| Dashboard | Plain HTML, CSS and JavaScript; no framework and no build step |
| Live view | Xvfb, x11vnc, noVNC page, WebSocket relay in the studio |
| HTTPS | Caddy 2.8.4 |
| Packaging | Docker image on `python:3.12-slim-bookworm`, Docker Compose |

Versions are pinned in [requirements.txt](../requirements.txt) and
[docker-compose.yml](../docker-compose.yml).

## 2. Components

| Component | File | Responsibility |
|---|---|---|
| Entry point | [run.py](../run.py) | Starts Uvicorn; reads proxy headers from trusted proxies; sets the Proactor event loop on Windows |
| API | [app/main.py](../app/main.py) | REST endpoints, middleware (sign-in, security headers, caching, error logging), access checks, live view relay |
| Settings | [app/config.py](../app/config.py) | All environment variables and paths |
| Sessions and events | [app/events.py](../app/events.py) | `SessionManager` (who may start what, screens, threads) and `EventLog` (event list and SSE stream) |
| Recorder | [app/recorder.py](../app/recorder.py) | Recording and sign-in sessions; builds steps and test data for recordings without Excel; reviews a recording for problems |
| In-page recorder | [app/recorder.js](../app/recorder.js) | Injected into every page: step toolbar (shadow DOM), event capture, locator candidates |
| Replayer | [app/replayer.py](../app/replayer.py) | Runs a recording: finds elements, waits for the application, acts, checks, explains failures |
| Action helpers | [app/actions.py](../app/actions.py) | Tokens, parameters, following changed test data, readable action text |
| Results view | [app/results.py](../app/results.py) | Run status as displayed, recent results, what the run form starts from |
| Browser launcher | [app/browser.py](../app/browser.py) | Persistent Chromium profile per user and site, sign-in marker |
| Excel | [app/excel_io.py](../app/excel_io.py) | Reads test scripts, writes scripts for recorded tests, writes results into a copy |
| Storage | [app/storage.py](../app/storage.py) | IDs, atomic JSON files, paths of suites, recordings and runs |
| Users | [app/users.py](../app/users.py) | Local users and password hashes; command line `python -m app.users` |
| Sign-in | [app/auth.py](../app/auth.py) | Signed cookie, revocation, lockout after wrong passwords |
| Audit | [app/audit.py](../app/audit.py) | Append-only record of who did what |
| Diagnostics | [app/diagnostics.py](../app/diagnostics.py) | Application log, failure capture, Playwright traces, masking, issue log ZIP |
| Data repair | [app/relink.py](../app/relink.py) | One-off command that re-links test data of recordings saved before 12 November 2026 |
| Dashboard | [app/static/](../app/static/) | `index.html`, `app.js`, `styles.css`, and the sign-in page |
| Container | [Dockerfile](../Dockerfile), [docker/entrypoint.sh](../docker/entrypoint.sh) | Image; starts the virtual screens and VNC servers, drops root, starts the studio |
| Deployment | [docker-compose.yml](../docker-compose.yml), [deploy/Caddyfile](../deploy/Caddyfile) | Server deployment with optional HTTPS |
| PC launcher | [start_container.bat](../start_container.bat) | One-click start on a Windows PC with Docker Desktop |

## 3. Runtime model

### Processes and threads

Uvicorn runs a single worker process. Run only one: sessions, event logs and lockout counters are in
its memory.

Each sign-in, recording or run is a **session** on its own daemon thread, using Playwright's sync API
and its own Chromium. The thread writes events to its session's `EventLog`; the API streams that log to
the dashboard.

### Rules for starting a session

`SessionManager.start` checks these under a lock and answers HTTP 409 with a readable reason when one
does not hold:

| Rule | Reason |
|---|---|
| One session per user at a time | A user's profile for a site cannot be opened by Chromium twice |
| A test case being recorded cannot be run or recorded by anyone else, nor recorded while it runs | The recording is what a run replays |
| At most `STUDIO_MAX_SESSIONS` browsers at once (default 6) | Server load, about 0.5 GB of RAM each |
| In the container, each shown browser needs a free virtual screen (`STUDIO_SCREENS`, default 4) | Users must never see or click in each other's browser. A hidden run needs no screen |

### Virtual screens

`docker/entrypoint.sh` starts `STUDIO_SCREENS` screens: X displays `:99`, `:100`, ... each with an
x11vnc server on port 5900, 5901, ... listening inside the container only. `config.py` numbers them the
same way. The session manager gives each shown browser the first free screen.

## 4. Main flows

### Sign in to the application under test

1. `POST .../signin` opens Chromium on the test's start URL, with the user's profile for that site.
2. The user signs in by hand, MFA included, and clicks **Save sign-in** on the toolbar.
3. Closing the browser writes cookies and storage into the profile. The marker file `.studio-signin`
   holds the time. The studio records nothing the user types here.

Later recordings and runs by the same user use the same profile, so they start signed in.

### Record

1. `POST .../record` opens Chromium with `recorder.js` added to every page, frame and tab.
2. The script captures the user's actions in the capture phase and sends each to Python through the
   exposed functions `__recAction`, `__recNext`, `__recFinish`, `__recState` and `__recName`.
3. Python stores actions under the current step and marks clicks that load a page (`navigates`), and
   the tab or iframe an action happened in.
4. On finish, typed values are linked to test data (section 6), the recording is reviewed for problems
   such as empty steps or no checks, and saved. A session that recorded nothing beyond the start page
   does not overwrite an existing recording.

There are two modes:

| Mode | Steps come from | On save |
|---|---|---|
| Excel test case | The uploaded workbook | Typed values that match the Excel data become `${Key}` |
| Recorded without Excel | **Next step** on the toolbar | Steps, test data and an Excel script are generated from the recording |

Recorded action types: `goto`, `click`, `dblclick`, `fill`, `press`, `select`, `upload`, `scroll` and
`expect_text` (a check).

### Run

1. `POST .../run` takes `headed`, `slow_mo` (0 to 2000 ms) and changed test data.
2. Test data is the test case's values, then the changed values, with tokens filled in.
3. The replayer opens the user's profile and plays each step. After each step it takes a screenshot and
   saves `run.json`.
4. When a step fails or the user stops the run, the remaining steps are marked skipped.
5. At the end it writes `results.xlsx` and the final `run.json`, including every event.

### Live log

`EventLog` numbers its events. `GET /api/sessions/{id}/events` streams them as Server-Sent Events,
checking for new ones every 0.2 seconds with a keep-alive every 15 seconds. A reconnecting browser sends
`Last-Event-ID` and continues from there. The stream sends `end` when the session is over.

The dashboard also asks `/api/status` every 4 seconds for what other users are doing.

### Live view

The dashboard shows noVNC's page from `/vnc/` in a frame. Its WebSocket `/vnc/websockify` is relayed by
the studio to the VNC server of the signed-in user's **own** session. The relay closes when that session
ends, because the screen then goes to the next session.

## 5. Replay engine

Most of the engine's size is about applications that are slow, redraw themselves or behave differently
from one run to the next, Oracle Fusion above all.

### Finding an element

`recorder.js` stores several locator candidates per element, most stable first. At run time
`_candidates` cleans them and adds fallbacks, and `_resolve` tries them repeatedly until one matches.

| Order | Candidate | Accepted |
|---|---|---|
| 1 | Test ID | At once |
| 2 | Label and placeholder (fields), or role and name (controls) | At once |
| 3 | Visible text | At once |
| 4 | CSS by `aria-label`, `title` or icon text, then CSS path | After 5 s |
| 5 | Element containing this run's changed value | After 5 s |
| 6 | Role and name under `aria-hidden` | At once |
| 7 | `[aria-label]` of any tag | After 5 s |

- The first candidate that matches exactly one visible element wins. Hidden elements do not count,
  except for file inputs.
- A name shared by several elements is resolved by its recorded position when the same number of
  matches is there again.
- A CSS path by position (`nth-of-type`) is only accepted when the element there shows the recorded
  name, or this run's value.
- CSS paths through generated ids (an id with a digit) are dropped.
- An element that is present but hidden gets its visible ancestor hovered once, as for hover menus.
- The wait limit is `STUDIO_ACTION_TIMEOUT_MS` (45 s by default).

### Waiting for the application

After an action the replayer waits until requests are answered (0.5 s quiet), the DOM is still (400 ms)
and the Oracle ADF and Oracle JET busy flags are clear, up to 30 s. All long waits are multiplied by
`STUDIO_SLOW_FACTOR`.

### Coping with the application

| Situation | Behaviour |
|---|---|
| The previous action had no effect (target still missing after 12 s, application idle) | Typing, Enter or scrolling is repeated once. Other clicks are never repeated |
| Background job | A recorded click on Refresh is repeated every 5 s for up to 3 minutes |
| ADF field checked only when focus leaves it | The field is left, and the check awaited, before the next action |
| ADF dropdown that ignores a choice until it is pointed at | The dropdown is hovered and focused first, and the choice verified afterwards |
| Typed text lost in a redraw | Typed again |
| A later action resets an earlier list choice | Reported at that point, and quoted as the likely cause if the run fails |
| Element covered by part of itself | Clicked at its position |
| Element covered by an open list or popup | Escape is pressed; if the popup stays, the step fails |
| Dialog the recording does not deal with | The step stops and quotes the dialog. It is never answered |
| Oracle error with a code that the recording did not meet | The step fails, even if later clicks worked |
| Record number Oracle gives anew each run | The new number is used if it is the only one listed; with several, none is clicked |
| Click on a hidden control the run does not need (end of a scroll strip) | Skipped |
| Recorded tab that never opens | The newest open tab is used |

### Run status

A run is `passed`, `failed` or `stopped` (`running` meanwhile). A failed run whose cause is used-up test
data, such as a duplicate number or a search that finds nothing, also gets `needs_data` and is displayed
as **needs new test data**, apart from other failures.

## 6. Test data

| Mechanism | How it works |
|---|---|
| Tokens | `{now}`, `{date}`, `{time}` and `{stamp}` are filled in at the start of each recording and run |
| Parameters | A typed value, list choice or check that matches test data is stored as `${Key}`. A value under 4 characters links only to a key named after its own field |
| Same value in several fields | The key named after the field wins |
| Changed data in later clicks | If a run changes a typed value, clicks on elements showing the recorded value look for the new one (`data_changes`, `follow_data`) |
| Clicked text as test data | A user can make part of a clicked text test data, such as an invoice number in a worklist link (`text-params` endpoints) |
| Run form defaults | Each value as the newest passing run had it, as typed with tokens kept. Values already used by the recording or a passing run are marked |

Excel scripts have one sheet per test case, a header row with `Test Step ID`, and `Key: value` lines in
*Test Data*. A `URL` line in the test data says which application to open.

## 7. Data and storage

All state is files in `data/` (not in Git). Storage, users and revoked sessions are written to a
temporary file first and then renamed over the old one.

```
data/
|-- suites/<suite-id>/
|   |-- suite.json                    test cases, steps, test data, owner (created_by)
|   |-- workbook.xlsx                 uploaded script, or the one generated from a recording
|   `-- recordings/<case-id>.json     recorded actions per step
|-- runs/<run-id>/
|   |-- run.json                      status, steps, test data (passwords masked), all events
|   |-- results.xlsx                  copy of the workbook with results
|   |-- screenshots/NN_<step>.png
|   |-- failure/NN_<step>.html        page when a step failed or was stopped
|   |-- browser_log.json              console, script and network errors
|   `-- trace.zip                     Playwright trace (see STUDIO_TRACE)
|-- profiles/
|   |-- users/<user>/<host>/          Chromium profile per user and site, with .studio-signin
|   `-- <host>/                       the same, without the studio sign-in
|-- uploads/                          files that recorded uploads attach
|-- backups/                          copies made before data repairs
|-- logs/
|   |-- app.log                       studio log (rotates at 2 MB, 3 older files kept)
|   |-- audit.jsonl                   who did what
|   `-- sessions/*.json               log of every sign-in, recording and run
|-- users.json                        usernames, roles, salted password hashes
|-- secret_key                        signs the cookie when STUDIO_SECRET_KEY is empty
|-- revoked_sessions.json             signed-out sessions until they would have expired
`-- initial_passwords.txt             first start only; hand out, then delete
```

An uploaded workbook is one **suite**, and each sheet one **test case**. A test recorded without Excel is
a suite with one test case. Deleting a test case deletes its recording and runs; its session logs stay.

A recorded action:

```json
{
  "type": "fill",
  "target": "field \"Supplier\"",
  "value": "${Supplier}",
  "param": "Supplier",
  "recorded_value": "Example Supplier Ltd",
  "recorded_at": 1793000000.0,
  "frame": {"name": "main", "url": "https://example.com/page", "index": 0},
  "tab": 1,
  "locators": [
    {"kind": "label", "value": "Supplier", "count": 2, "index": 0},
    {"kind": "css", "value": "input[aria-label=\"Supplier\"]"}
  ]
}
```

`tab` and `frame` appear only for actions outside the main page of the first tab. `count` and `index`
appear only when several elements share the name. Others that can appear: `masked`, `navigates`, `key`,
`global`, `pos`, `x`, `y`, `page`, `files`, `text`, `url`, `text_params`.

## 8. Security and access

Users are local to the studio, by choice: the aim is to trace changes to a person, so there is no single
sign-on.

| Area | Implementation |
|---|---|
| Passwords | PBKDF2-HMAC-SHA256, 200,000 iterations, salt per user |
| Session cookie | `studio_session`: username, expiry, session id and HMAC-SHA256 signature. HttpOnly, SameSite=Lax, Secure on HTTPS. Lasts 12 hours by default |
| Ending sessions | Changing a password or removing a user ends that user's sessions; signing out revokes the cookie on the server |
| Lockout | 5 wrong passwords within 15 minutes lock the username (in memory) |
| Access | Every user and test case belongs to a compartment (SCM, HCM; `STUDIO_COMPARTMENTS`). A user sees and acts on their own test cases, runs, sessions, activity and issue logs. An admin sees and acts on everyone's in their compartment and nothing of another. A superadmin sees every compartment. Someone else's item answers 404 |
| Public paths | `/login`, `/api/login`, `/api/logout`, `/api/health` and `/static/` |
| Cross-site requests | Changing requests and the live view WebSocket are refused when `Origin` is another site |
| Headers | Content Security Policy (except noVNC's page), `nosniff`, `SAMEORIGIN`, `same-origin` referrer, `no-store` on signed-in content |
| File access | IDs are checked before they become paths. From `data/runs/` only files inside that run's folder are served, and never `run.json` |
| Uploads | `.xlsx` only, up to `STUDIO_MAX_UPLOAD_MB` |
| Container | Studio and browsers run as the unprivileged user `studio`. VNC listens inside the container only |
| API schema | `/docs` and `/openapi.json` are switched off |

**Audit log.** `data/logs/audit.jsonl` is only appended to. A new endpoint that changes something should
call `audit.record(...)` and stamp the user. Actions recorded: `login`, `login_failed`, `login_locked`,
`logout`, `upload`, `create_test`, `delete_case`, `signin_start`, `record_start`, `run_start`, `stop`,
`add_test_data`, `remove_test_data`, `relink_test_data`, `export_issue_log`. A run's changed test data is
recorded by name only; `add_test_data` includes the value.

**Sensitive files.** `data/` holds browser sign-in cookies, password hashes and the cookie key. A password
typed while recording, and not linked to test data, is stored as typed in the recording file. It is masked
in the API and in exports.

## 9. HTTP interface

| Method | Path | Purpose |
|---|---|---|
| GET | `/`, `/login` | Dashboard and sign-in page |
| POST | `/api/login`, `/api/logout` | Sign in and out |
| GET | `/api/me` | Current user, role (user, admin, superadmin), compartment and the compartments they can work in |
| GET | `/api/health` | Health check, no sign-in needed |
| GET | `/api/config` | Live view URL and container flag |
| GET | `/api/status` | Own session in progress, and what others are doing |
| GET | `/api/sample` | Sample workbook |
| GET | `/api/cases` | Visible test cases with their recent results |
| POST | `/api/suites` | Upload a workbook |
| POST | `/api/freeform` | Create a test without Excel |
| GET | `/api/suites/{suite}/workbook` | Download the test script |
| GET, DELETE | `/api/suites/{suite}/cases/{case}` | Test case details; delete it |
| POST | `/api/suites/{suite}/cases/{case}/signin` | Start a sign-in session |
| POST | `/api/suites/{suite}/cases/{case}/record` | Start a recording |
| POST | `/api/suites/{suite}/cases/{case}/run` | Start a run (`headed`, `slow_mo`, `data`) |
| POST, DELETE | `/api/suites/{suite}/cases/{case}/text-params` | Make clicked text test data; undo it |
| POST | `/api/sessions/{id}/stop` | Stop a session |
| GET | `/api/sessions/{id}/events` | Live log (SSE) |
| GET | `/api/runs/{run}` | Run record |
| GET | `/api/runs/{run}/results` | Results workbook |
| GET | `/api/runs/{run}/issue-log` | Issue log of one run (ZIP) |
| GET | `/api/issue-log` | Issue log of every run that did not pass (`include_passed` adds the rest) |
| GET | `/artifacts/runs/{run}/{path}` | Run files such as screenshots |
| GET | `/api/audit` | Activity: own entries; an admin's compartment's; everyone's for a superadmin |
| GET | `/api/admin/overview` | Admins: every test, user and session in progress of their compartment (a superadmin: all) |
| POST | `/api/client-errors` | Dashboard script errors, written to `app.log` |
| WebSocket | `/vnc/websockify` | Live view of the user's own session |
| GET | `/vnc/` | noVNC's page files |

Common errors: 401 not signed in, 403 cross-site request or not an admin, 404 not found or not yours,
409 session rule or test case busy, 413 upload too large, 429 locked out.

Live log events: `signin_started`, `signin_saved`, `recording_started`, `recorded`, `step_change`,
`step_named`, `recording_saved`, `run_start`, `step_start`, `action`, `step_end`, `step_skipped`,
`run_end`, `info`, `warning`, `error`, `session_end`.

## 10. Configuration

Settings are environment variables. Copy [.env.example](../.env.example) to `.env` for Docker Compose.

| Variable | Default | Purpose |
|---|---|---|
| `STUDIO_HOST` | `127.0.0.1` (`0.0.0.0` in the image) | Address to listen on |
| `STUDIO_PORT` | `8010` | Port |
| `STUDIO_DATA_DIR` | `data/` in the project | Data folder |
| `STUDIO_LOGIN` | `on` | `off` is accepted only on 127.0.0.1, for the tests |
| `STUDIO_SECRET_KEY` | empty | Signs the cookie; generated into `data/secret_key` when empty |
| `STUDIO_SESSION_HOURS` | `12` | How long a sign-in lasts |
| `STUDIO_TRUSTED_PROXIES` | `127.0.0.1` (`*` in Compose) | Proxies whose forwarded headers are believed |
| `STUDIO_MAX_UPLOAD_MB` | `20` | Largest workbook |
| `STUDIO_MAX_SESSIONS` | `6` | Browsers at once, shown or hidden |
| `STUDIO_SCREENS` | `4` in the container | Shown browsers at once |
| `STUDIO_SCREEN` | `1600x900` | Size of a virtual screen |
| `STUDIO_ACTION_TIMEOUT_MS` | `45000` | Wait limit for an element or a check |
| `STUDIO_SLOW_FACTOR` | `1` | Multiplies the long replay waits |
| `STUDIO_TRACE` | `failures` | `failures`, `always` or `off` |
| `STUDIO_DEVICE_NAME`, `STUDIO_OS_USER` | host name and OS user | Label exported issue logs |
| `STUDIO_VERSION` | empty | Version shown when the Git commit cannot be read |
| `STUDIO_IN_CONTAINER`, `STUDIO_LIVE_VIEW_URL` | set in the image | Container mode and the live view address |
| `STUDIO_NOVNC_DIR`, `STUDIO_VNC_PORT` | `/usr/share/novnc`, `5900` | noVNC files, first VNC port |
| `TZ` | `UTC` in Compose | Time zone of times and `{now}` |

Docker Compose only: `STUDIO_DOMAIN`, `STUDIO_HTTPS_PORT` (default 443) and `STUDIO_PUBLISH` (default
`127.0.0.1:8010`).

## 11. Deployment

| Mode | Start with | Access | Code |
|---|---|---|---|
| Server, several users | `docker compose --profile https up -d --build` | HTTPS through Caddy; studio port on 127.0.0.1 only | In the image; only `data/` mounted |
| One PC | `start_container.bat` | `http://localhost:8010` | Project folder mounted over `/app` |
| Development | `python run.py` | `http://localhost:8010`, browser as a window | Local |

| Port | Where | Use |
|---|---|---|
| 80 | Server | Certificate check, redirect to HTTPS |
| 443 or `STUDIO_HTTPS_PORT` | Server | Dashboard, API and live view over HTTPS |
| 8010 | 127.0.0.1 | Studio |
| 5900 and up | Inside the container | VNC, never published |

- The container starts as root only to make `data/` writable, then runs as user `studio` (uid 1000).
- Shared memory is 2 GB in Compose and 1 GB with `start_container.bat`.
- The image health check calls `/api/health` every 15 seconds.
- A restart ends any session in progress, so update when nothing is running.
- Back up `data/`.

Setup steps are in the [README](../README.md#deploy-for-several-users).

## 12. Diagnostics

| Source | Content |
|---|---|
| `data/logs/app.log` | Starts, sessions, crashes, server errors, dashboard errors, audit entries |
| `data/logs/sessions/` | Every session with its events, environment and traceback if it crashed |
| Run folder | Events, screenshots, page HTML on failure, browser errors, trace |
| Issue log ZIP | The above for selected runs, with `issues.xlsx` as a summary. `app.log` is included for superadmins only (it covers every compartment) |

Passwords are masked in JSON and text: test data whose key contains "pass", and values typed into password
fields. A trace is dropped and paused while a password is being typed, and any remaining copy of a masked
value in the saved trace is replaced with `******`. Screenshots, page HTML and `results.xlsx` show the
application as it was.

## 13. Tests and known limits

### Tests

Each test is a script, for example `.venv\Scripts\python tests\smoke_test.py`. They serve their own local
pages and do not touch a real application. `tests/demo_site.py` is a helper site, not a test.

| Test | Covers |
|---|---|
| `smoke_test.py` | Upload, record, run, changed data, failure |
| `freeform_test.py` | Recording without Excel |
| `auth_test.py` | Sign-in, lockout, audit log, access rules, live view relay |
| `concurrent_sessions_test.py` | Session rules, users running side by side |
| `roundtrip_test.py` | Record and replay of rows, iframes, tabs, web components, keys, uploads and more |
| `rich_editor_test.py` | Outlook-style editors, tokens |
| `menu_scroll_test.py` | Fusion-style menus, scroll-loaded items |
| `dropdown_open_test.py` | Lists whose options exist only while open |
| `dependent_lov_test.py`, `lazy_select_test.py` | ADF lists that depend on earlier fields |
| `slow_app_test.py` | Slow instances |
| `recording_fixes_test.py` | Fusion issue log of 30 October 2026, no password in traces |
| `replay_fixes_test.py`, `replay_fixes_2_test.py`, `replay_fixes_3_test.py` | Failures found on the deployed studio, 3 to 12 November 2026; results display and run form |

### Known limits

- One server process. Sessions, event logs and lockouts are in memory. Finished sessions stay in memory
  until a restart.
- A run interrupted by a server stop keeps the status `running` in its `run.json`.
- Lists of test cases and runs are read from the files on each request, so they slow down as `data/runs/`
  grows. Nothing is deleted automatically.
- A test can open any http(s) address the server can reach, including internal ones.
- A recorded upload stores the file name only; the file must be in `data/uploads/`.
- Not recorded: the address bar, Back and Reload, and the browser's own alert and confirm windows.
- Saved test data is often used up by the recording itself in Oracle, so a rerun with the same values can
  fail without the test being broken.
- AI conversion of existing scripts is not part of the studio yet.

## 14. Changes since the September document

| Area | September 2026 (0.1.0) | Now |
|---|---|---|
| Users | One operator, no sign-in | Local users and an admin, ownership of test cases, audit log, Admin and Activity screens |
| Sessions | One at a time | Side by side, with one per user and server limits |
| Live view | Port 6080, websockify, one screen, no password | Behind the studio sign-in, one screen per shown browser, no extra port |
| Deployment | One Windows PC | Also a server, with Docker Compose and HTTPS |
| Tests without Excel | Not available | Recording creates steps, test data and an Excel script |
| Target applications | Acme Mail demo, Outlook | Oracle Fusion and Outlook. Acme Mail (`app/mockmail.py`, `/mail`) is removed |
| Recorded actions | Open, click, type, key, select, check | Also double-click, scroll, upload; iframes and several tabs |
| Wait limit | 15 s | 45 s, with `STUDIO_SLOW_FACTOR` |
| Replay | Locator fallbacks | Settling on ADF and JET flags, lost-action recovery, Refresh polling, dialog and Oracle error detection, changed data followed into clicks |
| Failure evidence | Log and screenshot | Also page HTML, browser errors, Playwright trace, issue log ZIP |
| Results | Passed, failed, stopped | Also **needs new test data** for failures caused by used-up data |
| New modules | | `auth`, `users`, `audit`, `diagnostics`, `results`, `relink` |
