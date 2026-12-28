import contextlib
import io
import runpy
import subprocess
import unittest
from pathlib import Path

script = Path(__file__).resolve().parents[1] / "scripts/tailremote_forward.py"
command = runpy.run_path(str(script))["command"]


class ForwardTests(unittest.TestCase):
    def test_combined(self):
        cmd = command(["https://demo.ts.net:7443/", "-l", "alice", "-p", "2222",
                       "-L", "8080:localhost:80", "-R", "9000:[::1]:3000",
                       "-D", "1080", "-D", "1081"])
        self.assertEqual(cmd[5:], ["-l", "alice", "-p", "2222",
                                  "-L", "127.0.0.1:8080:localhost:80",
                                  "-R", "127.0.0.1:9000:[::1]:3000",
                                  "-D", "127.0.0.1:1080",
                                  "-D", "127.0.0.1:1081", "demo.ts.net"])
        subprocess.run([cmd[0], "-G", "-F", "none", *cmd[1:]],
                       check=True, stdout=subprocess.DEVNULL)

    def test_ipv6(self):
        self.assertEqual(command(["https://[::1]:7443", "-D1080"])[-1], "::1")

    def test_invalid(self):
        for args in [["demo"], ["demo", "-D0"], ["demo", "-D65536"],
                     ["demo", "-L0.0.0.0:8000:localhost:80"],
                     ["demo", "-R8000:localhost:0"], ["https://-oBad", "-D1080"],
                     ["https://demo/?token=x", "-D1080"]]:
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    command(args)
