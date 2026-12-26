# -*- coding: utf-8 -*-
"""What more than one test file needs."""

import functools
import http.server
import threading
import types

import pytest


@pytest.fixture
def web(tmp_path):
    """A folder served from this machine: its `folder`, its `url`, and `asked`,
    the last part of every address asked for."""
    out = types.SimpleNamespace(folder=tmp_path / "web", asked=[])
    out.folder.mkdir()

    class Handler(http.server.SimpleHTTPRequestHandler):
        """Keeps a list instead of printing one."""

        def log_message(self, *args):
            """Called once for each answer."""
            out.asked.append(self.path.rsplit("/", 1)[-1])

    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(Handler, directory=str(out.folder)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    out.url = "http://127.0.0.1:%d" % server.server_port
    yield out
    server.shutdown()
    server.server_close()
