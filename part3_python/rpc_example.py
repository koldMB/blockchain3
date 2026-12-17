from btc_common import connect, now, parser, save_json


def main():
    args = parser(__doc__).parse_args()
    rpc = connect(args)
    chain = rpc.getblockchaininfo()
    net = rpc.getnetworkinfo()
    out = {
        "observed_at": now(),
        "chain": chain["chain"],
        "blocks": chain["blocks"],
        "headers": chain["headers"],
        "initialblockdownload": chain["initialblockdownload"],
        "version": net["version"],
        "subversion": net["subversion"],
        "connections": net["connections"],
    }
    for k, v in out.items():
        print(f"{k}: {v}")
    save_json("rpc_example.json", out)


if __name__ == "__main__":
    main()