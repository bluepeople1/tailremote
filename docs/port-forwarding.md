# Forward ports alongside TailRemote

Run the helper on the viewing computer with Python 3.9+ and OpenSSH.
The host must independently accept SSH connections and permit forwarding.
Use a trusted viewer origin without pairing data. Only the hostname is used.
SSH uses your SSH configuration and credentials. Use -l for the login and
-p for the SSH port if needed. The viewer port (usually 7443) is ignored.

    python3 scripts/tailremote_forward.py https://desk.example:7443 -L 8080:127.0.0.1:80
    python3 scripts/tailremote_forward.py desk.example -R 9000:127.0.0.1:3000
    python3 scripts/tailremote_forward.py desk.example -D 1080

- With -L, open http://127.0.0.1:8080 locally to reach port 80 on the host.
- With -R, open http://127.0.0.1:9000 on the host to reach local port 3000.
- With -D, configure your application to use SOCKS5 at 127.0.0.1 port 1080.
  Enable proxy DNS in the application to resolve names on the host.

Repeat or combine flags in one command. Press Ctrl+C to disconnect.
Closing the viewer leaves this separate SSH session running.

Each rule requests an IPv4 loopback listener. Check server policy before
using -R because sshd GatewayPorts yes can force a wildcard listener.
Other users on the listening computer may access these ports. The SOCKS
listener has no separate authentication. A successful listener setup
does not guarantee that the destination is reachable.
