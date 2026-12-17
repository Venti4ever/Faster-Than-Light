"""Compare paired HEAD requests through a local HTTP proxy. Python 3.9+."""
import argparse
import http.client as http
from statistics import median
from time import perf_counter

HOST = "www.gstatic.com"
PATH = "/generate_204"


def pair(port, tls):
    kind = http.HTTPSConnection if tls else http.HTTPConnection
    conn = kind("127.0.0.1", port, timeout=6)
    conn.set_tunnel(HOST, 443 if tls else 80)
    try:
        for attempt in (1, 2):
            start = perf_counter()
            conn.request("HEAD", PATH, headers={"Host": HOST})
            sock = conn.sock
            response = conn.getresponse()
            ms = (perf_counter() - start) * 1000
            response.read()
            label = "first" if attempt == 1 else ("reuse" if sock is first else "reconnect")
            yield label, response.status, ms
            first = sock
    except (OSError, http.HTTPException) as exc:
        print("  request failed:", type(exc).__name__)
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", type=int, help="local HTTP or mixed proxy port")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("port must be 1..65535")
    for tls in (False, True):
        print("HTTPS" if tls else "HTTP", HOST, PATH)
        valid = []
        for i in range(1, 4):
            for label, status, ms in pair(args.port, tls):
                ok = status == 204
                print(f"  #{i} {label:9} {status} {ms:7.1f} ms", "OK" if ok else "UNEXPECTED")
                if ok and label == "reuse":
                    valid.append(ms)
        print("  reused 204 median:", f"{median(valid):.1f} ms" if valid else "n/a",
              f"({len(valid)}/3)")


if __name__ == "__main__":
    main()
