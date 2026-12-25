"""Local preview server with HTTP range support (Safari needs it to play and seek video).

  python -m pipeline.site.serve kathaverse [port]     # http://localhost:8790
"""
from __future__ import annotations

import os
import re
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RANGE = re.compile(r"bytes=(\d*)-(\d*)$")


def parse_range(header: str, size: int) -> tuple[int, int] | None:
    """(start, end) inclusive, or None if the header can't be served."""
    m = RANGE.match(header.strip())
    if not m or (not m.group(1) and not m.group(2)):
        return None
    if m.group(1):
        start = int(m.group(1))
        end = int(m.group(2)) if m.group(2) else size - 1
    else:                                   # "bytes=-500": the last 500 bytes
        start, end = max(size - int(m.group(2)), 0), size - 1
    end = min(end, size - 1)
    return (start, end) if start <= end else None


class RangeHandler(SimpleHTTPRequestHandler):
    def send_head(self):
        header = self.headers.get("Range")
        path = self.translate_path(self.path)
        if not header or not os.path.isfile(path):
            return super().send_head()
        size = os.path.getsize(path)
        rng = parse_range(header, size)
        if rng is None:
            self.send_error(416, "Range Not Satisfiable")
            return None
        start, end = rng
        f = open(path, "rb")
        f.seek(start)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        self._remaining = end - start + 1
        return f

    def copyfile(self, source, outputfile):
        remaining = getattr(self, "_remaining", None)
        if remaining is None:
            return super().copyfile(source, outputfile)
        try:
            while remaining > 0:
                chunk = source.read(min(1 << 16, remaining))
                if not chunk:
                    break
                outputfile.write(chunk)
                remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass                             # the browser cancelled a request while seeking
        finally:
            self._remaining = None

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        super().end_headers()

    def log_message(self, *args):
        pass


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    channel = argv[0] if argv else "kathaverse"
    port = int(argv[1]) if len(argv) > 1 else 8790
    root = Path(__file__).resolve().parents[2] / "site" / channel
    srv = ThreadingHTTPServer(("127.0.0.1", port), partial(RangeHandler, directory=str(root)))
    print(f"Serving {root} at http://localhost:{port}  (Ctrl+C to stop)", flush=True)
    srv.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
