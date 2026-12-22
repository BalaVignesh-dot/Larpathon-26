"""Create an administrator or evaluator account from the command line.

Public registration can only create athletes, so privileged accounts are
created here. The password is read interactively (never from arguments,
which would leak into shell history).

Usage:
    python scripts/create_admin.py                       # administrator
    python scripts/create_admin.py --role evaluator      # coach / evaluator
    python scripts/create_admin.py --name "A. Coach" --email coach@academy.org --role evaluator
"""
import argparse
import getpass
import sys

import _bootstrap  # noqa: F401

from app import create_app
from app.audit import services as audit
from app.auth import services
from app.auth.roles import ADMIN, EVALUATOR


def prompt(label: str, current: str | None) -> str:
    if current:
        return current.strip()
    value = ""
    while not value.strip():
        value = input(f"{label}: ")
    return value.strip()


def prompt_password(name: str, email: str) -> str:
    while True:
        password = getpass.getpass("Password (hidden): ")
        problems = services.password_problems(password, email=email, name=name)
        if problems:
            print("✗ " + " ".join(problems))
            continue
        if getpass.getpass("Confirm password: ") != password:
            print("✗ Passwords do not match.")
            continue
        return password


def main() -> int:
    parser = argparse.ArgumentParser(description="Create an AthletiQ admin or evaluator account.")
    parser.add_argument("--role", choices=[ADMIN, EVALUATOR], default=ADMIN)
    parser.add_argument("--name")
    parser.add_argument("--email")
    args = parser.parse_args()

    try:
        app = create_app()
    except RuntimeError as exc:
        print(f"✗ {exc}", file=sys.stderr)
        return 1
    with app.app_context():
        name = prompt("Full name", args.name)
        email = services.normalize_email(prompt("Email", args.email))
        if services.get_user_by_email(email):
            print(f"✗ An account with {email} already exists.", file=sys.stderr)
            return 1
        password = prompt_password(name, email)
        try:
            doc = services.create_user(name=name, email=email, password=password, role=args.role)
        except services.EmailAlreadyRegistered:
            print(f"✗ An account with {email} already exists.", file=sys.stderr)
            return 1
        except ValueError as exc:
            print(f"✗ {exc}", file=sys.stderr)
            return 1
        audit.log_event(audit.USER_CREATED_CLI, target_user_id=doc["_id"], details={"role": args.role, "source": "cli"})
        print(f"✓ Created {args.role} account for {email} (id {doc['_id']}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
