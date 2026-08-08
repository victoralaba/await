#!/usr/bin/env python3
"""
Fetches Cloudflare R2 documentation pages as Markdown and saves them locally
for use as a Claude Code skill/reference file.

Usage:
    python fetch_r2_docs.py
    python fetch_r2_docs.py --output-dir ./docs/r2
    python fetch_r2_docs.py --single-file
"""

import argparse
import time
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    print("requests not installed. Run: pip install requests")
    sys.exit(1)


DOCS = [
    {
        "title": "Authentication",
        "url": "https://developers.cloudflare.com/r2/api/tokens/index.md",
        "slug": "authentication",
    },
    {
        "title": "S3 API Compatibility",
        "url": "https://developers.cloudflare.com/r2/api/s3/api/index.md",
        "slug": "s3-api-compatibility",
    },
    {
        "title": "Presigned URLs",
        "url": "https://developers.cloudflare.com/r2/api/s3/presigned-urls/index.md",
        "slug": "presigned-urls",
    },
    {
        "title": "Configure CORS",
        "url": "https://developers.cloudflare.com/r2/buckets/cors/index.md",
        "slug": "cors",
    },
    {
        "title": "Public Buckets",
        "url": "https://developers.cloudflare.com/r2/buckets/public-buckets/index.md",
        "slug": "public-buckets",
    },
    {
        "title": "Create New Buckets",
        "url": "https://developers.cloudflare.com/r2/buckets/create-buckets/index.md",
        "slug": "create-buckets",
    },
    {
        "title": "Upload Objects",
        "url": "https://developers.cloudflare.com/r2/objects/upload-objects/index.md",
        "slug": "upload-objects",
    },
    {
        "title": "boto3",
        "url": "https://developers.cloudflare.com/r2/examples/aws/boto3/index.md",
        "slug": "boto3",
    },
    {
        "title": "Error Codes",
        "url": "https://developers.cloudflare.com/r2/api/error-codes/index.md",
        "slug": "error-codes",
    },
    {
        "title": "Limits",
        "url": "https://developers.cloudflare.com/r2/platform/limits/index.md",
        "slug": "limits",
    },
]


def fetch_page(url: str, retries: int = 3, delay: float = 1.0) -> str:
    headers = {"Accept": "text/markdown", "User-Agent": "calyphant-doc-scraper/1.0"}
    for attempt in range(retries):
        try:
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            if attempt < retries - 1:
                print(f"  Retry {attempt + 1}/{retries - 1} after error: {e}")
                time.sleep(delay * (attempt + 1))
            else:
                raise


def save_separate(docs: list[dict], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    for doc in docs:
        print(f"Fetching: {doc['title']}...")
        try:
            content = fetch_page(doc["url"])
            out_path = output_dir / f"{doc['slug']}.md"
            out_path.write_text(content, encoding="utf-8")
            print(f"  Saved → {out_path}")
        except Exception as e:
            print(f"  FAILED: {e}")
        time.sleep(0.5)  # be polite


def save_single(docs: list[dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sections = []

    for doc in docs:
        print(f"Fetching: {doc['title']}...")
        try:
            content = fetch_page(doc["url"])
            header = f"# {doc['title']}\n\nSource: {doc['url']}\n\n---\n\n"
            sections.append(header + content)
            print(f"  OK")
        except Exception as e:
            print(f"  FAILED: {e}")
            sections.append(f"# {doc['title']}\n\n> ERROR: Could not fetch — {e}\n")
        time.sleep(0.5)

    divider = "\n\n---\n\n"
    preamble = (
        "# Cloudflare R2 Documentation — Calyph-ant Reference\n\n"
        "Fetched pages: " + ", ".join(d["title"] for d in docs) + "\n\n"
        "---\n\n"
    )
    output_path.write_text(preamble + divider.join(sections), encoding="utf-8")
    print(f"\nSaved all → {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch Cloudflare R2 docs as Markdown for local Claude agent use."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("./docs/r2"),
        help="Directory to save individual .md files (default: ./docs/r2)",
    )
    parser.add_argument(
        "--single-file",
        action="store_true",
        help="Concatenate all pages into one file instead of saving separately",
    )
    parser.add_argument(
        "--single-file-path",
        type=Path,
        default=Path("./docs/r2-reference.md"),
        help="Output path when using --single-file (default: ./docs/r2-reference.md)",
    )
    args = parser.parse_args()

    print(f"Fetching {len(DOCS)} R2 documentation pages...\n")

    if args.single_file:
        save_single(DOCS, args.single_file_path)
    else:
        save_separate(DOCS, args.output_dir)

    print("\nDone.")


if __name__ == "__main__":
    main()
