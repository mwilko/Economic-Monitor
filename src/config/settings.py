"""Configuration and settings for Economic Monitor.

Responsible for:
- Environment variable loading
- API credentials
- Indicator definitions
- Application settings
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('.env')
load_dotenv('.env.local', override=True)


class Settings:
    """Central configuration store.

    Attributes:
        fred_api_key: FRED API key from environment
        fred_base_url: FRED API base URL
        cache_ttl: Cache time-to-live in seconds
        data_history_years: Default years of historical data to fetch
    """

    FRED_API_KEY = os.getenv("FRED_API_KEY", "")
    FRED_BASE_URL = "https://api.stlouisfed.org/fred"
    CACHE_TTL = 3600  # 1 hour
    DATA_HISTORY_YEARS = 5

    # FRED Indicator codes
    FRED_INDICATORS = {
        "CPI": "CPIAUCSL",  # Consumer Price Index for All Urban Consumers
        "UNEMPLOYMENT": "UNRATE",  # Unemployment Rate
        "FED_RATE": "FEDFUNDS",  # Federal Funds Effective Rate
        "TREASURY_10Y": "DGS10",  # 10-Year Treasury Constant Maturity Rate
        "TREASURY_2Y": "DGS2",  # 2-Year Treasury Constant Maturity Rate
    }

    @classmethod
    def validate(cls) -> None:
        """Validate that required settings are configured.

        Raises:
            ValueError: If required settings are missing
        """
        if not cls.FRED_API_KEY:
            raise ValueError(
                "FRED_API_KEY environment variable not set. "
                "Please set your FRED API key at https://fred.stlouisfed.org/docs/api/api_key.html"
            )
