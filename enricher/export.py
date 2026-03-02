"""Export enriched data to formatted Excel."""

import logging
import os
from datetime import datetime

import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

logger = logging.getLogger(__name__)


def save_excel(df: pd.DataFrame, output_dir: str, filename: str) -> str:
    """Save enriched data to a formatted Excel workbook.

    Args:
        df: Enriched DataFrame.
        output_dir: Directory for output files.
        filename: Excel filename.

    Returns:
        Full path to saved file.
    """
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, filename)

    # Column order for the output
    display_cols = [
        "company_name", "contact_name", "email", "website",
        "description", "about", "wikipedia_url", "logo_url",
        "site_title", "enrichment_score",
    ]
    # Only include columns that exist
    cols = [c for c in display_cols if c in df.columns]
    export_df = df[cols].copy()

    # Rename for readability
    col_names = {
        "company_name": "Company",
        "contact_name": "Contact",
        "email": "Email",
        "website": "Website",
        "description": "Description",
        "about": "About",
        "wikipedia_url": "Wikipedia",
        "logo_url": "Logo URL",
        "site_title": "Site Title",
        "enrichment_score": "Data Score",
    }
    export_df = export_df.rename(columns=col_names)

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        export_df.to_excel(writer, sheet_name="Enriched Leads", index=False)
        wb = writer.book
        ws = wb["Enriched Leads"]

        # Style header row
        header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True, size=11)
        thin_border = Border(
            bottom=Side(style="thin", color="CCCCCC"),
        )

        for col_idx in range(1, len(cols) + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        # Style data rows
        for row_idx in range(2, len(export_df) + 2):
            for col_idx in range(1, len(cols) + 1):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.border = thin_border
                cell.alignment = Alignment(vertical="top", wrap_text=True)

        # Auto-width columns (with max cap)
        for col_idx in range(1, len(cols) + 1):
            col_letter = get_column_letter(col_idx)
            max_len = max(
                len(str(ws.cell(row=r, column=col_idx).value or ""))
                for r in range(1, len(export_df) + 2)
            )
            ws.column_dimensions[col_letter].width = min(max_len + 4, 50)

        # Freeze top row
        ws.freeze_panes = "A2"

        # Add summary sheet
        summary_ws = wb.create_sheet("Summary")
        summary_data = [
            ["Lead Enrichment Summary", ""],
            ["", ""],
            ["Total Leads", len(df)],
            ["Websites Found", df["website"].notna().sum()],
            ["Descriptions Found", df["description"].notna().sum()],
            ["Wikipedia Articles", df["wikipedia_url"].notna().sum()],
            ["Generated", datetime.now().strftime("%Y-%m-%d %H:%M")],
        ]
        for row_idx, (label, value) in enumerate(summary_data, 1):
            summary_ws.cell(row=row_idx, column=1, value=label).font = Font(bold=True)
            summary_ws.cell(row=row_idx, column=2, value=value)
        summary_ws.column_dimensions["A"].width = 25
        summary_ws.column_dimensions["B"].width = 20

    logger.info("Saved Excel: %s (%d leads)", path, len(df))
    return path


def save_log(log_entries: list[str], output_dir: str, filename: str) -> str:
    """Save processing log to text file.

    Args:
        log_entries: List of log line strings.
        output_dir: Directory for output files.
        filename: Log filename.

    Returns:
        Full path to saved file.
    """
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, filename)
    with open(path, "w") as f:
        f.write(f"Lead Enrichment Processing Log\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 50 + "\n\n")
        f.write("\n".join(log_entries))
    logger.info("Saved log: %s", path)
    return path
