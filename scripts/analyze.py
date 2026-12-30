import argparse
from collections import Counter
import re

ENTRY = re.compile(r'^(\S+) \S+ \S+ \[[^]]+\] "\S+ (\S+) HTTP/[\d.]+" (\d{3})\b')


def report(lines, top=5):
    clients, pages, codes = Counter(), Counter(), Counter()
    skipped = 0
    for line in lines:
        match = ENTRY.match(line)
        if not match:
            skipped += 1
            continue
        client, target, status = match.groups()
        clients[client] += 1
        pages[target.partition("?")[0]] += 1
        codes[status] += 1
    return dict(requests=sum(codes.values()), skipped=skipped,
                errors_404=codes["404"], statuses=dict(codes),
                pages=pages.most_common(top), clients=clients.most_common(top))


if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser()
    parser.add_argument("log")
    parser.add_argument("--top", type=int, default=5)
    args = parser.parse_args()
    if args.top < 1:
        parser.error("Top must be positive")
    try:
        with open(args.log, encoding="utf-8", errors="replace") as lines:
            print(json.dumps(report(lines, args.top), indent=2))
    except OSError as error:
        parser.error(str(error))
