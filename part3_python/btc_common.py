import argparse, hashlib, json, struct
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
import bitcoin
from bitcoin.rpc import RawProxy

EVIDENCE = Path(__file__).resolve().parent.parent / "evidence"
LAB_DIR = Path.home() / "bitcoin-regtest-mif"


def parser(desc):
    p = argparse.ArgumentParser(description=desc)
    p.add_argument("--network", choices=["regtest", "mainnet"], default="regtest")
    return p


def connect(args, wallet=None):
    bitcoin.SelectParams(args.network)
    cookie = (LAB_DIR / "regtest/.cookie") if args.network == "regtest" else (Path.home() / ".bitcoin/.cookie")
    port = bitcoin.params.RPC_PORT
    path = f"/wallet/{wallet}" if wallet else ""
    url = f"http://{cookie.read_text().strip()}@127.0.0.1:{port}{path}"
    return RawProxy(service_url=url, timeout=30)


def to_sat(btc):
    sat = Decimal(str(btc)) * 100_000_000
    if sat != int(sat):
        raise ValueError(f"{btc} has more than 8 decimals")
    return int(sat)


def sha256d(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def serialize_header(h):
    prev = h.get("previousblockhash", "00" * 32)
    raw = (struct.pack("<I", h["version"] & 0xFFFFFFFF)
           + bytes.fromhex(prev)[::-1]
           + bytes.fromhex(h["merkleroot"])[::-1]
           + struct.pack("<III", h["time"], int(h["bits"], 16), h["nonce"]))
    if len(raw) != 80:
        raise ValueError(f"header is {len(raw)} bytes, expected 80")
    return raw


def block_hash(header):
    return sha256d(header)[::-1].hex()


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def save_json(name, data):
    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / name).write_text(json.dumps(data, indent=2, default=str) + "\n")