"""Generate SHA-256 hash for the trusted merchant database."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import config
from src.security.integrity_checker import compute_file_sha256


def main() -> None:
    csv_path = config.MERCHANT_DB_PATH
    hash_path = config.MERCHANT_DB_HASH_PATH

    if not csv_path.is_file():
        raise FileNotFoundError(f"Merchant database not found: {csv_path}")

    digest = compute_file_sha256(csv_path)
    hash_path.parent.mkdir(parents=True, exist_ok=True)
    hash_path.write_text(f"{digest}\n", encoding="utf-8")
    print(f"Saved SHA-256 hash to {hash_path}")
    print(digest)


if __name__ == "__main__":
    main()
