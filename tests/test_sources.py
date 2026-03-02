"""Tests for enrichment sources."""

from enricher.sources import get_clearbit_logo_url, resolve_domain


def test_clearbit_logo_url():
    url = get_clearbit_logo_url("stripe.com")
    assert url == "https://logo.clearbit.com/stripe.com"


def test_clearbit_logo_url_none():
    assert get_clearbit_logo_url(None) is None


def test_resolve_domain_known():
    # google.com should always resolve
    domain = resolve_domain("Google")
    assert domain == "google.com"


def test_resolve_domain_unknown():
    domain = resolve_domain("xyznonexistent12345")
    assert domain is None
