"""Dashboard users: a username and a password each, kept in data/users.json.

Every user belongs to a compartment (SCM, HCM, ...: see STUDIO_COMPARTMENTS), which keeps
teams' test cases apart. Roles:
  user        sees and works on their own test cases, in their compartment
  admin       also sees every test case and user of their compartment, and the Admin screen;
              nothing of any other compartment
  superadmin  sees everything, in every compartment; has no compartment of their own

Only a salted PBKDF2 hash of each password is stored. Manage users from a shell
(in the container: `docker compose exec studio python -m app.users ...`):

  python -m app.users list
  python -m app.users add <username> [password] [-c COMPARTMENT]       password generated when left out
  python -m app.users add-admin <username> [password] -c COMPARTMENT   admin of that compartment
  python -m app.users add-superadmin <username> [password]             sees every compartment
  python -m app.users move <username> <COMPARTMENT>                    their test cases stay where they are
  python -m app.users passwd <username> [password]
  python -m app.users remove <username>
  python -m app.users init [count]                                     first setup: user01..user10

COMPARTMENT defaults to the first one (SCM).
"""
import hashlib
import hmac
import json
import re
import secrets
import sys
import threading
from datetime import datetime

from .config import COMPARTMENTS, DATA_DIR, DEFAULT_COMPARTMENT, USERS_FILE

ITERATIONS = 200_000
USERNAME = re.compile(r"^[a-z0-9][a-z0-9._-]{1,31}$")
ROLES = ("user", "admin", "superadmin")
INITIAL_PASSWORDS = DATA_DIR / "initial_passwords.txt"
_lock = threading.Lock()


def _hash(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ITERATIONS).hex()


WORDS = ("sun", "sky", "tea", "owl", "fox", "oak", "bee", "ice", "jet", "kit", "map", "pen", "cup", "box",
         "red", "mint", "lime", "rose", "star", "moon", "leaf", "wave", "fern", "gold", "blue", "rain", "snow",
         "bird", "lake", "pine")


def new_password() -> str:
    """Short and quick to type many times a day: a word and two digits, such as mint27.
    The sign-in lockout (5 wrong passwords lock the username for 15 minutes) stops guessing."""
    return f"{secrets.choice(WORDS)}{secrets.randbelow(90) + 10}"


def load() -> dict[str, dict]:
    if not USERS_FILE.exists():
        return {}
    return json.loads(USERS_FILE.read_text(encoding="utf-8")).get("users", {})


def _save(users: dict[str, dict]) -> None:
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = USERS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps({"users": users}, indent=2), encoding="utf-8")
    tmp.replace(USERS_FILE)


def get(username: str) -> dict | None:
    return load().get((username or "").strip().lower())


def verify(username: str, password: str) -> str | None:
    """The canonical username when the password is right, else None."""
    name = (username or "").strip().lower()
    user = load().get(name)
    if not user:
        _hash(password or "", "00" * 16)  # same cost as a real check, so timing does not reveal names
        return None
    return name if hmac.compare_digest(_hash(password or "", user["salt"]), user["hash"]) else None


def role_of(username: str) -> str:
    return (get(username) or {}).get("role") or "user"


def is_admin(username: str) -> bool:
    """An admin of a compartment, or a superadmin: both have the Admin screen."""
    return role_of(username) in ("admin", "superadmin")


def is_superadmin(username: str) -> bool:
    return role_of(username) == "superadmin"


def compartment_of(username: str, user: dict | None = None) -> str | None:
    """The user's compartment; None for a superadmin (all of them). Users made before
    compartments existed belong to the first one."""
    user = user if user is not None else get(username)
    if (user or {}).get("role") == "superadmin":
        return None
    return (user or {}).get("compartment") or DEFAULT_COMPARTMENT


def check_compartment(compartment: str | None) -> str:
    c = (compartment or DEFAULT_COMPARTMENT).strip().upper()
    if c not in COMPARTMENTS:
        raise ValueError(f"No compartment {compartment}. Compartments: {', '.join(COMPARTMENTS)}.")
    return c


def set_password(username: str, password: str | None = None, create: bool = False, role: str | None = None,
                 compartment: str | None = None) -> str:
    """Sets (or with create, adds a user with) a password; returns the password. A new user who is
    not a superadmin goes to the given compartment, or the first one."""
    name = (username or "").strip().lower()
    if not USERNAME.match(name):
        raise ValueError("Usernames are 2-32 characters: lowercase letters, digits, '.', '_' or '-'.")
    if role and role not in ROLES:
        raise ValueError(f"No role {role}. Roles: {', '.join(ROLES)}.")
    password = password or new_password()
    if len(password) < 4:
        raise ValueError("Passwords need at least 4 characters.")
    with _lock:
        users = load()
        if create and name in users:
            raise ValueError(f"User {name} already exists.")
        if not create and name not in users:
            raise ValueError(f"No user {name}.")
        salt = secrets.token_hex(16)
        users[name] = {**users.get(name, {"created_at": datetime.now().astimezone().isoformat(timespec="seconds")}),
                       "salt": salt, "hash": _hash(password, salt)}
        if role:
            users[name]["role"] = role
        if users[name].get("role") == "superadmin":
            users[name].pop("compartment", None)
        elif create or compartment:
            users[name]["compartment"] = check_compartment(compartment)
        _save(users)
    return password


