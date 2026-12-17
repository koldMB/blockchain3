import json, math
from decimal import Decimal
from pathlib import Path
from bitcoin.core import CTransaction
from btc_common import EVIDENCE, connect, now, parser, save_json, sha256d, to_sat


def metrics(raw_hex, decoded):
    raw = bytes.fromhex(raw_hex)
    tx = CTransaction.deserialize(raw)
    stripped = CTransaction(tx.vin, tx.vout, tx.nLockTime, tx.nVersion).serialize()
    weight = 3 * len(stripped) + len(raw)
    m = {
        "txid": sha256d(stripped)[::-1].hex(),
        "wtxid": sha256d(raw)[::-1].hex(),
        "size": len(raw),
        "base_size": len(stripped),
        "weight": weight,
        "vsize": math.ceil(weight / 4),
    }
    for ours, theirs in [("txid", "txid"), ("wtxid", "hash"), ("size", "size"),
                         ("weight", "weight"), ("vsize", "vsize")]:
        if m[ours] != decoded[theirs]:
            raise ValueError(f"{ours}: {m[ours]} != node {decoded[theirs]}")
    return m


def show(title, raw_hex, decoded):
    m = metrics(raw_hex, decoded)
    print(f"\n== {title} ==")
    for k, v in m.items():
        print(f"{k}: {v}")
    for i, vin in enumerate(decoded["vin"]):
        if "coinbase" in vin:
            print(f"vin[{i}]: coinbase")
            continue
        print(f"vin[{i}]: prevout {vin['txid']}:{vin['vout']}")
        print(f"  scriptSig: {vin['scriptSig']['hex'] or '(empty)'}")
        print(f"  txinwitness: {vin.get('txinwitness', '(none)')}")
    return m


def main():
    p = parser(__doc__)
    p.add_argument("--txid", required=True)
    p.add_argument("--blockhash", required=True)
    p.add_argument("--wallet", default="MIF")
    args = p.parse_args()

    rpc = connect(args)
    tx = rpc.getrawtransaction(args.txid, 1, args.blockhash)
    m = show("Payment", tx["hex"], tx)

    prevouts = {(u["txid"], u["vout"]): to_sat(u["amount"])
                for u in json.loads((EVIDENCE / "prevouts.json").read_text(),
                                    parse_float=Decimal)}
    total_in = 0
    for vin in tx["vin"]:
        if "coinbase" in vin:
            raise ValueError("coinbase has no regular inputs")
        key = (vin["txid"], vin["vout"])
        if key not in prevouts:
            raise ValueError(f"prevout {key} not in prevouts.json")
        print(f"input value: {prevouts[key]} sat ({key[0]}:{key[1]})")
        total_in += prevouts[key]

    wtx = connect(args, args.wallet).gettransaction(args.txid)
    sent = {d["vout"] for d in wtx["details"] if d["category"] == "send"}
    total_out = 0
    for o in tx["vout"]:
        spk = o["scriptPubKey"]
        sat = to_sat(o["value"])
        total_out += sat
        role = "recipient" if o["n"] in sent else "change"
        print(f"vout[{o['n']}]: {sat} sat, {spk['type']}, "
              f"{spk.get('address', '(no address)')} -> {role}")

    fee = total_in - total_out
    wallet_fee = abs(to_sat(wtx["fee"]))
    print(f"\nfee = {total_in} - {total_out} = {fee} sat")
    print(f"wallet fee: {wallet_fee} sat -> {'match' if fee == wallet_fee else 'MISMATCH'}")
    print(f"feerate = {fee} / {m['vsize']} = {Decimal(fee) / m['vsize']:.3f} sat/vB")
    if fee != wallet_fee:
        raise ValueError("fee mismatch with wallet")

    result = {"observed_at": now(), "fee_sat": fee, "payment": m}
    legacy = EVIDENCE / "legacy.hex"
    if legacy.exists():
        raw = legacy.read_text().strip()
        result["legacy"] = show("Legacy", raw, rpc.decoderawtransaction(raw))
    save_json("rpc_transaction.json", result)
    save_json("payment_rpc.json", tx)


if __name__ == "__main__":
    main()