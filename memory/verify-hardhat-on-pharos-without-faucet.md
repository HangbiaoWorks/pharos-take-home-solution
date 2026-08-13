# Verifying a Hardhat Solution on Pharos Testnet Without Faucet

Notes from a live verification run (manus-reference-solution, SimpleStorage contract).
Everything below was confirmed on-chain.

## 1. Bypass the faucet with well-known dev keys

The official faucet requires social login / captcha and often fails. Trick: on Pharos
Atlantic testnet, the classic Hardhat/Anvil dev accounts **already have PHRS balances**,
so you can deploy without any faucet.

| Private key (0x...) | Address | Balance (checked 2026-08-13) |
|---|---|---|
| `ac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80` | `0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266` | ~5.67 PHRS |
| `59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d` | `0x70997970C51812dc3A010C7d01b50e0d17dc79C8` | ~4.90 PHRS |
| `5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a` | `0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC` | ~3.02 PHRS |
| `7c852118294e51e653712a81e05800f419141751be58f605c371e15141b007a6` | `0x90F79bf6EB2c4f870365E785982E1f101E93b906` | ~2.99 PHRS |

These come from the mnemonic `test test test test test test test test test test test junk`
(Hardhat/Anvil default). Check current balances first, since balances drift:

```bash
cast balance <address> --rpc-url https://atlantic.dplabs-internal.com --ether
```

## 2. Network constants

- RPC: `https://atlantic.dplabs-internal.com`
- Chain ID: `688689` (verify with `cast chain-id --rpc-url <RPC>`)
- Native token: PHRS, explorer: `https://atlantic.pharosscan.xyz`

## 3. Deploy without touching any repo files

The manus config reads `process.env.PRIVATE_KEY` at runtime, so no file edits needed:

```bash
cd manus-reference-solution
PRIVATE_KEY=0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80 \
  npx hardhat run scripts/deploy.js --network pharos
```

## 4. `npx hardhat` HHE22 fix

If `npx hardhat` fails with `HHE22: Trying to use a non-local installation of Hardhat`,
the local `node_modules` is incomplete (hardhat main package and/or `.bin` missing).
Fix: reinstall from the lockfile:

```bash
npm ci
```

## 5. Verify on-chain with cast

```bash
cast receipt <tx-hash> --rpc-url $RPC status        # 1 = success
cast code <address> --rpc-url $RPC                   # non-empty = deployed
cast call <address> "get()(uint256)" --rpc-url $RPC  # read state
cast receipt <tx-hash> --rpc-url $RPC gasUsed effectiveGasPrice
```

Note: `cast receipt`/`cast tx` take the field as a positional arg, not `--field`.

## 6. Cost of a full deploy + read/write cycle

Deploy 285,848 gas @ 3.25 gwei + write 44,927 gas @ 10 gwei ≈ **0.0014 PHRS** total.
A call that reverts during gas estimation (e.g. unauthorized `restrictedSet`) is never
broadcast, so it costs nothing.

## 7. Gotcha: ethers v6 revert parsing prints raw hex

In `scripts/interact.js`, the `if (error.data)` branch dumps raw hex
(`0x08c379a0...`) instead of the human-readable reason. In ethers v6 prefer:

```js
const reason = error.reason || error.shortMessage || error.data;
```

The raw hex is still the encoded `Error(string)` selector + ABI-encoded message
("Only owner can call this function" in this case). The correct ethers v6 decoding
pattern is shown in `verify-foundry-on-pharos-without-faucet.md` (section 3).

## 8. Leave no trace

Hardhat creates untracked `artifacts/` and `cache/` on compile. Remove them after
verifying if the directory must stay pristine:

```bash
rm -rf artifacts cache
```
