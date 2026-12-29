#!/usr/bin/env python3
"""Serve the one-canvas AirPlay32 prototype and its source schematic."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import urlsplit

DOCS = Path(__file__).resolve().parent
DATASHEETS = {
    f'/datasheets/{name}.pdf': DOCS.parent / 'datasheets' / f'{name}.pdf'
    for name in ('tad5242', 'opa1656')
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as output:
        schematic = DOCS.parent / 'AirPlay32.kicad_sch'
        subprocess.run(['kicad-cli', 'sch', 'export', 'svg', '-e', '-n', '-o',
                        output, schematic], check=True)
        plot = (Path(output) / 'AirPlay32.svg').read_bytes()

        class Preview(BaseHTTPRequestHandler):
            def do_GET(self):
                path = urlsplit(self.path).path
                if path == '/':
                    body = (DOCS / 'schematic-flow-prototype.html').read_bytes()
                    kind = 'text/html; charset=utf-8'
                elif path == '/schematic.svg':
                    body, kind = plot, 'image/svg+xml'
                elif path in DATASHEETS:
                    body, kind = DATASHEETS[path].read_bytes(), 'application/pdf'
                else:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header('Content-Type', kind)
                self.send_header('Content-Length', str(len(body)))
                self.send_header('Cache-Control', 'no-cache')
                self.end_headers()
                self.wfile.write(body)

        print(f'Schematic flow prototype: http://localhost:{args.port}', flush=True)
        with ThreadingHTTPServer(('0.0.0.0', args.port), Preview) as server:
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == '__main__':
    main()
