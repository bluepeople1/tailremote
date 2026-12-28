"""Forward TCP ports via SSH to the host in a TailRemote viewer URL."""

import argparse
import ipaddress
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit


def host(value):
    if ":" in value:
        if "%" in value:
            raise ValueError("Scoped IPv6 addresses are unsupported")
        return str(ipaddress.IPv6Address(value))
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", value):
        raise ValueError("Invalid hostname")
    return value


def port(value):
    if not re.fullmatch(r"[0-9]{1,5}", value) or not 1 <= int(value) <= 65535:
        raise ValueError("Expected a port between 1 and 65535")
    return str(int(value))


def viewer(value):
    if "://" not in value:
        return host(value)
    url = urlsplit(value)
    if (url.scheme not in ("http", "https") or not url.hostname
            or url.username is not None or url.path not in ("", "/")
            or url.query or url.fragment):
        raise ValueError("Use only the viewer origin, without credentials or tokens")
    if url.port is not None:
        port(str(url.port))
    return host(url.hostname)


def mapping(value):
    listen, _, destination = value.partition(":")
    target, _, service = destination.rpartition(":")
    if target.startswith("[") and target.endswith("]"):
        target = target[1:-1]
    target = host(target)
    if ":" in target:
        target = f"[{target}]"
    return f"127.0.0.1:{port(listen)}:{target}:{port(service)}"


def command(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("viewer", help="Viewer origin or SSH host")
    parser.add_argument("-l", "--user")
    parser.add_argument("-p", "--ssh-port")
    for flag in ("-L", "-R"):
        parser.add_argument(flag, action="append", default=[], metavar="PORT:HOST:PORT")
    parser.add_argument("-D", action="append", default=[], metavar="SOCKS_PORT")
    args = parser.parse_args(argv)
    if not (args.L or args.R or args.D):
        parser.error("Specify at least one of -L, -R or -D")
    ssh = "/usr/bin/ssh" if Path("/usr/bin/ssh").is_file() else "ssh"
    cmd = [ssh, "-N", "-T", "-o", "ExitOnForwardFailure=yes"]
    if args.user:
        if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", args.user):
            parser.error("Invalid SSH user")
        cmd.extend(["-l", args.user])
    try:
        if args.ssh_port is not None:
            cmd.extend(["-p", port(args.ssh_port)])
        for flag, rules in (("-L", args.L), ("-R", args.R)):
            for rule in rules:
                cmd.extend([flag, mapping(rule)])
        for listen in args.D:
            cmd.extend(["-D", "127.0.0.1:" + port(listen)])
        return cmd + [viewer(args.viewer)]
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    try:
        raise SystemExit(subprocess.call(command()))
    except FileNotFoundError:
        raise SystemExit("Install the OpenSSH client and add ssh to PATH")
    except KeyboardInterrupt:
        raise SystemExit(130)
