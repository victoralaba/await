#!/usr/bin/env python3
"""
fetch_flutterwave_docs.py
─────────────────────────
Pulls every Flutterwave doc and API reference page listed in AGENTS.md
and saves them locally as Markdown files, preserving directory structure.

Usage:
    python fetch_flutterwave_docs.py [--out ./flutterwave_docs] [--delay 0.5]

Output layout:
    flutterwave_docs/
        docs/
            getting-started.md
            authentication.md
            ...
        reference/
            customers_list.md
            charges_post.md
            ...
        index.md          ← local copy of AGENTS.md with updated links
"""

import argparse
import re
import time
import sys
from pathlib import Path
from urllib.parse import urlparse

try:
    import httpx
except ImportError:
    print("httpx not found. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "httpx", "-q"])
    import httpx


# ── All URLs extracted from AGENTS.md ────────────────────────────────────────

DOCS_URLS = [
    "https://developer.flutterwave.com/docs/getting-started.md",
    "https://developer.flutterwave.com/docs/charging-a-card.md",
    "https://developer.flutterwave.com/docs/making-a-transfer.md",
    "https://developer.flutterwave.com/docs/integration-journey.md",
    "https://developer.flutterwave.com/docs/environments.md",
    "https://developer.flutterwave.com/docs/authentication.md",
    "https://developer.flutterwave.com/docs/api-headers.md",
    "https://developer.flutterwave.com/docs/encryption.md",
    "https://developer.flutterwave.com/docs/common-errors.md",
    "https://developer.flutterwave.com/docs/webhooks.md",
    "https://developer.flutterwave.com/docs/idempotency.md",
    "https://developer.flutterwave.com/docs/testing.md",
    "https://developer.flutterwave.com/docs/best-practices.md",
    "https://developer.flutterwave.com/docs/introduction-1.md",
    "https://developer.flutterwave.com/docs/main-payment-flow.md",
    "https://developer.flutterwave.com/docs/payment-orchestrator-flow.md",
    "https://developer.flutterwave.com/docs/card.md",
    "https://developer.flutterwave.com/docs/mobile-money.md",
    "https://developer.flutterwave.com/docs/pay-with-bank-transfer.md",
    "https://developer.flutterwave.com/docs/ussd.md",
    "https://developer.flutterwave.com/docs/opay.md",
    "https://developer.flutterwave.com/docs/introduction-3.md",
    "https://developer.flutterwave.com/docs/general-transfer-flow.md",
    "https://developer.flutterwave.com/docs/direct-transfer-flow.md",
    "https://developer.flutterwave.com/docs/bank-transfer.md",
    "https://developer.flutterwave.com/docs/mobile-money-1.md",
    "https://developer.flutterwave.com/docs/wallet-to-wallet.md",
    "https://developer.flutterwave.com/docs/stablecoins.md",
    "https://developer.flutterwave.com/docs/settlements.md",
    "https://developer.flutterwave.com/docs/refunds.md",
    "https://developer.flutterwave.com/docs/chargebacks-1.md",
    "https://developer.flutterwave.com/docs/reporting-vat.md",
    "https://developer.flutterwave.com/docs/fintechs.md",
    "https://developer.flutterwave.com/docs/banks-and-ofis.md",
    "https://developer.flutterwave.com/docs/travel-and-hospitality.md",
    "https://developer.flutterwave.com/docs/e-commerce.md",
    "https://developer.flutterwave.com/docs/remittance.md",
    "https://developer.flutterwave.com/docs/telecommunications.md",
    "https://developer.flutterwave.com/docs/managing-instant-loan-disbursements.md",
    "https://developer.flutterwave.com/docs/real-time-fx-conversion.md",
]

REFERENCE_URLS = [
    "https://developer.flutterwave.com/reference/customers_list.md",
    "https://developer.flutterwave.com/reference/customers_create.md",
    "https://developer.flutterwave.com/reference/customers_get.md",
    "https://developer.flutterwave.com/reference/customers_put.md",
    "https://developer.flutterwave.com/reference/customers_search.md",
    "https://developer.flutterwave.com/reference/charges_list.md",
    "https://developer.flutterwave.com/reference/charges_post.md",
    "https://developer.flutterwave.com/reference/charges_get.md",
    "https://developer.flutterwave.com/reference/charges_put.md",
    "https://developer.flutterwave.com/reference/orchestration_direct_charge_post.md",
    "https://developer.flutterwave.com/reference/orchestration_direct_order_post.md",
    "https://developer.flutterwave.com/reference/payment_methods_list.md",
    "https://developer.flutterwave.com/reference/payment_methods_post.md",
    "https://developer.flutterwave.com/reference/payment_methods_get.md",
    "https://developer.flutterwave.com/reference/mobile_networks_get.md",
    "https://developer.flutterwave.com/reference/banks_get.md",
    "https://developer.flutterwave.com/reference/bank_branches_get.md",
    "https://developer.flutterwave.com/reference/bank_account_resolve_post.md",
    "https://developer.flutterwave.com/reference/wallet_account_resolve_post.md",
    "https://developer.flutterwave.com/reference/get_wallet_statement.md",
    "https://developer.flutterwave.com/reference/fetch_currency_wallet_balance.md",
    "https://developer.flutterwave.com/reference/fetch_wallet_balances.md",
    "https://developer.flutterwave.com/reference/direct_transfers_post.md",
    "https://developer.flutterwave.com/reference/transfers_post.md",
    "https://developer.flutterwave.com/reference/transfers_list.md",
    "https://developer.flutterwave.com/reference/transfer_get.md",
    "https://developer.flutterwave.com/reference/transfer_put.md",
    "https://developer.flutterwave.com/reference/transfer_post_retry.md",
    "https://developer.flutterwave.com/reference/transfers_recipients_list.md",
    "https://developer.flutterwave.com/reference/transfers_recipients_create.md",
    "https://developer.flutterwave.com/reference/transfers_recipients_get.md",
    "https://developer.flutterwave.com/reference/transfers_recipients_delete.md",
    "https://developer.flutterwave.com/reference/transfers_senders_list.md",
    "https://developer.flutterwave.com/reference/transfers_senders_create.md",
    "https://developer.flutterwave.com/reference/transfers_senders_get.md",
    "https://developer.flutterwave.com/reference/transfers_senders_delete.md",
    "https://developer.flutterwave.com/reference/transfer_rates_post.md",
    "https://developer.flutterwave.com/reference/transfer_rates_get.md",
    "https://developer.flutterwave.com/reference/settlement_list.md",
    "https://developer.flutterwave.com/reference/settlement_get.md",
    "https://developer.flutterwave.com/reference/chargebacks_list.md",
    "https://developer.flutterwave.com/reference/chargebacks_post.md",
    "https://developer.flutterwave.com/reference/chargebacks_get_by_id.md",
    "https://developer.flutterwave.com/reference/chargeback_put.md",
    "https://developer.flutterwave.com/reference/refunds_list.md",
    "https://developer.flutterwave.com/reference/refunds_post.md",
    "https://developer.flutterwave.com/reference/refunds_get.md",
    "https://developer.flutterwave.com/reference/fees_get.md",
    "https://developer.flutterwave.com/reference/orders_list.md",
    "https://developer.flutterwave.com/reference/orders_post.md",
    "https://developer.flutterwave.com/reference/orders_get.md",
    "https://developer.flutterwave.com/reference/orders_put.md",
    "https://developer.flutterwave.com/reference/virtual_accounts_list.md",
    "https://developer.flutterwave.com/reference/virtual_accounts_post.md",
    "https://developer.flutterwave.com/reference/virtual_account_get.md",
    "https://developer.flutterwave.com/reference/virtual_accounts_put.md",
    "https://developer.flutterwave.com/reference/refund_completed_webhook.md",
]

ALL_URLS = DOCS_URLS + REFERENCE_URLS


# ── Helpers ───────────────────────────────────────────────────────────────────

def url_to_local_path(url: str, out_dir: Path) -> Path:
    """Map a remote URL to a local file path under out_dir."""
    parsed = urlparse(url)
    # parsed.path → e.g. /docs/authentication.md or /reference/charges_post.md
    relative = parsed.path.lstrip("/")   # docs/authentication.md
    return out_dir / relative


def fetch(client: httpx.Client, url: str) -> tuple[int, str]:
    """Return (status_code, text). Never raises on HTTP errors."""
    try:
        r = client.get(url, follow_redirects=True, timeout=20)
        return r.status_code, r.text
    except Exception as exc:
        return 0, str(exc)


def rewrite_links(content: str, base_url: str) -> str:
    """
    Rewrite absolute Flutterwave doc links to relative local paths so the
    local copy is self-contained and cross-linkable.
    
    e.g. https://developer.flutterwave.com/docs/authentication.md
         → ../docs/authentication.md  (when in reference/)
    """
    pattern = re.compile(
        r'https://developer\.flutterwave\.com/(docs|reference)/([^\s\)\"\']+\.md)'
    )
    def replacer(m: re.Match) -> str:
        section, slug = m.group(1), m.group(2)
        return f"../{section}/{slug}"

    return pattern.sub(replacer, content)


def build_local_index(out_dir: Path) -> str:
    """Generate an index.md that links to all locally saved files."""
    lines = [
        "# Flutterwave Docs — Local Index\n",
        "_Generated by fetch_flutterwave_docs.py. Links point to local files._\n",
        "\n## Guides\n",
    ]
    for url in DOCS_URLS:
        slug = urlparse(url).path.split("/")[-1].replace(".md", "")
        local = url_to_local_path(url, out_dir).relative_to(out_dir)
        lines.append(f"- [{slug}]({local})\n")

    lines.append("\n## API Reference\n")
    for url in REFERENCE_URLS:
        slug = urlparse(url).path.split("/")[-1].replace(".md", "")
        local = url_to_local_path(url, out_dir).relative_to(out_dir)
        lines.append(f"- [{slug}]({local})\n")

    return "".join(lines)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Fetch Flutterwave docs locally.")
    parser.add_argument(
        "--out", default="./flutterwave_docs",
        help="Output directory (default: ./flutterwave_docs)"
    )
    parser.add_argument(
        "--delay", type=float, default=0.4,
        help="Seconds to wait between requests (default: 0.4)"
    )
    parser.add_argument(
        "--skip-existing", action="store_true",
        help="Skip files that already exist on disk"
    )
    args = parser.parse_args()

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "docs").mkdir(exist_ok=True)
    (out_dir / "reference").mkdir(exist_ok=True)

    total = len(ALL_URLS)
    ok, skipped, failed = 0, 0, []

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; doc-fetcher/1.0)",
        "Accept": "text/markdown, text/plain, */*",
    }

    with httpx.Client(headers=headers) as client:
        for i, url in enumerate(ALL_URLS, 1):
            dest = url_to_local_path(url, out_dir)

            if args.skip_existing and dest.exists():
                print(f"  [{i:>3}/{total}] SKIP  {dest.relative_to(out_dir)}")
                skipped += 1
                continue

            status, content = fetch(client, url)

            if status == 200:
                content = rewrite_links(content, url)
                dest.write_text(content, encoding="utf-8")
                print(f"  [{i:>3}/{total}] OK    {dest.relative_to(out_dir)}")
                ok += 1
            else:
                reason = f"HTTP {status}" if status else content[:80]
                print(f"  [{i:>3}/{total}] FAIL  {url}  ({reason})")
                failed.append((url, reason))

            if i < total:
                time.sleep(args.delay)

    # Write local index
    index_path = out_dir / "index.md"
    index_path.write_text(build_local_index(out_dir), encoding="utf-8")
    print(f"\n✓ index.md written → {index_path}")

    # Summary
    print(f"\n{'─'*50}")
    print(f"  Total : {total}")
    print(f"  OK    : {ok}")
    print(f"  Skipped: {skipped}")
    print(f"  Failed: {len(failed)}")
    if failed:
        print("\nFailed URLs:")
        for url, reason in failed:
            print(f"  {reason:>10}  {url}")

    print(f"\nDocs saved to: {out_dir}")


if __name__ == "__main__":
    main()
