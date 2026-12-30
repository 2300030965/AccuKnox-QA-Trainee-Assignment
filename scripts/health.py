import argparse
from http.client import HTTPException
from urllib.request import urlopen


def check(url, timeout=5):
    if not url.lower().startswith(("http://", "https://")):
        return False, "Expected HTTP or HTTPS"
    try:
        with urlopen(url, timeout=timeout) as response:
            return 200 <= response.status < 300, f"HTTP {response.status}"
    except (OSError, HTTPException, ValueError) as error:
        return False, str(error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--timeout", type=int, default=5)
    args = parser.parse_args()
    if args.timeout < 1:
        parser.error("Timeout must be positive")
    ok, detail = check(args.url, args.timeout)
    print("UP" if ok else "DOWN", detail)
    raise SystemExit(0 if ok else 1)
