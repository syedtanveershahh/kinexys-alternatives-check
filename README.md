
# Kinexys alternatives: read-only on-chain check

Supporting evidence for an article on alternatives to JPMorgan Kinexys for banks. Checked on 28 December 2026 and 1 January 2027.

## Run

```
python3 kinexys_rayls_check.py
```

Uses the Python 3 standard library only. No wallet, keys or transactions. A new run reads newer blocks, so values and the hash can differ.

## JPMD results

| Network | Block | Total supply | Cap | Paused |
|---|---|---|---|---|
| Ethereum | 26,728,431 | 0.00 | 10,000,000.00 | true |
| Base | 76,329,549 | 1,001,000.00 | 5,000,000.00 | false |

## Rayls testnet (Enygma Public pilot)

At block 30,676,876 the UserRegistry holds a 1,184-byte auditor public key. Its owner is `0xbf099175a241194c38e977735d59ccb22596d775`.

## SHA-256 of results.json

```
d7a6929b613817fb45318db425f680e1bccb58ba03cc133e0a5ddf3c46b21e00
```

## Limits

- The permissioned Kinexys deposit account ledger was not checked.
- The Rayls read covers a testnet pilot, not a Rayls Private Network.
- A stored auditor key does not show that any transaction was decrypted.
- Values are a snapshot at the listed blocks. No conclusion is drawn about why a contract is paused.
- Contract source was read only for the Ethereum implementation, not the Base implementation.

## Access test on Base (1 January 2027)

```
python3 jpmd_access_test.py
```

At block 77,875,275 a simulated zero-value transfer from an address that is not allow-listed was rejected with `ERC20Disallowed`. Nothing was sent. The holder comparison did not run in this first test (HTTP 403). It was run later: see the control test below.


SHA-256 of access_test.json:

```
67a3e4c3bf44f442e09192041b9a452f713bb35de3b51f7e1a240cbea6fb43f0
```
## Control test on Base (1 January 2027)

```
python3 jpmd_control_test.py
```

The script asks for a holder address. At block 78,139,483, using an allow-listed holder (0xAF66bdc2909446CC44e4C7b1Eb31C77039f6c8E6): holder to itself would succeed, holder to an unlisted address was rejected (receiver), and an unlisted address to the holder was rejected (sender). Nothing was sent.

SHA-256 of control_test.json:

```
b5f1b4863d1b761f5d5f1c83b5497eb00a3c7adfbee5503a4faf4dbe1e23bce8
```
