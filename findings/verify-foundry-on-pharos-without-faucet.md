# Verifying a Foundry Solution on Pharos Testnet Without Faucet

Notes from a live verification run (wuzhong-reference-solution, Counter contract, Foundry +
ethers v6). Complements `verify-hardhat-on-pharos-without-faucet.md`; shared tricks (dev keys,
RPC constants, cast verification) live there and are not repeated here.

## Result

- Contract: `0xb7ca895f81f20e05a5eb11b05cbaab3dae5e23cd`
- Deploy tx: `0xbe3aed9083dc938bec83f3c10a16b850432983febd5ade3bfe71dba2fadd4f8a` (success)
- Increment tx: `0x67d3c4b2219c6b2dbfabd1ab4713ad30a0933d64556e406f429c4677a459b3b1` (success)
- Read `getCount()` = 0 → increment → 1; `setCount(1001)` reverted with
  `New count exceeds maximum value` (decoded, not raw hex)

## Pitfalls / learnings

### 1. Foundry deploy needs no repo edits, just env/flag values

Same trick as Hardhat: pass the dev key on the command line, nothing to modify:

```bash
forge script script/DeployCounter.s.sol:DeployCounter \
  --rpc-url https://atlantic.dplabs-internal.com \
  --private-key 0xac0974... \
  --broadcast
```

`forge build` auto-downloaded solc 0.8.24; `forge test` 6/6 passed before deploying.

### 2. Foundry broadcast files are a free address registry

`--broadcast` writes `broadcast/DeployCounter.s.sol/688689/run-latest.json` with the
CREATE tx, contract name, address, and hash. The wuzhong `interact.js` falls back to
parsing this file when `COUNTER_ADDRESS` is unset. Nice DX contrast with the manus
solution, which hard-requires the env var. Read it with:

```bash
node -e "const b=require('./broadcast/DeployCounter.s.sol/688689/run-latest.json');
b.transactions.forEach(t=>console.log(t.transactionType,t.contractName,t.contractAddress,t.hash))"
```

### 3. ethers v6 revert decoding done right (fix for the manus flaw)

The manus script dumped raw `error.data` hex. The wuzhong script decodes properly:

```js
if (error.data) {
  const iface = new ethers.Interface(["error Error(string)"]);
  const decoded = iface.parseError(error.data);   // -> "New count exceeds maximum value"
  // fallback for bare Error(string) blobs:
  // if (error.data.startsWith("0x08c379a0"))
  //   return ethers.AbiCoder.defaultAbiCoder().decode(["string"], "0x" + error.data.slice(10))[0];
}
```

Use this pattern, not `error.reason` alone (often undefined in ethers v6 on custom chains).

### 4. Cost was even lower than the Hardhat deploy

Forge estimated 527,025 gas for the script; the whole cycle (deploy + increment, one
dev account) drained only **0.000451 PHRS**. Total across both verifications
(manus + wuzhong): ~0.00183 PHRS from the same dev key. The expected-failure call
cost nothing again (revert surfaced at gas estimation, no tx broadcast).

### 5. Submodule hygiene: generated dirs are all gitignored

`wuzhong-reference-solution/` is a git submodule, and its own `.gitignore` already covers
`node_modules/ broadcast/ cache/ out/`. Verification still left them behind, so remove
them manually to restore the exact pre-run state:

```bash
rm -rf node_modules out cache broadcast
```

`git status --short` inside the submodule confirms it is clean afterwards. (The Hardhat
sibling has no `.gitignore` at all - artifacts there must be tracked manually.)

### 6. dotenv is noisy but harmless

Both scripts `require("dotenv").config()` and print `injected env (0) from .env` banners.
No `.env` file is needed when env vars are exported directly; the banner is just noise
and can be ignored.

### 7. Same dev key, three verifications on one testnet wallet

The Hardhat default account 0 funded deploy + write for both solutions and is still at
~5.67 PHRS. If a run ever fails with "insufficient funds", pick the next key from the
table in the companion tips file rather than hunting for a faucet.
