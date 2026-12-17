from btc_common import (block_hash, connect, now, parser, save_json,
                        serialize_header, to_sat)


def main():
    p = parser(__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--blockhash")
    g.add_argument("--height", type=int)
    args = p.parse_args()

    rpc = connect(args)
    h = rpc.getblockhash(args.height) if args.height is not None else args.blockhash
    block = rpc.getblock(h, 2)

    total = sum(to_sat(o["value"]) for tx in block["tx"] for o in tx["vout"])
    btc = f"{total // 100_000_000}.{total % 100_000_000:08d}"
    print(f"block: {h}\nheight: {block['height']}\ntxs: {len(block['tx'])}")
    print(f"sum of all outputs: {total} sat = {btc} BTC")

    header = serialize_header(block)
    node_hex = rpc.getblockheader(h, False)
    ours = block_hash(header)
    print(f"\nour header:  {header.hex()}\nnode header: {node_hex}")
    print(f"bytes match: {header.hex() == node_hex}")
    print(f"SHA256d:     {ours}\nblock hash:  {h}\nmatch: {ours == h}")

    changed = block_hash(serialize_header(
        dict(block, nonce=(block["nonce"] + 1) & 0xFFFFFFFF)))
    print(f"nonce+1:     {changed}\nhash changed: {changed != h}")

    if header.hex() != node_hex or ours != h:
        raise ValueError("header reconstruction failed")
    save_json("rpc_block.json", {
        "observed_at": now(), "blockhash": h, "height": block["height"],
        "tx_count": len(block["tx"]), "output_sum_sat": total,
        "header_hex": header.hex(), "hash_nonce_plus_1": changed})


if __name__ == "__main__":
    main()