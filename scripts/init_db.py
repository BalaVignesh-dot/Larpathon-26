"""Connect to MongoDB, verify connectivity, and create validators + indexes.

Usage:
    python scripts/init_db.py
"""
import sys

import _bootstrap  # noqa: F401

from app import create_app
from app.database import get_db, ping
from app.database.indexes import INDEXES, ensure_database


def main() -> int:
    try:
        app = create_app(config_overrides={"AUTO_INIT_DB": False})
    except RuntimeError as exc:
        print(f"✗ {exc}", file=sys.stderr)
        return 1
    with app.app_context():
        db = get_db()
        try:
            ping(db)
        except Exception as exc:  # noqa: BLE001
            print(f"✗ Could not reach MongoDB: {exc}", file=sys.stderr)
            print("  Check MONGO_URI in .env and that your IP is allowed in Atlas → Network Access.", file=sys.stderr)
            return 1
        print(f"✓ Connected to database '{db.name}'")
        ensure_database(db, apply_validators=app.config["ENABLE_SCHEMA_VALIDATION"])
        for name in INDEXES:
            print(f"  • {name}: {', '.join(sorted(db[name].index_information()))}")
        print("✓ Validators and indexes are in place.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
