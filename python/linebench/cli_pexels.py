#!/usr/bin/env python3
import argparse
import os
import yaml
from pathlib import Path

from linebench.data.paths import default_datasets_root
from linebench.data.pexels import pexels_download_category

DEFAULT_CATEGORIES = [
    "still life",
    "group",
    "city",
    "architecture",
    "nature",
    "friends",
    "bars",
]


def main():
    parser = argparse.ArgumentParser(description="Download Pexels categories to ~/datasets")
    parser.add_argument("--categories", help="YAML file with a list of categories", default=None)
    parser.add_argument("--per-page", type=int, default=40)
    parser.add_argument("--max-items", type=int, default=50)
    args = parser.parse_args()

    out_root = default_datasets_root()
    out_root.mkdir(parents=True, exist_ok=True)

    categories = DEFAULT_CATEGORIES
    if args.categories:
        with open(args.categories, "r") as f:
            categories = yaml.safe_load(f) or DEFAULT_CATEGORIES

    for cat in categories:
        pexels_download_category(cat, per_page=args.per_page, max_items=args.max_items, out_root=out_root)


if __name__ == "__main__":
    main()
