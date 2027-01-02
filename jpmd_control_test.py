"""Control test for JPM Coin (JPMD) on Base. Read-only eth_call simulations of
zero-value transfers. Nothing is signed or sent."""
import datetime, hashlib, json, urllib.request

TOKEN = "0x7e0aedc93d9f898be835a44bfca3842e52416b82"
URL = "https://mainnet.base.org"
OUTSIDER = "0x" + "11" * 20  # arbitrary test address
DISALLOWED = "0x1a59ff33"    # ERC20Disallowed(address)

def rpc(method, params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    req = urllib.request.Request(URL, body.encode(), {"Content-Type": "application/json",
                                                      "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def word(address):
    return address[2:].lower().rjust(64, "0")

def read(data, block):
    return int(rpc("eth_call", [{"to": TOKEN, "data": data}, block])["result"], 16)

def transfer(sender, receiver, block):
    data = "0xa9059cbb" + word(receiver) + "0" * 64  # amount 0
    out = rpc("eth_call", [{"from": sender, "to": TOKEN, "data": data}, block])
    if "result" in out:
        return "would succeed"
    raw = str(out.get("error", {}).get("data", ""))
    if raw.startswith(DISALLOWED):
        side = "sender" if raw[-40:] == sender[2:].lower() else "receiver"
        return "rejected: ERC20Disallowed (" + side + ")"
    return "rejected: " + str(out.get("error"))

holder = input("Paste a JPMD holder address: ").strip()
if len(holder) != 42 or not holder.startswith("0x"):
    raise SystemExit("That is not a full address (0x + 40 characters).")
if int(rpc("eth_chainId", [])["result"], 16) != 8453:
    raise SystemExit("Wrong chain")

number = int(rpc("eth_blockNumber", [])["result"], 16) - 5
block = hex(number)
report = {
    "token": TOKEN,
    "block": number,
    "timeUTC": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "holder": holder[:6] + "..." + holder[-4:],
    "holderAllowed": read("0xd63a8e11" + word(holder), block) == 1,
    "holderHasBalance": read("0x70a08231" + word(holder), block) > 0,
    "outsiderAllowed": read("0xd63a8e11" + word(OUTSIDER), block) == 1,
    "holderToItself": transfer(holder, holder, block),
    "holderToOutsider": transfer(holder, OUTSIDER, block),
    "outsiderToHolder": transfer(OUTSIDER, holder, block),
}
text = json.dumps(report, indent=2)
with open("control_test.json", "w", encoding="utf-8") as f:
    f.write(text)
print(text)
print("\nSHA-256 of control_test.json:")
print(hashlib.sha256(text.encode()).hexdigest())
