#!/usr/bin/env python3
"""Lead Enrichment Pipeline — Automatically enrich business leads with company data.

Takes a CSV of company names/contacts and enriches each lead with website,
description, Wikipedia info, and logo URLs using free APIs.
"""

import argparse
import asyncio
import logging
import sys

import pandas as pd
from rich.console import Console
from rich.logging import RichHandler
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

import config
from enricher.export import save_excel, save_log
from enricher.pipeline import run_pipeline

console = Console()


def setup_logging(verbose: bool = False) -> logging.Logger:
    """Configure logging with rich handler and return a capturing handler."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(message)s",
        handlers=[RichHandler(console=console, rich_tracebacks=True, show_time=False)],
    )
    return logging.getLogger(__name__)


class LogCapture(logging.Handler):
    """Captures log records for the processing log file."""

    def __init__(self) -> None:
        super().__init__()
        self.entries: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.entries.append(self.format(record))


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Enrich business leads with company data from free APIs.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Example: python main.py --input leads.csv --output results/",
    )
    parser.add_argument(
        "--input", "-i", type=str, default=config.INPUT_FILE,
        help=f"Input CSV file (default: {config.INPUT_FILE})",
    )
    parser.add_argument(
        "--output", "-o", type=str, default=config.OUTPUT_DIR,
        help=f"Output directory (default: {config.OUTPUT_DIR})",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true",
        help="Enable debug logging",
    )
    return parser.parse_args()


async def run(args: argparse.Namespace) -> None:
    """Main enrichment pipeline."""
    logger = logging.getLogger(__name__)

    # Set up log capture
    capture = LogCapture()
    capture.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
    logging.getLogger().addHandler(capture)

    console.rule("[bold blue]Lead Enrichment Pipeline[/bold blue]")

    # Load input data
    try:
        input_df = pd.read_csv(args.input)
    except FileNotFoundError:
        console.print(f"[red]Input file not found: {args.input}[/red]")
        sys.exit(1)

    console.print(f"Loaded [green]{len(input_df)}[/green] leads from [cyan]{args.input}[/cyan]\n")

    # Run enrichment
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task(f"Enriching {len(input_df)} leads...", total=None)
        enriched_df = await run_pipeline(input_df)
        progress.update(task, description=f"Enriched {len(enriched_df)} leads")

    # Save outputs
    excel_path = save_excel(enriched_df, args.output, config.OUTPUT_FILENAME)
    log_path = save_log(capture.entries, args.output, config.LOG_FILENAME)

    # Display results
    console.print()
    table = Table(title="Enrichment Results", show_lines=True)
    table.add_column("Company", style="cyan", max_width=20)
    table.add_column("Website", style="green", max_width=25)
    table.add_column("Description", max_width=40)
    table.add_column("Score", justify="center", style="bold")

    for _, row in enriched_df.iterrows():
        website = row.get("website") or "—"
        desc = row.get("description") or "—"
        if len(str(desc)) > 40:
            desc = str(desc)[:37] + "..."
        score = row.get("enrichment_score", "—")
        table.add_row(row["company_name"], str(website), str(desc), str(score))

    console.print(table)
    console.print()

    # Summary stats
    total = len(enriched_df)
    websites = enriched_df["website"].notna().sum()
    descs = enriched_df["description"].notna().sum()
    wikis = enriched_df["wikipedia_url"].notna().sum()

    console.rule("[bold green]Summary[/bold green]")
    console.print(f"  Leads processed: [green]{total}[/green]")
    console.print(f"  Websites found:  [green]{websites}/{total}[/green]")
    console.print(f"  Descriptions:    [green]{descs}/{total}[/green]")
    console.print(f"  Wikipedia links: [green]{wikis}/{total}[/green]")
    console.print()
    console.print(f"  Excel:  [cyan]{excel_path}[/cyan]")
    console.print(f"  Log:    [cyan]{log_path}[/cyan]")


def main() -> None:
    """Entry point."""
    args = parse_args()
    setup_logging(args.verbose)
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
