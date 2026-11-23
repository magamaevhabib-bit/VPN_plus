"""Local Remnawave PoC. Own generated lab state only; never reads .env/secrets/."""

from pathlib import Path
import argparse
import base64
import json
import os
import secrets
import subprocess
import sys
from datetime import datetime, timezone

from local_db import ROOT, compose_command, ensure_local_engine, run

sys.path.insert(0, str(ROOT / "backend"))
from vpnplus.remnawave import UrllibTransport, PanelError, ContractError

STATE_DIR = ROOT / "runtime/lab"
STATE = STATE_DIR / "state.json"
TLS = STATE_DIR / "tls"
ORIGIN = "https://localhost:13443"
CONTROL = ["billing-db", "remnawave-db", "remnawave-valkey", "remnawave"]
NODES = ["node-a", "node-b"]


def save_state(data):
    if STATE.is_symlink() or STATE_DIR.is_symlink():
        raise RuntimeError("Refusing symlinked lab state")
    STATE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(STATE_DIR, 0o700)
    temporary = STATE.with_suffix(".tmp")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as stream:
        json.dump(data, stream)
    os.replace(temporary, STATE)
    os.chmod(STATE, 0o600)


def state():
    if STATE.is_symlink() or STATE_DIR.is_symlink():
        raise RuntimeError("Refusing symlinked lab state")
    if STATE.exists():
        if STATE.stat().st_mode & 0o077:
            raise RuntimeError("Lab state permissions must be 0600")
        data = json.loads(STATE.read_text())
        if data.get("origin") != ORIGIN:
            raise RuntimeError("Unexpected lab origin")
        return data
    data = {
        "origin": ORIGIN, "admin_username": "vpnplus_lab_admin",
        "admin_password": "Vp1" + secrets.token_urlsafe(30),
        "app_secret": secrets.token_hex(32), "rw_db_password": secrets.token_hex(24),
        "billing_db_password": secrets.token_hex(24), "metrics_password": secrets.token_hex(24),
        "node_secret": "",
    }
    save_state(data)
    return data


def environment(data):
    env = os.environ.copy()
    env.update({
        "VPNPLUS_LAB_APP_SECRET": data["app_secret"],
        "VPNPLUS_LAB_RW_DB_PASSWORD": data["rw_db_password"],
        "VPNPLUS_LAB_BILLING_DB_PASSWORD": data["billing_db_password"],
        "VPNPLUS_LAB_METRICS_PASSWORD": data["metrics_password"],
        "VPNPLUS_LAB_NODE_SECRET": data.get("node_secret", ""),
    })
    return env


def command():
    return compose_command() + [
        "--env-file", "/dev/null", "--project-directory", str(ROOT),
        "--project-name", "vpnplus_lab", "--file", str(ROOT / "infra/compose.lab.json"),
    ]


