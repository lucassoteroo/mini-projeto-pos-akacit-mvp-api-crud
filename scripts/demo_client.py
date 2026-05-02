import time
import sys
import httpx

BASE = "http://127.0.0.1:8000"


def wait_ready(timeout: float = 10.0) -> bool:
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = httpx.get(f"{BASE}/health", timeout=1.0)
            print("health", r.status_code, r.json())
            return True
        except Exception:
            time.sleep(0.3)
    print("server did not become ready", file=sys.stderr)
    return False


def main():
    if not wait_ready():
        sys.exit(1)

    # create a couple of tasks
    for title in ("Demo task 1", "Demo task 2"):
        r = httpx.post(f"{BASE}/tasks", json={"title": title}, timeout=5.0)
        print("POST", r.status_code, r.json())

    # list tasks
    r = httpx.get(f"{BASE}/tasks", timeout=5.0)
    print("LIST", r.status_code)
    print(r.json())


if __name__ == "__main__":
    main()
