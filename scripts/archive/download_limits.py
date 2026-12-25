"""Shared per-attachment limits for private archives."""

import os
import sys
from dataclasses import dataclass
from email.message import Message

from tqdm import tqdm

REQUEST_INTERVAL = 1.0 if os.getenv("PIONEER_COMBINED_SYNC") else 0.5


class RateLimited(Exception):
    """Stop this source without retrying when a server requests a cooldown."""


def check_rate_limit(response):
    if response.status_code == 429:
        response.close()
        raise RateLimited(
            "HTTP 429. Stopping this source without retrying. Try again later."
        )


class Excluded(Exception):
    """Intentional skip, not a transfer failure."""


@dataclass
class Limits:
    max_mb: int = 256
    include_mp4: bool = False
    excluded: int = 0

    def blocks_name(self, name):
        return not self.include_mp4 and name.rstrip().lower().endswith(".mp4")

    def check(self, name, size=None, mime=""):
        if self.blocks_name(name) or (
            not self.include_mp4
            and mime.lower().split(";")[0].strip() in {"video/mp4", "application/mp4"}
        ):
            raise Excluded("MP4")
        if self.max_mb and size is not None and size > self.max_mb * 1_000_000:
            raise Excluded(f"over {self.max_mb} MB")

    def check_headers(self, response, name):
        headers = Message()
        headers["Content-Disposition"] = response.headers.get("Content-Disposition", "")
        length = response.headers.get("Content-Length", "")
        self.check(
            headers.get_filename() or name,
            int(length) if length.isdigit() else None,
            response.headers.get("Content-Type", ""),
        )

    def report(self, name, reason):
        self.excluded += 1
        tqdm.write(f"Skipping {name} ({reason})", file=sys.stderr)


def parse_args(parser):
    parser.add_argument(
        "--include-mp4",
        action="store_true",
        help="allow MP4 files subject to the size limit",
    )
    parser.add_argument(
        "--max-file-mb",
        type=int,
        default=256,
        help="per-file cap in MB (default 256, 0 disables)",
    )
    args = parser.parse_args()
    if args.max_file_mb < 0:
        parser.error("--max-file-mb must be nonnegative")
    return args
