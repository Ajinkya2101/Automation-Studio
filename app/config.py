"""Central settings for the prototype. Environment variables override the
defaults; the container sets them in start_container.bat."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
APP_DIR = BASE_DIR / "app"
STATIC_DIR = APP_DIR / "static"
DATA_DIR = Path(os.environ.get("STUDIO_DATA_DIR", BASE_DIR / "data"))
PROFILES_DIR = DATA_DIR / "profiles"
SAMPLES_DIR = BASE_DIR / "samples"
SAMPLE_WORKBOOK = SAMPLES_DIR / "Outlook_Email.xlsx"

# Address the server binds to (0.0.0.0 inside the container).
BIND_HOST = os.environ.get("STUDIO_HOST", "127.0.0.1")
PORT = int(os.environ.get("STUDIO_PORT", "8010"))

# In the container the browser draws on a virtual screen that the dashboard
# shows through noVNC. Natively, the browser opens as a normal window.
LIVE_VIEW_URL = os.environ.get("STUDIO_LIVE_VIEW_URL", "")
IN_CONTAINER = bool(os.environ.get("STUDIO_IN_CONTAINER"))
SCREEN = os.environ.get("STUDIO_SCREEN", "1600x900")
# Shown browsers at the same time in the container: each gets its own virtual screen (X display
# :99, :100, ...) with its own VNC server (VNC_PORT, VNC_PORT + 1, ...); docker/entrypoint.sh
# starts them. Natively the browsers open as windows on the desktop, so none are needed.
SCREENS = int(os.environ.get("STUDIO_SCREENS", "4")) if IN_CONTAINER else 0
FIRST_DISPLAY = 99
# Browsers (sign-in, recording or run, shown or not) at the same time, across all users.
MAX_SESSIONS = max(int(os.environ.get("STUDIO_MAX_SESSIONS", "6")), 1)

# Slow instances (Oracle Fusion test pods often are): every replay wait limit is
# multiplied by this. Replay still moves on as soon as the screen is ready, so a
# higher factor only costs time when a step really fails.
SLOW_FACTOR = max(float(os.environ.get("STUDIO_SLOW_FACTOR", "1")), 0.1)

# How long replay waits for an element or a check before failing a step.
ACTION_TIMEOUT_MS = int(int(os.environ.get("STUDIO_ACTION_TIMEOUT_MS", "45000")) * SLOW_FACTOR)

# Issue log. Each tester's device is named in everything it exports; in the container the
# launcher passes the PC's name and user, since the container's own are random.
LOGS_DIR = DATA_DIR / "logs"
DEVICE_NAME = os.environ.get("STUDIO_DEVICE_NAME", "")
OS_USER = os.environ.get("STUDIO_OS_USER", "")
# Playwright trace of each run (open with `playwright show-trace trace.zip`):
# "failures" keeps it for runs that did not pass, "always" for every run, "off" records none.
TRACE = os.environ.get("STUDIO_TRACE", "failures").strip().lower()

# Sign-in to the dashboard. Users and their password hashes are in data/users.json
# (manage them with `python -m app.users`). "off" is only allowed on 127.0.0.1, for the tests.
LOGIN = os.environ.get("STUDIO_LOGIN", "on").strip().lower() != "off"
USERS_FILE = DATA_DIR / "users.json"
SESSION_HOURS = float(os.environ.get("STUDIO_SESSION_HOURS", "12"))
# Compartments keep teams' test cases apart: a user and a compartment admin see only their own
# compartment; a superadmin sees them all. The first one is where everything made before
# compartments existed belongs (users and test cases without one).
COMPARTMENTS = tuple(c.strip().upper() for c in os.environ.get("STUDIO_COMPARTMENTS", "SCM,HCM").split(",")
                     if c.strip()) or ("SCM",)
DEFAULT_COMPARTMENT = COMPARTMENTS[0]
# Signs the login cookie. Set it for a fixed value; otherwise one is generated into data/secret_key.
SECRET_KEY = os.environ.get("STUDIO_SECRET_KEY", "")
# Reverse proxies whose X-Forwarded-For / -Proto headers are believed (comma separated, or "*").
TRUSTED_PROXIES = os.environ.get("STUDIO_TRUSTED_PROXIES", "127.0.0.1")
MAX_UPLOAD_MB = int(os.environ.get("STUDIO_MAX_UPLOAD_MB", "20"))

# Live view: the app serves noVNC's page and relays its WebSocket to the VNC server inside the
# container, so the live view sits behind the same sign-in as the dashboard.
NOVNC_DIR = Path(os.environ.get("STUDIO_NOVNC_DIR", "/usr/share/novnc"))
VNC_PORT = int(os.environ.get("STUDIO_VNC_PORT", "5900"))
