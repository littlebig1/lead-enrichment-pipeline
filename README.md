# Lead Enrichment Pipeline

**Automatically enrich business leads with company data.**

## The Problem

Your sales team has a spreadsheet of company names, but no context — no websites, no descriptions, no way to prioritize outreach. Manually researching each lead takes hours.

## The Solution

This pipeline takes a simple CSV of company names and automatically enriches each lead with:
- **Company website** (via DNS resolution)
- **Description and summary** (from Wikipedia)
- **Site metadata** (via Microlink API)
- **Company logo** (via Clearbit)
- **Enrichment score** showing data completeness

All using free APIs — no API keys required.

## Quick Start

```bash
pip install -r requirements.txt
python main.py
```

Output appears in `sample_output/enriched_leads.xlsx`.

## Options

```
python main.py --help

Options:
  -i, --input FILE    Input CSV file (default: sample_input/leads.csv)
  -o, --output DIR    Output directory (default: sample_output)
  -v, --verbose       Enable debug logging
```

## Input Format

Simple CSV with a `company_name` column (additional columns are preserved):

```csv
company_name,contact_name,email
Stripe,Jane Smith,jane@example.com
Shopify,John Doe,john@example.com
```

## Sample Output

The pipeline produces a formatted Excel workbook with:

| Sheet | Contents |
|-------|----------|
| Enriched Leads | Full dataset with all original + enriched columns |
| Summary | Processing statistics and data quality metrics |

Each lead gets enriched with:
- Website URL
- Company description
- Detailed "About" summary
- Wikipedia link
- Logo URL
- Data completeness score (e.g., "4/5")

## How It Works

1. **Load** — Reads input CSV with company names
2. **Resolve** — DNS lookup to find company websites
3. **Wikipedia** — Fetches company summary and description
4. **Microlink** — Gets site metadata (title, description, logo)
5. **Clearbit** — Generates logo URL
6. **Score** — Calculates enrichment completeness
7. **Export** — Saves formatted Excel with styled headers

## n8n / Make.com Equivalent

See [`docs/n8n_equivalent.md`](docs/n8n_equivalent.md) for a complete mapping of this pipeline to n8n nodes — useful if you want to rebuild this as a no-code workflow.

## Tech Stack

- **Python 3.10+**
- **httpx** — Async HTTP client
- **pandas** — Data handling
- **openpyxl** — Excel generation with formatting
- **rich** — Terminal output

## APIs Used (All Free, No Keys)

| API | Purpose | Rate Limit |
|-----|---------|------------|
| Wikipedia REST | Company summaries | 200 req/s |
| Microlink | Site metadata | 50 req/day (free tier) |
| Clearbit Logo | Company logos | Unlimited |
| DNS (socket) | Domain resolution | Unlimited |

## License

MIT
