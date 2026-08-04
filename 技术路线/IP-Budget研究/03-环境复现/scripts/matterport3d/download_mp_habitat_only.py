#!/usr/bin/env python3
"""Download only the authorized Matterport3D Habitat package.

This avoids the official Python 2 script's fall-through into the 1.3 TB raw
release after downloading task data. Access remains governed by MP3D ToU.
"""

import argparse
import sys
import urllib.request
from pathlib import Path

URL = "http://kaldir.vc.cit.tum.de/matterport/v1/tasks/mp3d_habitat.zip"
TOS_URL = "http://kaldir.vc.cit.tum.de/matterport/MP_TOS.pdf"
CHUNK_SIZE = 8 * 1024 * 1024


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download only mp3d_habitat.zip; never download raw scans."
    )
    parser.add_argument("-o", "--out-dir", required=True, type=Path)
    parser.add_argument(
        "--agree-to-tos",
        action="store_true",
        help="Confirm that the requester has signed and agrees to MP3D ToU.",
    )
    args = parser.parse_args()

    if not args.agree_to_tos:
        parser.error(f"Read and agree to the Terms of Use first: {TOS_URL}")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    destination = args.out_dir / "mp3d_habitat.zip"
    partial = destination.with_suffix(".zip.part")
    start = partial.stat().st_size if partial.exists() else 0

    request = urllib.request.Request(URL)
    if start:
        request.add_header("Range", f"bytes={start}-")

    try:
        with urllib.request.urlopen(request) as response:
            if start and response.status != 206:
                print("Server does not support resume; restarting partial download.")
                start = 0
                partial.unlink(missing_ok=True)
                return main()

            total_header = response.headers.get("Content-Length")
            total = start + int(total_header) if total_header else None
            mode = "ab" if start else "wb"
            downloaded = start
            with partial.open(mode) as output:
                while chunk := response.read(CHUNK_SIZE):
                    output.write(chunk)
                    downloaded += len(chunk)
                    if total:
                        print(
                            f"\r{downloaded / 2**30:.2f} / {total / 2**30:.2f} GiB",
                            end="",
                            flush=True,
                        )
                    else:
                        print(
                            f"\r{downloaded / 2**30:.2f} GiB",
                            end="",
                            flush=True,
                        )
    except KeyboardInterrupt:
        print(f"\nPaused. Re-run the same command to resume from {partial}.")
        return 130

    partial.replace(destination)
    print(f"\nSaved: {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
