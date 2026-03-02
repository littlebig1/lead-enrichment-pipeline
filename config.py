"""Configuration defaults for the lead enrichment pipeline."""

INPUT_FILE = "sample_input/leads.csv"
OUTPUT_DIR = "sample_output"
OUTPUT_FILENAME = "enriched_leads.xlsx"
LOG_FILENAME = "processing_log.txt"

# API endpoints (all free, no keys required)
WIKIPEDIA_API = "https://en.wikipedia.org/api/rest_v1/page/summary"
CLEARBIT_LOGO_API = "https://logo.clearbit.com"
MICROLINK_API = "https://api.microlink.io"

# Rate limiting
REQUEST_DELAY = 0.3  # seconds between API calls
TIMEOUT = 15  # seconds per request
MAX_RETRIES = 2
