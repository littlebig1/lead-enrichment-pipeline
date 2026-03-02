"""Core enrichment pipeline — orchestrates data sources."""

import asyncio
import logging
from typing import Optional

import httpx
import pandas as pd

from enricher.sources import (
    fetch_microlink_metadata,
    fetch_wikipedia_summary,
    get_clearbit_logo_url,
    resolve_domain,
)

logger = logging.getLogger(__name__)


async def enrich_single_lead(
    client: httpx.AsyncClient,
    row: dict,
) -> dict:
    """Enrich a single lead with data from all sources.

    Args:
        client: Async HTTP client.
        row: Dict with at least 'company_name' key.

    Returns:
        Enriched dict with all original and new fields.
    """
    company = row.get("company_name", "")
    logger.info("Enriching: %s", company)
    enriched = dict(row)

    # Step 1: DNS domain resolution (sync, fast)
    domain = resolve_domain(company)
    enriched["website"] = f"https://{domain}" if domain else None

    # Step 2: Wikipedia summary
    wiki_data = await fetch_wikipedia_summary(client, company)
    enriched["description"] = wiki_data["description"]
    enriched["about"] = wiki_data["extract"]
    enriched["wikipedia_url"] = wiki_data["wikipedia_url"]

    # Step 3: Microlink site metadata
    micro_data = await fetch_microlink_metadata(client, domain)
    enriched["site_title"] = micro_data["title"]
    if not enriched["description"] and micro_data["site_description"]:
        enriched["description"] = micro_data["site_description"]

    # Step 4: Clearbit logo
    enriched["logo_url"] = get_clearbit_logo_url(domain)

    # Enrichment score
    fields = ["website", "description", "about", "wikipedia_url", "logo_url"]
    filled = sum(1 for f in fields if enriched.get(f))
    enriched["enrichment_score"] = f"{filled}/{len(fields)}"

    return enriched


async def run_pipeline(input_df: pd.DataFrame) -> pd.DataFrame:
    """Run the enrichment pipeline on all leads.

    Args:
        input_df: DataFrame with at minimum a 'company_name' column.

    Returns:
        Enriched DataFrame with additional columns.
    """
    results = []
    async with httpx.AsyncClient(
        headers={"User-Agent": "LeadEnrichmentPipeline/1.0 (portfolio demo)"},
        follow_redirects=True,
    ) as client:
        for _, row in input_df.iterrows():
            enriched = await enrich_single_lead(client, row.to_dict())
            results.append(enriched)

    return pd.DataFrame(results)
