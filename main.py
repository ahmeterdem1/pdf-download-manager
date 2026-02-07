#! /usr/bin/env python3

import argparse
import subprocess
from pathlib import Path
import sys
import json

FLUSH_ALIASES = ["clear", "reset", "rm", "delete", "del", "flush"]
DOWNLOAD_ALIASES = ["download", "dl", "d"]
LIST_ALIASES = ["show", "ls", "list"]

CONFIG_FILE = Path.home() / ".links_config.json"

DEFAULT_CONFIG = {
    "link_file": str(Path.home() / ".stored_links.txt"),
    "download_dir": str(Path.home() / "downloads"),
    "renamer_cmd": None,  # rename-academic-pdf --format "{title}"
}

def load_config():
    if not CONFIG_FILE.exists():
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)

def save_config(cfg):
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)

def get_paths():
    cfg = load_config()
    return Path(cfg["link_file"]), Path(cfg["download_dir"]), cfg


def ensure_files():
    link_file, download_dir, _ = get_paths()
    link_file.touch(exist_ok=True)
    download_dir.mkdir(parents=True, exist_ok=True)

def read_links():
    link_file, _, _ = get_paths()
    return {line.strip() for line in link_file.read_text().splitlines() if line.strip()}

def write_links(links):
    link_file, _, _ = get_paths()
    link_file.write_text("\n".join(sorted(links)) + "\n")

def add_links(links):
    ensure_files()
    existing = read_links()
    new_links = set(links)

    combined = existing | new_links
    write_links(combined)

    print(f"Added {len(new_links - existing)} new link(s).")

def flush_links():
    ensure_files()
    link_file, _, _ = get_paths()
    link_file.write_text("")
    print("Link file flushed.")

def download_links(rename=False):
    ensure_files()
    links = read_links()

    if not links:
        print("No links to download.")
        return

    _, download_dir, cfg = get_paths()
    before_files = set(download_dir.iterdir())

    for link in links:
        print(f"Downloading: {link}")
        try:
            subprocess.run(
                [
                    "wget",
                    "--content-disposition",
                    "--trust-server-names",
                    "--no-verbose",
                    link,
                ],
                cwd=download_dir,
                check=True
            )
            if rename and cfg.get("renamer_cmd"):
                after_files = set(download_dir.iterdir())
                new_files = after_files - before_files
                for f in new_files:
                    subprocess.run(
                        cfg["renamer_cmd"].split() + [str(f)],
                        check=False
                    )
                before_files = after_files
        except subprocess.CalledProcessError:
            print(f"Failed to download: {link}", file=sys.stderr)

def list_links():
    ensure_files()
    links = read_links()

    if not links:
        print("No stored links.")
        return

    for link in sorted(links):
        print(link)

def main():
    parser = argparse.ArgumentParser(
        description="Persistent link manager with wget downloader"
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # add
    add_parser = subparsers.add_parser("add", help="Add links")
    add_parser.add_argument("links", nargs="+", help="URLs to add")

    # flush
    subparsers.add_parser("flush", help="Remove all stored links", aliases=["clear", "reset", "rm", "delete", "del"])

    # download
    dl_parser = subparsers.add_parser("download", help="Download all links with wget", aliases=["dl", "d"])
    dl_parser.add_argument(
        "--rename",
        action="store_true",
        help="Auto-rename newly downloaded PDFs using external renamer"
    )

    # list
    subparsers.add_parser("list", help="List all stored links", aliases=["show", "ls"])

    config_parser = subparsers.add_parser(
        "config",
        help="Configure paths",
        aliases=["cfg"]
    )
    config_parser.add_argument("--link-file", help="Path to link storage file")
    config_parser.add_argument("--download-dir", help="Path to download directory")
    config_parser.add_argument(
        "--renamer-cmd",
        help="External command used to rename PDFs (called with file path as last argument)"
    )

    args = parser.parse_args()

    if args.command == "add":
        add_links(args.links)
    elif args.command in FLUSH_ALIASES:
        flush_links()
    elif args.command in DOWNLOAD_ALIASES:
        download_links(rename=args.rename)
    elif args.command in LIST_ALIASES:
        list_links()
    elif args.command == "config":
        cfg = load_config()

        if args.link_file:
            cfg["link_file"] = str(Path(args.link_file).expanduser())

        if args.download_dir:
            cfg["download_dir"] = str(Path(args.download_dir).expanduser())

        if args.renamer_cmd:
            cfg["renamer_cmd"] = args.renamer_cmd

        save_config(cfg)
        print("Configuration updated:")
        print(json.dumps(cfg, indent=2))

if __name__ == "__main__":
    main()
