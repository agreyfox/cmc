#!/usr/bin/env python3
"""Minimal web scout tool (non-interactive)."""
import sys
import urllib.request
from html.parser import HTMLParser

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        text = data.strip()
        if text:
            self.parts.append(text)

    def get_text(self):
        return "\n".join(self.parts)


def main():
    if len(sys.argv) < 2:
        print("❌ ErrorCode: Missing URL", file=sys.stderr)
        sys.exit(2)

    url = sys.argv[1]
    try:
        with urllib.request.urlopen(url, timeout=20) as resp:
            html = resp.read().decode("utf-8", errors="replace")
        parser = TextExtractor()
        parser.feed(html)
        print(parser.get_text())
    except Exception as exc:
        print(f"❌ ErrorCode: FetchFailed: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
