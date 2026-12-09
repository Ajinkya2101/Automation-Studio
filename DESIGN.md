---
name: Automation Studio
description: Record a test once, replay it automatically, and keep the evidence of every run.
colors:
  studio-charcoal: "#24262b"
  charcoal-ink: "#d9dade"
  action-blue: "#2563eb"
  action-blue-deep: "#1d4fd8"
  action-blue-soft: "#e8f0fe"
  record-red: "#dc2626"
  record-red-soft: "#fdecec"
  record-red-ink: "#7f1d1d"
  pass-green: "#15803d"
  pass-green-ink: "#166534"
  pass-green-soft: "#e6f5ea"
  pass-green-line: "#bfe3cb"
  fail-red: "#b91c1c"
  fail-red-soft: "#fdeaea"
  caution-amber: "#b45309"
  caution-amber-ink: "#7c3d06"
  caution-amber-soft: "#fff4de"
  recorded-indigo: "#4338ca"
  recorded-indigo-soft: "#eef2ff"
  signin-violet: "#7c3aed"
  test-data-amber: "#92400e"
  test-data-amber-soft: "#fef3c7"
  ink: "#1c1d21"
  muted-grey: "#55585f"
  faint-grey: "#696c74"
  hairline: "#e2e2e5"
  field-border: "#cfd0d5"
  canvas: "#f3f3f4"
  panel: "#ffffff"
  console-black: "#17181c"
  console-text: "#d6dde8"
  console-dim: "#8794aa"
  console-error-highlight: "#f8717126"
  console-selection: "#2f4a7a"
typography:
  brand:
    fontFamily: "Segoe UI, system-ui, -apple-system, sans-serif"
    fontSize: "16px"
    fontWeight: 700
    lineHeight: 1.3
  display:
    fontFamily: "Segoe UI, system-ui, -apple-system, sans-serif"
    fontSize: "24px"
    fontWeight: 700
    lineHeight: 1.25
  headline:
    fontFamily: "Segoe UI, system-ui, -apple-system, sans-serif"
    fontSize: "21px"
    fontWeight: 700
    lineHeight: 1.3
  verdict:
    fontFamily: "Segoe UI, system-ui, -apple-system, sans-serif"
    fontSize: "17px"
    fontWeight: 700
    lineHeight: 1.35
  title:
    fontFamily: "Segoe UI, system-ui, -apple-system, sans-serif"
    fontSize: "15px"
    fontWeight: 700
    lineHeight: 1.4
  body:
    fontFamily: "Segoe UI, system-ui, -apple-system, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.5
  body-dense:
    fontFamily: "Segoe UI, system-ui, -apple-system, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Segoe UI, system-ui, -apple-system, sans-serif"
    fontSize: "11px"
    fontWeight: 700
    lineHeight: 1.4
    letterSpacing: "0.4px"
  mono:
    fontFamily: "Consolas, Cascadia Mono, ui-monospace, monospace"
    fontSize: "12.5px"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  xs: "4px"
  sm: "6px"
  md: "8px"
  lg: "10px"
  pill: "99px"
spacing:
  xxs: "4px"
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "20px"
  xl: "24px"
  xxl: "28px"
components:
  button:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "8px 15px"
  button-primary:
    backgroundColor: "{colors.action-blue}"
    textColor: "{colors.panel}"
    rounded: "{rounded.md}"
    padding: "8px 15px"
  button-primary-hover:
    backgroundColor: "{colors.action-blue-deep}"
  button-record:
    backgroundColor: "{colors.record-red}"
    textColor: "{colors.panel}"
    rounded: "{rounded.md}"
    padding: "8px 15px"
  button-danger:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.fail-red}"
    rounded: "{rounded.md}"
    padding: "8px 15px"
  button-small:
    rounded: "{rounded.md}"
    padding: "5px 11px"
  input:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "9px 11px"
  card:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.lg}"
  badge-passed:
    backgroundColor: "{colors.pass-green-soft}"
    textColor: "{colors.pass-green}"
    rounded: "{rounded.pill}"
    padding: "1px 8px"
  badge-failed:
    backgroundColor: "{colors.fail-red-soft}"
    textColor: "{colors.fail-red}"
    rounded: "{rounded.pill}"
    padding: "1px 8px"
  topbar:
    backgroundColor: "{colors.studio-charcoal}"
    textColor: "{colors.panel}"
    height: "56px"
  console:
    backgroundColor: "{colors.console-black}"
    textColor: "{colors.console-text}"
    typography: "{typography.mono}"
    padding: "12px 14px"
