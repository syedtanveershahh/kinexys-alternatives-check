"""Read-only access test of JPM Coin (JPMD) on Base using eth_call.
Simulates zero-value transfers. Nothing is signed or sent."""
import datetime, hashlib, json, urllib.request

TOKEN = "0x7e0aedc93d9f898be835a44bfca3842e52416b82"
RPCS = ["https://mainnet.base.org", "https://base.publicnode.com"]
HOLDERS = f"https://base.blockscout.com/api/v2/tokens/{TOKEN}/holders"
DISALLOWED = "0x1a59ff33"  # ERC20Disallowed(address)
OUT_A = "0x" + "11" * 20   # arbitrary test addresses
OUT_B = "0x" + "22" * 20

def get(url, body=None):
    req = urllib.request.Request(url, body, {"Content-Type": "application/json",
                                             "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def rpc(url, method, params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    return get(url, body.encode())

def word(address):
    return address[2:].lower().rjust(64, "0")

def short(address):
    return address[:6] + "..." + address[-4:]

def allowed(url, who, block):
    out = rpc(url, "eth_call", [{"to": TOKEN, "data": "0xd63a8e11" + word(who)}, block])
    if "result" not in out:
        return f"read failed: {out.get('error')}"
    return int(out["result"], 16) == 1

def transfer(url, sender, receiver, block):
    data = "0xa9059cbb" + word(receiver) + "0" * 64  # amount 0
    out = rpc(url, "eth_call", [{"from": sender, "to": TOKEN, "data": data}, block])
    if "result" in out:
        return {"outcome": "would succeed"}
    error = out.get("error", {})
    raw = str(error.get("data", ""))
    res = {"outcome": "rejected", "message": error.get("message"), "revertData": raw}
    if raw.startswith(DISALLOWED):
        res["reason"] = "ERC20Disallowed"
        res["blocked"] = "sender" if raw[-40:] == sender[2:].lower() else "receiver"
    return res

def run(url):
    if int(rpc(url, "eth_chainId", [])["result"], 16) != 8453:
        raise RuntimeError("wrong chain")
    number = int(rpc(url, "eth_blockNumber", [])["result"], 16) - 5
    block = hex(number)
    report = {"rpc": url, "token": TOKEN, "block": number,
              "timeUTC": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "outsiderAllowed": allowed(url, OUT_A, block),
              "outsiderToOutsider": transfer(url, OUT_A, OUT_B, block)}
    try:  # control: an address that already holds JPMD
        for item in get(HOLDERS)["items"]:
            holder = item["address"]["hash"]
            if allowed(url, holder, block) is True:
                report["holder"] = short(holder)
                report["holderToItself"] = transfer(url, holder, holder, block)
                report["holderToOutsider"] = transfer(url, holder, OUT_B, block)
                break
        else:
            report["control"] = "no allow-listed holder found"
    except Exception as e:
        report["control"] = f"not run: {e}"
    return report

for url in RPCS:
    try:
        result = run(url)
        break
    except Exception as e:
        result = {"error": f"{url}: {e}"}

text = json.dumps(result, indent=2)
with open("access_test.json", "w", encoding="utf-8") as f:
    f.write(text)
print(text)
print("\nSHA-256 of access_test.json:")
print(hashlib.sha256(text.encode()).hexdigest())