def move(username: str, compartment: str) -> None:
    """Puts a user (not a superadmin) in another compartment. The test cases they made stay in the
    compartment they were made in."""
    name = (username or "").strip().lower()
    with _lock:
        users = load()
        if name not in users:
            raise ValueError(f"No user {name}.")
        if users[name].get("role") == "superadmin":
            raise ValueError(f"{name} is a superadmin and sees every compartment.")
        users[name]["compartment"] = check_compartment(compartment)
        _save(users)


def migrate() -> list[str]:
    """Users made before compartments existed go to the first compartment. Returns who was moved."""
    with _lock:
        users = load()
        moved = [n for n, u in users.items() if u.get("role") != "superadmin" and not u.get("compartment")]
        for n in moved:
            users[n]["compartment"] = DEFAULT_COMPARTMENT
        if moved:
            _save(users)
    return moved


def remove(username: str) -> None:
    with _lock:
        users = load()
        if users.pop((username or "").strip().lower(), None) is None:
            raise ValueError(f"No user {username}.")
        _save(users)


def _passwords(count: int) -> list[str]:
    """All different, so nobody's password also opens another account."""
    taken: set[str] = set()
    while len(taken) < count:
        taken.add(new_password())
    return sorted(taken, key=lambda _: secrets.randbelow(1000))


def init(count: int = 10) -> dict[str, str]:
    """Creates user01..userNN with generated passwords (only when there are no users yet)."""
    if load():
        raise ValueError(f"{USERS_FILE} already has users. Use add / passwd instead.")
    return {f"user{i:02d}": set_password(f"user{i:02d}", pw, create=True)
            for i, pw in enumerate(_passwords(count), start=1)}


def ensure_users() -> str | None:
    """First start: create the ten users and an admin in the first compartment, and a superadmin, and
    leave their passwords in data/initial_passwords.txt. Returns that file's path when it was just written."""
    if load():
        return None
    created = init()
    created["admin"] = set_password("admin", create=True, role="admin")
    created["superadmin"] = set_password("superadmin", create=True, role="superadmin")
    INITIAL_PASSWORDS.write_text(
        "Automation Studio: initial sign-ins. Hand each person one line, then delete this file.\n"
        f"Compartment {DEFAULT_COMPARTMENT}: the ten users and admin. The superadmin sees every compartment.\n"
        "Change a password with: python -m app.users passwd <username>\n\n"
        + "".join(f"{u}  {p}\n" for u, p in created.items()), encoding="utf-8")
    return str(INITIAL_PASSWORDS)


def _main(argv: list[str]) -> int:
    args, compartment = [], None
    it = iter(argv)
    for a in it:
        if a in ("-c", "--compartment"):
            compartment = next(it, None)
        elif a.startswith("--compartment="):
            compartment = a.split("=", 1)[1]
        else:
            args.append(a)
    cmd, args = (args[0] if args else "list"), args[1:]
    try:
        if cmd == "list":
            for name, u in sorted(load().items(), key=lambda kv: (compartment_of(kv[0], kv[1]) or "", kv[0])):
                print(f"{name:20} {u.get('role', 'user'):10} {compartment_of(name, u) or 'all':6} "
                      f"created {u.get('created_at', '')}")
        elif cmd == "init":
            for name, pw in init(int(args[0]) if args else 10).items():
                print(f"{name}  {pw}")
        elif cmd in ("add", "add-admin", "add-superadmin", "passwd") and args:
            if cmd == "add-admin" and not compartment:
                raise ValueError(f"Name the admin's compartment: -c {'|'.join(COMPARTMENTS)}")
            role = {"add-admin": "admin", "add-superadmin": "superadmin"}.get(cmd)
            pw = set_password(args[0], args[1] if len(args) > 1 else None, create=cmd != "passwd",
                              role=role, compartment=compartment)
            print(f"{args[0].lower()}  {pw}  ({role_of(args[0])}, {compartment_of(args[0]) or 'all compartments'})")
        elif cmd == "move" and len(args) == 2:
            move(args[0], args[1])
            print(f"{args[0].lower()} is now in {check_compartment(args[1])}.")
        elif cmd == "remove" and args:
            remove(args[0])
            print(f"Removed {args[0]}.")
        else:
            print(__doc__)
            return 2
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
