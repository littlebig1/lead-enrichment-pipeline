"""Data enrichment sources — Wikipedia, DNS lookup, Microlink."""

import asyncio
import logging
import socket
from typing import Optional

import httpx

import config

logger = logging.getLogger(__name__)


async def fetch_wikipedia_summary(
    client: httpx.AsyncClient,
    company_name: str,
) -> dict:
    """Fetch company summary from Wikipedia REST API.

    Args:
        client: Async HTTP client.
        company_name: Company name to look up.

    Returns:
        Dict with description, extract, and wikipedia_url keys.
    """
    result = {"description": None, "extract": None, "wikipedia_url": None}

    # Try exact name first, then with common suffixes
    queries = [
        company_name,
        f"{company_name} (company)",
        f"{company_name} (software)",
    ]

    for query in queries:
        url = f"{config.WIKIPEDIA_API}/{query.replace(' ', '_')}"
        try:
            await asyncio.sleep(config.REQUEST_DELAY)
            response = await client.get(url, timeout=config.TIMEOUT)
            if response.status_code == 200:
                data = response.json()
                if data.get("type") != "disambiguation":
                    result["description"] = data.get("description", "")
                    extract = data.get("extract", "")
                    result["extract"] = extract[:300] + "..." if len(extract) > 300 else extract
                    result["wikipedia_url"] = data.get("content_urls", {}).get("desktop", {}).get("page")
                    logger.info("Wikipedia hit for '%s' via query '%s'", company_name, query)
                    return result
        except (httpx.RequestError, Exception) as e:
            logger.debug("Wikipedia lookup failed for '%s': %s", query, e)

    logger.warning("No Wikipedia result for '%s'", company_name)
    return result


def resolve_domain(company_name: str) -> Optional[str]:
    """Attempt to resolve the company's likely domain via DNS.

    Args:
        company_name: Company name to derive domain from.

    Returns:
        Domain string if resolvable, None otherwise.
    """
    # Try common TLDs
    clean_name = company_name.lower().replace(" ", "").replace(".", "")
    candidates = [
        f"{clean_name}.com",
        f"{clean_name}.io",
        f"{clean_name}.co",
        f"{clean_name}.dev",
    ]

    for domain in candidates:
        try:
            socket.getaddrinfo(domain, 80, socket.AF_INET, socket.SOCK_STREAM)
            logger.info("DNS resolved: %s -> %s", company_name, domain)
            return domain
        except socket.gaierror:
            continue

    logger.warning("No domain resolved for '%s'", company_name)
    return None


async def fetch_microlink_metadata(
    client: httpx.AsyncClient,
    domain: str,
) -> dict:
    """Fetch site metadata via Microlink API.

    Args:
        client: Async HTTP client.
        domain: Domain to look up.

    Returns:
        Dict with title, site_description, and logo_url keys.
    """
    result = {"title": None, "site_description": None, "logo_url": None}

    if not domain:
        return result

    url = f"{config.MICROLINK_API}?url=https://{domain}"
    try:
        await asyncio.sleep(config.REQUEST_DELAY)
        response = await client.get(url, timeout=config.TIMEOUT)
        if response.status_code == 200:
            data = response.json().get("data", {})
            result["title"] = data.get("title")
            result["site_description"] = data.get("description")
            logo = data.get("logo", {})
            if isinstance(logo, dict):
                result["logo_url"] = logo.get("url")
            logger.info("Microlink metadata fetched for %s", domain)
    except (httpx.RequestError, Exception) as e:
        logger.debug("Microlink lookup failed for %s: %s", domain, e)

    return result


def get_clearbit_logo_url(domain: str) -> Optional[str]:
    """Generate Clearbit logo URL for a domain.

    Args:
        domain: Company domain.

    Returns:
        Logo URL string, or None if no domain.
    """
    if not domain:
        return None
    return f"{config.CLEARBIT_LOGO_API}/{domain}"
