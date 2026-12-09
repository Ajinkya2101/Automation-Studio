# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Functional consultants and business analysts, mostly working on Oracle Fusion (ADF) business processes, plus Outlook on the web. They know the business flow well (create a requisition, ship a sales order, approve an invoice) but are not programmers. Their job: record a test by doing it once, then rerun it as regression whenever the application or the test data changes, and understand why a run failed.

An admin oversees everyone's test cases, runs and activity from the Admin and Activity screens.

## Product Purpose

Automation Studio turns a person performing a test once into an automated replay that can run as often as needed. Each run produces a log line per action, a screenshot per step, and results written back to the team's Excel test script. Success means a consultant can trust a green run without watching it, and can diagnose a red one without a developer.

## Positioning

Three pillars, held equally:

1. **Record once, no code.** A non-programmer records by doing; an Excel test script goes in (or is generated from the recording) and Excel results come out.
2. **Replay that survives Oracle Fusion.** Replay copes with ADF dropdowns and lists of values, lazy-loaded menus, changed test data that later clicks must follow, background jobs that need Refresh polling, and position fallbacks that refuse to click the wrong control.
3. **Evidence for every failure.** Each run leaves screenshots, a readable log, page HTML, browser errors and a Playwright trace, exportable as an issue-log ZIP (with `issues.xlsx`) so a failure can be diagnosed from another computer.

## Operating Context

- Used for long sessions on laptop screens, side by side with the live view of the real Chromium (noVNC) that records or replays the test.
- Typical loop: upload an Excel script or start **Record without Excel** → **Sign in** once and save the sign-in → **Record steps** using the in-page toolbar (name step, **+ Add check**, **Next step**, **Finish recording**) → **Run automated**, optionally changing test data such as `{now}` → read run history, screenshots and logs → export the issue log on failure.
- Saved test data is consumed by real runs (an approved invoice or used requisition cannot be reused), so reruns have a real cost.
- Deployed for several users on one server behind HTTPS; each user sees only their own test cases. One sign-in, recording or run in progress per user; limited shared browser screens.

## Capabilities and Constraints

- Plain HTML/CSS/JS dashboard (`app/static/`) served by a Python app (`app/main.py`); no frontend framework or build step.
- Local username/password users (`user01`..`user10`, plus `admin`), 12-hour sessions, an append-only audit log. No SSO by deliberate choice.
- Test data tokens: `{now}`, `{date}`, `{time}`, `{stamp}`. Passwords are masked in logs and files.
- Terminology to keep: test case, step, check, test data, recording, run, run history, sign-in (saved browser session), live view, issue log.
- Limits: browser address-bar typing, Back/Reload and native confirm dialogs are not recorded yet; AI conversion of existing scripts is a later stage.

## Brand Commitments

Neutral and unbranded. "Automation Studio" is the only name; no company identity is required.

## Evidence on Hand

- `samples/Outlook_Email.xlsx` (TS_OUT001), a sample Excel test script.
- `docs/Automation_Studio_Technical_Description.pdf`, the technical description.
- Real run outcomes from the deployed server (e.g. the 4 Nov 2026 failure analysis). No customer quotes, metrics or testimonials exist; don't invent them.

## Product Principles

1. **The consultant's words, not the engine's.** Speak in steps, checks and test data; never make a user read a locator or stack trace to know what happened.
2. **A run is evidence.** Every outcome, pass or fail, must be inspectable and shareable after the fact.
3. **Reruns cost something.** Make the consequences of starting a run (real emails, consumed test data) clear before it starts.
4. **Honest about state.** Show what is recording, running, waiting or locked by someone else, and why a button is unavailable.
5. **Built for the long session.** Dense, legible, calm next to a live browser view on a laptop.

## Accessibility & Inclusion

No formal standard required. Long working sessions on laptop screens make legibility, contrast and density the practical priorities.
