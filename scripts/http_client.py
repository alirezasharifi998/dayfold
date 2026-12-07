import requests

from config import HEADERS, REQUEST_TIMEOUT

session = requests.Session()


def get(url, *, params=None, headers=HEADERS, timeout=REQUEST_TIMEOUT):
    # No raise_for_status here on purpose: callers keep their own status handling.
    return session.get(url, params=params, headers=headers, timeout=timeout)
