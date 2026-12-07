import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config import (
    HEADERS,
    REQUEST_TIMEOUT,
    RETRY_ALLOWED_METHODS,
    RETRY_BACKOFF_FACTOR,
    RETRY_STATUS_FORCELIST,
    RETRY_TOTAL,
)

session = requests.Session()
adapter = HTTPAdapter(
    max_retries=Retry(
        total=RETRY_TOTAL,
        backoff_factor=RETRY_BACKOFF_FACTOR,
        status_forcelist=RETRY_STATUS_FORCELIST,
        allowed_methods=RETRY_ALLOWED_METHODS,
        raise_on_status=False,
        respect_retry_after_header=False,
    )
)
session.mount("https://", adapter)
session.mount("http://", adapter)


def get(url, *, params=None, headers=HEADERS, timeout=REQUEST_TIMEOUT):
    # No raise_for_status here on purpose: callers keep their own status handling.
    return session.get(url, params=params, headers=headers, timeout=timeout)