---

# Design System: Automation Studio

## Overview

**Creative North Star: "The Flight Recorder"**

Automation Studio is a black box for business tests. Every click, entry and check a consultant performs is captured once, then replayed and logged: a line per action, a screenshot per step, a result per run. The interface is built around that record. The dark log console and the per-step screenshot strip are the heart of the screen; everything else (the test case list, the Excel steps, the run form) exists to start a recording or to read one back.

The surface is plain and dependable on purpose. Consultants spend hours in it on a laptop, beside a live view of the browser being driven, so the chrome is flat white cards on a neutral grey canvas, a single system font, and borders instead of shadows. Colour is almost entirely reserved for state: red means recording, blue means running or the next action, green and red-brown mean pass and fail, amber means "look at this before you trust it". When nothing is happening, the screen is close to monochrome.

Density is office-tool density: 13 to 14px text, compact tables, tight pill badges. The system borrows the familiarity of the tools its users already live in (Excel, Oracle Fusion, Outlook) rather than adding a visual identity of its own. The product is unbranded; "Automation Studio" is its only mark.

**Key Characteristics:**
- Flat, bordered white cards on a neutral grey canvas; no decorative depth.
- Colour carries state, never decoration: recording, running, passed, failed, needs attention.
- One system sans (Segoe UI) for everything except data, which is monospace.
- The dark log console is the one deliberately dark surface: the flight recorder itself.
- Dense, familiar, office-grade controls that never surprise.

## Colors

A neutral grey base (no blue cast, so blue only ever means an action or the running state) with a small set of saturated state colours, each paired with a pale "soft" tint for badges and banners.

