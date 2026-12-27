"""Administrative CLI utilities for SwipeHire backend.

Usage:
    python -m app.cli promote-admin user@example.com
"""

import argparse
from typing import Optional, Sequence
import sys

from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.repositories import user_repository


def promote_admin(db: Session, email: str) -> tuple[bool, str]:
    """Promote an existing registered user to administrator (idempotent).

    Returns ``(ok, message)`` without exposing any credentials or tokens.
    """
    normalized = email.strip().lower()
    if not normalized or "@" not in normalized:
        return False, "Please provide a valid email address."

    user = user_repository.get_by_email(db, normalized)
    if user is None:
        return False, f"No registered user found with email '{normalized}'."

    if user.is_admin:
        return True, f"User '{normalized}' is already an administrator."

    user.is_admin = True
    db.commit()
    return True, f"Promoted '{normalized}' to administrator."


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SwipeHire admin CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    promote = subparsers.add_parser(
        "promote-admin",
        help="Promote an existing registered user account to administrator.",
    )
    promote.add_argument("email", help="Email address of an existing registered user")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "promote-admin":
        if SessionLocal is None:
            print(
                "Error: DATABASE_URL is not configured. Set it in backend/.env first.",
                file=sys.stderr,
            )
            return 1
        with SessionLocal() as db:
            ok, message = promote_admin(db, args.email)
        print(message, file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
