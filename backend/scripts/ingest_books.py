import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.core.database import session_scope
from app.services.ingest_service import IngestService


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest Goodreads books into PostgreSQL and build embeddings")
    parser.add_argument("--dataset-dir", default="dataset", help="Path to dataset directory")
    parser.add_argument(
        "--limit-per-file",
        type=int,
        default=2000,
        help="Maximum rows per books file. Use 0 to process full file",
    )
    parser.add_argument("--batch-size", type=int, default=256, help="Database + embedding batch size")
    parser.add_argument(
        "--only-files",
        nargs="*",
        default=None,
        help="Specific book files to ingest, e.g. goodreads_books_romance.json",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    limit = args.limit_per_file if args.limit_per_file and args.limit_per_file > 0 else None

    service = IngestService(dataset_dir=Path(args.dataset_dir))
    with session_scope() as db:
        report = service.ingest(
            db,
            limit_per_file=limit,
            batch_size=args.batch_size,
            only_files=args.only_files,
        )

    print("Ingest completed")
    print(f"processed={report.processed}")
    print(f"inserted_or_updated={report.inserted_or_updated}")
    print(f"skipped={report.skipped}")


if __name__ == "__main__":
    main()