### Primary
- **Studio Charcoal** (#24262b): The top bar and the sign-in page background, with **Charcoal Ink** (#d9dade) for its secondary text. The only large block of colour in the product; it frames the work area and carries the status pill.
- **Action Blue** (#2563eb): The primary action (**Run automated**, **Start run**, **Sign in**), links, the active tab underline, the running state (status pill, live dot, progress bar). Deepens to Action Blue Deep (#1d4fd8) on hover; its soft tint (#e8f0fe) marks the selected test case and the dropzone hover.

### Secondary
- **Record Red** (#dc2626): Recording and only recording: the **Record steps** button, the recording status pill, the blinking live dot, the current step's left rule and the recording hint banner (on Record Red Soft, #fdecec).
- **Signin Violet** (#7c3aed): The status pill while a sign-in session is open. Used nowhere else.

### Tertiary (state)
- **Pass Green** (#15803d): filled pass icons, completed stages, pass segments of the step bar. Text on Pass Green Soft (#e6f5ea) uses **Pass Green Ink** (#166534) to keep 4.5:1.
- **Fail Red** (#b91c1c) on **Fail Red Soft** (#fdeaea): failed badges, failed step icons and error text, destructive actions, error notices.
- **Caution Amber** (#b45309) on **Caution Amber Soft** (#fff4de): stopped, skipped and needs-new-test-data states, upload and recording warnings, the "this really happens" notice. Text on the soft tint uses **Caution Amber Ink** (#7c3d06).
- **Recorded Indigo** (#4338ca) on **Recorded Indigo Soft** (#eef2ff): the "recorded, not run" badge and the admin role badge.
- **Test Data Amber** (#92400e) on **Test Data Amber Soft** (#fef3c7): the `${Key}` parameter chips that mark recorded values as changeable test data.

### Neutral
- **Ink** (#1c1d21): Primary text and headings.
- **Muted Grey** (#55585f): Secondary text, form labels, descriptions, inactive tabs.
- **Faint Grey** (#696c74): Tertiary text: meta lines, table headers, timestamps, locators, empty placeholders. Still at least 4.5:1 on every surface it sits on; hierarchy against Muted Grey comes from size and weight, not from fading.
- **Hairline** (#e2e2e5): Card borders, table and section dividers, default button borders.
- **Field Border** (#cfd0d5): Text input and select outlines.
- **Canvas** (#f3f3f4): Page background behind cards.
- **Panel** (#ffffff): Cards, sidebar, tables, default buttons.
- **Console Black** (#17181c) with **Console Text** (#d6dde8) and **Console Dim** (#8794aa) for timestamps and locators: the log. Log levels light it in pastel blue (#7aa2f7), green (#4ade80), amber (#fbbf24) and red (#f87171).

### Dark mode (Graphite)
A dark theme each person can turn on in the user menu (**Dark mode**); it is kept per browser (an earlier "Midnight" setting opens as Dark mode) and also applies to the sign-in page. It is the same system on neutral charcoal, with no colour cast, so the state colours carry all the colour: Canvas #18191b, Panel #212225, Hairline #323439, Ink #e9eaec, Muted #b3b6bc, Faint #9196a0, the top bar #121315 with a hairline under it, and the console #111214 so it still reads as the one darkest surface. State colours keep their meaning and are re-tuned in pairs: a fill that carries a white icon or label (Action Blue #3a6fe2, Record Red #d42a2a, Fail Red #c62828, Pass Green #1d8f4e, Caution Amber #b8600f), and a light text colour for words on dark (links #8ab0ff, failure text #ff8f8f, pass #6fdc9c, caution #f6c177) on soft tints mixed from the fill and the panel. Every text pair is at least 4.5:1, every icon on a fill at least 3:1. Only tokens change between the themes; components never hard-code a light colour (use `--link` for blue text, `--fail-text` for red text, `--btn-hover`, `--chip-ink`).

### Named Rules
**The State-Only Rule.** Saturated colour means something is happening or needs a decision. If an element is not recording, running, passed, failed, or asking for attention, it is ink on white.

**The One Red for Recording Rule.** Record Red (#dc2626) and Fail Red (#b91c1c) are different reds with different jobs. Recording is the brighter red and always pairs with a blinking dot; failure is the deeper red and never blinks.

## Typography

**Display Font:** Segoe UI (with system-ui, -apple-system, sans-serif)
**Body Font:** Segoe UI (same stack)
**Label/Mono Font:** Consolas (with Cascadia Mono, ui-monospace, monospace)

**Character:** The Windows system voice, chosen for familiarity: it reads like the Office and Fusion screens the consultants already work in. Monospace marks anything that is machine data: run IDs, URLs, locators, test data values and the log.

### Hierarchy
- **Display** (700, 24px): The empty-state headline ("Record once, then automate"). Used once.
- **Verdict** (700, 17px): The run verdict headline and dialog titles.
- **Headline** (700, 21px): The test case title, Activity and Admin page titles.
- **Title** (700, 15px): Section heads inside a page (People, All test cases, the run form heading). Step names in the recording view sit at 14px 700.
- **Body** (400, 14px, line-height 1.5): Default text. Table cells drop to 13.5px; descriptions, hints and notices to 13px; secondary metadata to 12 to 12.5px.
- **Label** (700, 11 to 11.5px, letter-spacing 0.4 to 0.7px, uppercase): Table column headers, sidebar section title, action-type tags (CLICK, TYPE, CHECK). Badges use 11px 600 in sentence case.
- **Mono** (400, 12.5px; 12px in the console at line-height 1.6; 11.5px for locators): Machine data only.

### Named Rules
**The Machine Data Rule.** If a value came from the system or will be typed by the automation (run ID, URL, locator, test data value, log line), it is set in mono. Human words stay in Segoe UI.

## Layout

A fixed two-column desk: a 290px white sidebar (upload, **Record without Excel**, a filterable test case list) and a fluid main column capped at 1280px, under a sticky 56px charcoal top bar that holds only the product name, the status pill and one menu. While a session shows the live browser, the desk changes shape: the sidebar steps aside, the browser takes the left 57% (sticky), and the right column becomes the flight recorder only: a one-line test title, then the live steps, the log and Stop. The stepper, description, tabs and previous run come back when the session ends. Below 1100px the two stack, the live view is capped at 48vh, and its own header carries Stop as well. Below 1000px the test case list starts folded away and steps aside after a pick.

Inside a test case the page reads top to bottom: title and meta line, one three-stage stepper (Sign in → Record → Run) that is also the set of actions, the run form or live panel when open, then the tabs. **Last run** comes first whenever a run exists: the flight recorder at rest.

Spacing works in a loose 4px grid: 4 and 8px inside components, 10 to 12px between related controls, 16 to 22px between sections, 24 to 28px main padding. Below 1000px the sidebar stacks above the main column and the live panel's two columns stack. The layout is designed for laptop and desktop; phones are not a target.

## Elevation & Depth

Flat by default. Depth comes from tonal layering (white panels on the grey canvas) and 1px Hairline borders, not shadows. The open run form is marked by an Action Blue border, and the current or running step by a soft tint of its state colour, never by a coloured side stripe. Only true overlays lift: menus (`0 12px 32px #0b122033`), the confirm dialog (`0 24px 64px #0b122055`) and the screenshot lightbox (`0 20px 60px #0008`) over a dark scrim.

### Named Rules
**The Border, Not Shadow Rule.** Containers separate with a 1px Hairline border. A shadow belongs only to something floating above the page.

## Shapes

Gently rounded and consistent. Cards and notices use 10px corners; buttons, inputs and list items 8px; small selects and inline tags 6 to 7px; test data chips 4px. Everything that expresses state or count is a full pill (99px): status pills, badges, flow chips, small meta chips. Step numbers and status icons are 22 to 26px circles. The upload dropzone is the only dashed border.

## Components

### Buttons
Plain and dependable: bordered, flat, 600 weight, always with a text label.
- **Shape:** Gently rounded (8px).
- **Default:** White with a Hairline border and Ink text, 8px 15px padding; hover tints to #f5f7fa.
- **Primary:** Action Blue fill, white text; hover Action Blue Deep. One per context (**Run automated**, **Start run**, **Create test**).
- **Record:** Record Red fill with a white leading dot, for **Record steps** before a recording exists. After that it becomes a default button labelled **Re-record**.
- **Danger:** White with Fail Red text and a pale red border (#f3c9c9); Fail Red Soft on hover. Used for **Delete**.
- **Small:** 5px 11px at 13px, for row actions (View log, Results.xlsx, Issue log) and panel controls.
- **Disabled:** 45% opacity with a not-allowed cursor, usually with a title explaining why.

### Badges and status pills
- **Badges:** 11px 600 pills on a soft tint with the matching ink colour: passed, failed, stopped or skipped, needs data, recorded, new, running, pending.
- **Status pill (top bar):** Translucent white when idle; solid Record Red, Action Blue or Signin Violet with a blinking dot while a session runs. It also says how many other users are busy; its tooltip names them.

### Stepper (signature)
One bordered strip of three stages, Sign in → Record → Run, each a button that performs its stage. A stage shows a numbered circle that turns into a Pass Green check when done, a bold label and a one-line state ("Sign-in saved…", "Record the steps first"), so a disabled stage always says why. The next stage needed is tinted: Record Red Soft for recording, Action Blue Soft for running. Sign in is labelled optional and never blocks. Unavailable stages use `aria-disabled`, not `disabled`, so keyboard users can still reach the reason. Once a test is recorded and has run, the stepper slims to one line per stage. When the recorder left notes (a step with nothing recorded, no checks), the Record stage shows a Caution Amber warn circle and "N notes to check"; the run verdict is never qualified by them (a pass is a pass).

### Verdict and filmstrip (signature)
The Last run tab opens on a verdict card: a 34px state circle, a one-sentence headline in the consultant's words ("Needs new test data: the test itself is fine", "Failed at step 1 of 5: …"), the cause, then straight away the recommended action button (Sign in again, Change test data and run, Run again…, Re-record) and the issue log link, before any evidence. An older run never pushes an action; it says how later runs went and links to them. Then the failing step's screenshot beside the same step from the passing run nearest in time (before or after), at most 720px wide, and the full error behind a disclosure. Then every step as a frame (screenshot, status badge, duration, error), and the full log behind a disclosure. The issue log is a secondary link "for a developer".

### Cards / Containers
- **Corner Style:** 10px.
- **Background:** Panel white on the Canvas.
- **Shadow Strategy:** None (see Elevation).
- **Border:** 1px Hairline.
- **Internal Padding:** 14 to 26px depending on density; tables run edge to edge inside the card.

### Inputs / Fields
- **Style:** White, 1px Field Border, 8px corners, 9px 11px padding (7px 10px in the run form grid).
- **Focus:** Action Blue border with a 2px pale blue outline (#c9dafc).
- **Error:** A Fail Red 13px message line below the form, never a red field alone.

### Navigation
- **Top bar:** Studio Charcoal, white product name, the status pill (while a session runs elsewhere, its test name links back to it), and one menu (named after the signed-in user) holding Activity, Admin overview, Export issue log, How it works and Sign out.
- **Sidebar list:** Test cases as 8px-rounded row buttons (ID and badge, title, file and creator); hover #f0f0f2, selected Action Blue Soft with a pale blue border and `aria-current`. A filter field appears above more than six cases.
- **Tabs:** ARIA tabs with a count; the active tab is Action Blue Deep with a 2px Action Blue underline; arrow keys move between them.
- **More menu:** Per test case downloads and Delete live in a "More" menu, never beside the primary action.

### Dialogs
In-app `<dialog>` confirms state the consequence in plain words (whose recording is replaced, how many runs are deleted) and name their button after the action ("Delete test case", "Re-record"). Destructive confirms fill the button in Fail Red and focus Cancel. Browser `alert`/`confirm`/`prompt` are not used; errors appear as a dismissible notice at the top of the page.

### The Log Console (signature)
The flight recorder itself. Console Black, Console Text in 12px mono at 1.6 line height, each line `time · LEVEL · message` with the level in a fixed 52px column coloured by severity; step starts in bold white. Paired on its left with the step column, where each step shows a status circle, its duration and a 92 × 58px screenshot thumbnail that opens the lightbox.

### Recorded Action Row (signature)
A 76px uppercase action tag (CLICK in blue, TYPE in purple, CHECK in green, OPEN in sky) beside a plain-language sentence ("Type “${Subject}” into Subject"), with test data as amber `${Key}` chips. Locators stay hidden unless **Show locators** is ticked. Making clicked text into test data happens in an inline editor under the row: select the part that changes, accept or edit the suggested name.

## Do's and Don'ts

### Do:
- **Do** keep colour for state: Record Red for recording, Action Blue for running and the primary action, Pass Green / Fail Red / Caution Amber for outcomes.
- **Do** pair every status colour with a word or icon (✓, ✕, "failed"), never colour alone.
- **Do** set machine data (run IDs, URLs, locators, test data, log lines) in mono and everything a person reads in Segoe UI.
- **Do** separate containers with 1px Hairline (#e2e2e5) borders on white, on the #f3f3f4 canvas.
- **Do** keep one primary (Action Blue) button per context, and give disabled buttons a reason in their title.

### Don't:
- **Don't** add brand colours, logos or a company identity; the product is deliberately unbranded.
- **Don't** use shadows for ordinary cards or hover; reserve them for menus, dialogs and the lightbox.
- **Don't** mark state with a coloured side stripe; use a tint and the state icon.
- **Don't** use emoji or Unicode glyphs as icons; use the inline SVG set (check, x, play, stop, dash, download, warn, key, caret).
- **Don't** use Record Red for anything but recording, or make anything blink except a live session indicator.
- **Don't** introduce a second sans or display font; Segoe UI and the mono stack are the whole system.
- **Don't** add dark surfaces to the light theme besides the log console and the lightbox scrim; darkness belongs to Dark mode, through tokens.
