# n8n Equivalent Workflow

This document maps each step of the Python lead enrichment pipeline to its equivalent n8n (or Make.com) nodes. Use this as a blueprint to rebuild the pipeline in a no-code tool.

## Pipeline Flow

```
[Google Sheets Trigger] → [Split In Batches] → [HTTP Request: Wikipedia]
    → [HTTP Request: Microlink] → [Set Fields] → [Google Sheets Update]
```

## Node-by-Node Mapping

### 1. Trigger: Google Sheets (or CSV Read)
- **n8n node:** Google Sheets Trigger / Spreadsheet File node
- **Python equivalent:** `pd.read_csv(input_file)`
- **Config:** Watch for new rows, or read entire sheet on schedule

### 2. Loop: Split In Batches
- **n8n node:** SplitInBatches
- **Python equivalent:** `for _, row in input_df.iterrows()`
- **Config:** Batch size = 1 (process one lead at a time for rate limiting)

### 3. DNS Lookup: Custom Function
- **n8n node:** Code node (JavaScript)
- **Python equivalent:** `resolve_domain()` in `sources.py`
- **Code:** `const dns = require('dns'); // resolve company.com`
- **Note:** n8n doesn't have a native DNS node — use a Code node

### 4. Wikipedia API
- **n8n node:** HTTP Request
- **Python equivalent:** `fetch_wikipedia_summary()` in `sources.py`
- **URL:** `https://en.wikipedia.org/api/rest_v1/page/summary/{{company_name}}`
- **Method:** GET
- **Extract:** `$.description`, `$.extract`, `$.content_urls.desktop.page`

### 5. Microlink API
- **n8n node:** HTTP Request
- **Python equivalent:** `fetch_microlink_metadata()` in `sources.py`
- **URL:** `https://api.microlink.io?url=https://{{domain}}`
- **Method:** GET
- **Extract:** `$.data.title`, `$.data.description`, `$.data.logo.url`

### 6. Clearbit Logo
- **n8n node:** Set node (no API call needed)
- **Python equivalent:** `get_clearbit_logo_url()` in `sources.py`
- **Value:** `https://logo.clearbit.com/{{domain}}`

### 7. Merge Fields
- **n8n node:** Set node
- **Python equivalent:** Dict merge in `enrich_single_lead()`
- **Maps:** Combine all API results into one output row

### 8. Output: Google Sheets Update
- **n8n node:** Google Sheets (Update Row)
- **Python equivalent:** `save_excel()` in `export.py`
- **Config:** Update the original row with enriched columns

## Schedule
- **n8n:** Cron trigger (daily at 9am) or webhook
- **Python:** `crontab -e` → `0 9 * * * python main.py`

## Error Handling
- **n8n:** Use "Continue On Fail" setting on each HTTP Request node
- **Python equivalent:** try/except blocks in `sources.py` that log and return empty dicts
