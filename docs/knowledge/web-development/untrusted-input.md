---
tags:

- web-development
- security
- llm
- ssrf
- prompt-injection

---

# Untrusted Input: Prompt Injection and SSRF

Two places where text from outside can make your system do something: a model reading it,
and a server fetching it.

## Text shown to a model

A model cannot reliably tell your instructions from text inside your data. When a tool
returns user-written content to an assistant:

- put it under a clearly named field and say in the tool description that it is data,
- strip control and escape characters,
- cap the length.

```python
def clean(value: str, limit: int) -> str:
    return "".join(c for c in value if c.isprintable() or c == "\n").strip()[:limit]

row = {"id": e.id, "amount": e.amount, "untrusted": {"note": clean(e.note, 200)}}
```

!!! warning
    Labelling lowers the risk, it does not remove it. What the assistant is *allowed to
    do* is the real boundary: keep destructive actions behind a confirmation.

## Fetching a URL someone gave you (SSRF)

A server that fetches arbitrary links can be pointed at internal addresses. Checking the
hostname first is not enough if the HTTP client resolves it **again**: a hostile DNS
server can answer with a public address for the check and a private one for the
connection. Connect to the address you validated.

```python
import ipaddress
import socket
from urllib.parse import urlparse

def public_address(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or parsed.port not in (None, 80, 443):
        raise ValueError("only web links")
    found = [ipaddress.ip_address(i[4][0])
             for i in socket.getaddrinfo(parsed.hostname, None, type=socket.SOCK_STREAM)]
    # IPv4-mapped IPv6 reaches the embedded IPv4 host
    if not found or not all((getattr(a, "ipv4_mapped", None) or a).is_global for a in found):
        raise ValueError("not a public address")
    return str(found[0])
```

Then request that IP, keeping the original name for the `Host` header and TLS:

```python
address = public_address(url)
host = urlparse(url).hostname
client.get(
    httpx.URL(url).copy_with(host=address),
    headers={"Host": host},
    extensions={"sni_hostname": host},
)
```

Also:

- follow redirects by hand and check **every hop**,
- limit the download size while streaming, not from `Content-Length` alone,
- treat the declared content type as a first filter only.

## Do not sandbox what you can remove

A feature that needed a model to draw diagrams first had it write plotting code, run in a
sandbox. The model only had to say which boxes and arrows exist. Having it return JSON for
a fixed template means no model text is ever executed. Prefer data plus a trusted renderer;
keep the sandbox as a second layer.

## Related Articles

- [MCP Authorization](mcp-authorization.md)
- [Agent Harness Design for Small Models](../machine-learning/agent-harness-design.md)
