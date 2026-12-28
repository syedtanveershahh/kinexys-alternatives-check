"""Read-only checks: JPM Coin (Ethereum, Base) and Enygma Public UserRegistry
(Rayls testnet pilot). No wallet, no keys, no transactions."""
import datetime, hashlib, json, urllib.request

JPM_CALLS = {"name": "0x06fdde03", "symbol": "0x95d89b41", "decimals": "0x313ce567",
             "totalSupply": "0x18160ddd", "paused": "0x5c975abb", "cap": "0x355274ea",
             "lockPeriod": "0x3fd8b02f", "lockExpiryPeriod": "0x26779887"}
RAYLS_CALLS = {"owner": "0x8da5cb5b", "auditorPublicKey": "0x91584d49"}
IMPL_SLOT = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"

TARGETS = [
    ("JPM Coin on Ethereum", 1, ["https://ethereum.publicnode.com", "https://eth.llamarpc.com"],
     "0xb2906cCED1b2c8330480414CeFA1eb52bDBd73A3", JPM_CALLS),
    ("JPM Coin on Base", 8453, ["https://mainnet.base.org", "https://base.publicnode.com"],
     "0x7e0aedc93d9f898be835a44bfca3842e52416b82", JPM_CALLS),
    ("Enygma Public UserRegistry (Rayls TESTNET pilot)", 7295799, ["https://testnet-rpc.rayls.com"],
     "0xA473291FFb33e2276F364fAE169f03c4406719e9", RAYLS_CALLS),
]

def rpc(url, method, params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(url, body, {"Content-Type": "application/json",
                                             "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if "error" in out:
        raise RuntimeError(out["error"].get("message", str(out["error"])))
    return out["result"]

def decode(name, raw):
    data = bytes.fromhex(raw[2:])
    if not data:
        return "no data returned"
    if name in ("name", "symbol", "auditorPublicKey"):
        start = int.from_bytes(data[:32], "big")
        size = int.from_bytes(data[start:start + 32], "big")
        value = data[start + 32:start + 32 + size]
        if name == "auditorPublicKey":
            return {"bytes": size, "sha256": hashlib.sha256(value).hexdigest()}
        return value.decode(errors="replace")
    if name == "owner":
        return "0x" + data[-20:].hex()
    number = int.from_bytes(data, "big")
    return bool(number) if name == "paused" else number

def check(url, chain_id, address, calls):
    found = int(rpc(url, "eth_chainId", []), 16)
    if found != chain_id:
        raise RuntimeError(f"wrong chain id {found}")
    block = hex(int(rpc(url, "eth_blockNumber", []), 16) - 5)  # pin one block
    stamp = int(rpc(url, "eth_getBlockByNumber", [block, False])["timestamp"], 16)
    res = {"rpc": url, "chainId": found, "contract": address, "block": int(block, 16),
           "blockTimeUTC": datetime.datetime.fromtimestamp(stamp, datetime.timezone.utc).isoformat()}
    res["implementation"] = "0x" + rpc(url, "eth_getStorageAt", [address, IMPL_SLOT, block])[-40:]
    for name, selector in calls.items():
        try:
            res[name] = decode(name, rpc(url, "eth_call", [{"to": address, "data": selector}, block]))
        except Exception as e:
            res[name] = f"ERROR: {e}"
    return res

results = {}
for label, chain_id, urls, address, calls in TARGETS:
    for url in urls:
        try:
            results[label] = check(url, chain_id, address, calls)
            break
        except Exception as e:
            results[label] = {"ERROR": f"{url}: {e}"}

text = json.dumps(results, indent=2)
with open("results.json", "w", encoding="utf-8") as f:
    f.write(text)
print(text)
print("\nSHA-256 of results.json:")
print(hashlib.sha256(text.encode()).hexdigest())
