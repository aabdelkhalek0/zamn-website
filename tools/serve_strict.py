#!/usr/bin/env python3
"""Local preview that sends the security headers from scan.py, to prove the site works with them.
Two changes for a local address: no https upgrade, and our own pages may be framed (audit.js needs it)."""
import functools
import http.server
import sys

import scan

H = scan.headers()
H.pop('Strict-Transport-Security')
H['Content-Security-Policy'] = H['Content-Security-Policy'].replace('; upgrade-insecure-requests', '').replace('frame-src ', "frame-src 'self' ")


class Strict(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        for k, v in H.items():
            self.send_header(k, v)
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1])), functools.partial(Strict, directory=str(scan.SITE))).serve_forever()