def checked(args, data, *, timeout=30):
    result = run(args, env=environment(data), capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        # No resolved config, payload, bearer token or container environment in output.
        message = (result.stderr or result.stdout)[-1500:]
        for value in data.values():
            if isinstance(value, str) and len(value) > 8:
                message = message.replace(value, "[redacted]")
        raise RuntimeError("Local lab command failed: " + message)
    return result.stdout.strip()


def init_tls(data):
    if TLS.is_symlink():
        raise RuntimeError("Refusing symlinked TLS directory")
    TLS.mkdir(parents=True, exist_ok=True, mode=0o700)
    certificate, key = TLS / "server.crt", TLS / "server.key"
    if not certificate.exists() or not key.exists():
        checked([
            "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "30",
            "-config", str(ROOT / "infra/lab/tls.cnf"), "-keyout", str(key), "-out", str(certificate),
        ], data)
        os.chmod(key, 0o600)
        os.chmod(certificate, 0o644)


def validate_compose(data):
    checked(command() + ["--profile", "nodes", "config", "--quiet"], data)


def start(data):
    ensure_local_engine()
    init_tls(data)
    compose = command()
    checked(compose + ["up", "--detach", "--wait", *CONTROL], data, timeout=300)
    # docker cp works with Colima --mount none; TLS is not baked into a distributable image.
    checked(compose + ["create", "--force-recreate", "--no-deps", "edge"], data, timeout=60)
    container = checked(compose + ["ps", "--all", "--quiet", "edge"], data)
    if not container or not all(c in "0123456789abcdef" for c in container):
        raise RuntimeError("Cannot identify local edge container")
    checked(["docker", "cp", str(ROOT / "infra/lab/nginx.conf"), container + ":/etc/nginx/conf.d/default.conf"], data)
    checked(["docker", "cp", str(TLS), container + ":/etc/nginx/tls"], data)
    checked(compose + ["up", "--detach", "--no-recreate", "--wait", "edge"], data, timeout=60)
    print("Local control services started. HTTPS origin: " + ORIGIN)
    print("Node profile is not started; billing migrations and VPN traffic remain separate checks.")


def bootstrap(data):
    ensure_local_engine()
    if not (TLS / "server.crt").is_file():
        raise RuntimeError("Run lab-up before bootstrap")
    transport = UrllibTransport(ORIGIN, None, ca_file=str(TLS / "server.crt"))
    status = transport.send("GET", "/api/auth/status").get("response", {})
    if type(status.get("isRegisterAllowed")) is not bool:
        raise ContractError("Unknown auth status contract")
    action = "register" if status["isRegisterAllowed"] else "login"
    response = transport.send("POST", "/api/auth/" + action, {
        "username": data["admin_username"], "password": data["admin_password"],
    }).get("response", {})
    token = response.get("accessToken")
    if not isinstance(token, str) or not token:
        raise ContractError("Auth did not return an access token")
    transport.token = token
    payload = transport.send("GET", "/api/keygen").get("response", {}).get("secretKey")
    if not isinstance(payload, str):
        raise ContractError("Node payload missing")
    try:
        decoded = json.loads(base64.b64decode(payload, validate=True))
        required = {"caCertPem", "jwtPublicKey", "nodeCertPem", "nodeKeyPem"}
        if not required.issubset(decoded) or any(not isinstance(decoded[k], str) or not decoded[k] for k in required):
            raise ValueError()
    except (ValueError, TypeError):
        raise ContractError("Invalid node certificate payload") from None
    data["node_secret"] = payload
    save_state(data)
    print("Local admin initialized/authenticated; node certificate payload stored with mode 0600.")
    print("No admin password, token or private key was printed. Node/profile registration is a separate PoC task.")


def verify(data):
    ensure_local_engine()
    compose = command()
    results = []
    for node in NODES:
        args = compose + ["--profile", "nodes", "exec", "--no-TTY", node]
        target = checked(args + ["readlink", "-f", "/usr/local/bin/rw-core"], data)
        version = checked(args + ["/usr/local/bin/rw-core", "version"], data).splitlines()[0]
        sha256 = checked(args + ["sha256sum", "/usr/local/bin/rw-core"], data).split()[0]
        if target != "/usr/local/bin/xray" or "26.10.31" not in version:
            raise RuntimeError("Runtime core differs from the selected bundled Xray")
        results.append({"node": node, "core_target": target, "core_version": version, "core_sha256": sha256})
    images = []
    definition = json.loads((ROOT / "infra/compose.lab.json").read_text())
    for service in sorted(definition["services"]):
        container = checked(compose + ["--profile", "nodes", "ps", "--all", "--quiet", service], data)
        if not container or not all(c in "0123456789abcdef" for c in container):
            raise RuntimeError("Missing actual lab container")
        image_id = json.loads(checked(["docker", "container", "inspect", "--format", "{{json .Image}}", container], data))
        configured = json.loads(checked(["docker", "container", "inspect", "--format", "{{json .Config.Image}}", container], data))
        digests = checked(["docker", "image", "inspect", "--format", "{{json .RepoDigests}}", image_id], data)
        parsed = json.loads(digests)
        if not parsed:
            raise RuntimeError("Pulled image has no recorded registry digest")
        images.append({"service": service, "container_id": container, "image_id": image_id, "configured_image": configured, "repo_digests": parsed})
    evidence = {
        "observed_at_utc": datetime.now(timezone.utc).isoformat(), "stand": "vpnplus_lab",
        "scope": "Actual container image and core version inventory; binary digest recorded, not compared with a trusted upstream digest; not node delivery or tunnel proof",
        "nodes": results, "images": images,
    }
    destination = ROOT / "reports/lab-runtime.json"
    destination.write_text(json.dumps(evidence, indent=2) + "\n")
    print("PASS: runtime path/version inventory saved; trusted binary digest and tunnel checks are separate gates")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["config", "init", "up", "bootstrap", "nodes-up", "verify", "down"])
    action = parser.parse_args().action
    if action == "config":
        # No state file or keys needed for static config parsing.
        dummy = dict(app_secret="config-only", rw_db_password="config-only", billing_db_password="config-only", metrics_password="config-only", node_secret="")
        validate_compose(dummy)
        print("PASS: local lab Compose parsed; profiles and variables resolved without reading .env")
        return 0
    data = state()
    if action == "init":
        init_tls(data)
        print("Local synthetic lab state and TLS initialized; values are not printed.")
        return 0
    validate_compose(data)
    if action == "up":
        start(data)
    elif action == "bootstrap":
        bootstrap(data)
    elif action == "nodes-up":
        ensure_local_engine()
        if not data.get("node_secret"):
            raise RuntimeError("Run lab-bootstrap before starting real nodes; random SECRET_KEY is invalid")
        checked(command() + ["--profile", "nodes", "up", "--detach", "--wait", *NODES], data, timeout=300)
        print("Node containers started; panel/profile registration and tunnel tests remain pending.")
    elif action == "verify":
        verify(data)
    elif action == "down":
        ensure_local_engine()
        checked(command() + ["--profile", "nodes", "down"], data, timeout=60)
        print("Local lab stopped; persistent volumes preserved.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, OSError, ValueError, subprocess.TimeoutExpired, PanelError, ContractError):
        # Exception text from SSL, remote payload or a command may carry secret material.
        print("BLOCKED: local lab operation failed; check runtime availability and docs/LOCAL_LAB.md.", file=sys.stderr)
        sys.exit(2)
