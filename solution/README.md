# Pharos Take-Home: Stylus Hello World (Rust → WASM Counter)

A counter contract written in **Rust**, compiled to **WASM**, and deployed on
the **Pharos Atlantic testnet** via the Pharos Stylus toolchain, plus a
minimal script that reads it, writes to it, and demonstrates parsing an
expected-to-fail write's on-chain revert reason.

AI Q&A over this repository:
<https://zread.ai/HangbiaoWorks/pharos-take-home-solution>

## What was built

- [`contract/pharos-stylus-hello-world/`](contract/pharos-stylus-hello-world/) — the contract (Rust → WASM,
  Stylus SDK). It is a port of the canonical OffchainLabs
  `stylus-hello-world` counter, ABI-equivalent to a Solidity `Counter`, with
  one added method: `checkedAdd(uint256)` that reverts with a decodable
  `Error("overflow")` instead of silently wrapping.
  - [`src/lib.rs`](https://github.com/HangbiaoWorks/pharos-stylus-hello-world/blob/main/src/lib.rs) — contract + unit tests (happy paths and the revert path)
  - [`src/main.rs`](https://github.com/HangbiaoWorks/pharos-stylus-hello-world/blob/main/src/main.rs) — `export-abi` entrypoint used at deploy time
  - [`examples/counter.rs`](https://github.com/HangbiaoWorks/pharos-stylus-hello-world/blob/main/examples/counter.rs) — the required interaction script, which doubles
    as this repo's test script: read + write + expected-failure write with
    revert decoding. Its on-chain run output is reproduced below.
- [`contract/arbitrum-stylus-hello-world/`](contract/arbitrum-stylus-hello-world/) — the untouched upstream baseline,
  kept as a submodule for comparison; it was deployed on Arbitrum Sepolia as
  a control run to separate Pharos-specific behavior from general Stylus
  behavior (see "Time spent" below).

Two sibling directories (`wuzhong-reference-solution/`, a Foundry Counter
dApp, and `manus-reference-solution/`, a Hardhat SimpleStorage dApp) hold
third-party solutions. They are kept here so the AI assistant could set them
up from scratch and distill first-hand lessons into the project's notes, as
a supplement to the official docs; they are not the base of this submission
and nothing was copied from them. See `ai-usage.md`.

## Why this contract, and why Rust/WASM

The assignment asks to deploy a contract and read/write it once. A counter is
the smallest contract that exercises the full loop (deploy, read, state
mutation, write) without spending the time budget on domain logic — and it is
the reference example for Stylus, so the port is easy for a reviewer to
reproduce. An ERC20/NFT or a marketplace-style contract would add
spec/audit surface without demonstrating anything the assignment asks for.

The harder choice was the language: instead of Solidity on the well-trodden
EVM path, this repo uses the **Rust/WASM path**. Pharos promotes WASM
contracts as a first-class citizen (Dora VM compiles EVM and WASM to the same
native runtime, sharing one address space), but the WASM toolchain is
noticeably rougher. Walking that rougher path surfaces exactly the kind of
Pharos-specific friction the assignment's docs are supposed to capture:

- the Pharos Stylus SDK fork and CLI fork are required (upstream Arbitrum
  Stylus builds deploy but every call fails),
- rustc must be pinned to 1.83.0,
- WASM contracts cannot be verified on the explorer, and built-in failure
  paths revert with empty data.

All of it is documented in `migration-guide.md` / `dx-feedback.md` from
first-hand runs.

A personal reason for this exact contract: I built a Stylus tutorial around
`stylus-hello-world` two years ago
(<https://youtube.com/watch?v=StnB2HgOHUo>). Reusing it here doubles as a
two-year regression test of whether Pharos has kept up with the Arbitrum
Stylus toolchain — which is precisely what surfaced the stale-fork and
version-pinning findings in `migration-guide.md` / `dx-feedback.md`.

## Quick start

Prereqs: rustup, a funded dev key (see `setup-notes.md` for the no-faucet
trick), `cast` (foundry), the Pharos `cargo stylus` fork. If you cloned this
repo fresh, populate the contract submodule first:

```bash
git submodule update --init solution/contract/pharos-stylus-hello-world
```

```bash
# 1. Toolchain + SDK fork (see setup-notes.md for full details)
rustup toolchain install 1.83.0 --target wasm32-unknown-unknown
cargo install --git https://github.com/PharosNetwork/pharos-cargo-stylus
export PK=0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80  # well-known dev key

# 2. Build the contract
cd solution/contract/pharos-stylus-hello-world
cargo build --release --target wasm32-unknown-unknown

# 3. Deploy (single CREATE; ~5M gas spent compiling the wasm at deploy time).
#    Do NOT pass --max-fee-per-gas-gwei here: the fork's flag rejects the
#    upstream float syntax and small integers fail with errcode 108.
cargo stylus deploy --endpoint https://atlantic.dplabs-internal.com \
  --private-key $PK

# 4. Read + write + expected-failure run
echo "$PK" > /tmp/dev.key
RPC_URL=https://atlantic.dplabs-internal.com \
STYLUS_CONTRACT_ADDRESS=0xec1bb74f5799811c0c1bff94ef76fb40abccbe4a \
PRIV_KEY_PATH=/tmp/dev.key \
cargo run --example counter
```

The example script performs, in order: `number()` (read) → `increment()`
(write) → `number()` (read) → `checkedAdd(UINT256_MAX)` (expected to fail),
decodes and prints the on-chain revert reason `"overflow"` instead of a raw
stack trace, then broadcasts the failing tx with an explicit gas limit so the
failure itself is recorded on-chain (`status=0`), and finally re-reads to
prove state is unchanged.

A verified run against the deployed contract prints:

```text
Counter number value = Ok(2)
Receipt = TransactionReceipt { transaction_hash: 0x5d68c13d77c3734ce56f098da339d1071a143213912b6247365295a4060cc7ae, ..., status: Some(1) }
Successfully incremented counter via a tx
New counter number value = Ok(3)
On-chain revert reason decoded: "overflow"
Expected-failure tx confirmed on-chain: 0xd1e596eab4837065aa4d0d4d02907e08463fdbc765a7352655964f687e707c15 status=Some(0)
Counter number value after failed write = Ok(3)
```

## Final verification (fresh run, 2026-08-13)

The docs above were re-verified end-to-end from the pinned toolchain, in the
same order a reviewer following the quick start would:

1. **Build**: `cargo build --release --target wasm32-unknown-unknown`
   succeeds (2 warnings).
2. **Unit tests**: `cargo test --lib` — 1 test (`test_counter`, covers the
   happy paths and the checkedAdd revert) passes.
3. **Fresh deploy** with the documented command (no fee flag):

   | Item | Value |
   | :--- | :--- |
   | Contract (fresh deploy) | `0xae9ed85de2670e3112590a2bb17b7283ddf44d9c` |
   | Deploy tx | `0x90b6e2a82312125ec0bea5b4d4c1a84ba3972ca1de2c9a7cc3ed24a8b623e6d7` |
   | Deployed wasm size | 8.1 KB (the CLI strips custom sections; the raw release artifact is ~25 KB) |

4. **Script run** against the fresh contract, matching the documented
   behavior:

   ```text
   Counter number value = Ok(0)
   Receipt = TransactionReceipt { transaction_hash: 0xd5e9eb6c561ef337a66b1b120030ab185fadcc79d76b4b5f63d5ddfd34599e75, ..., status: Some(1) }
   Successfully incremented counter via a tx
   New counter number value = Ok(1)
   On-chain revert reason decoded: "overflow"
   Expected-failure tx confirmed on-chain: 0x84d9a7f4db541a770380c9a365a3e06fd0ce04864a689dc17c83a3833172f7e3 status=Some(0)
   Counter number value after failed write = Ok(1)
   ```

One discrepancy found and fixed during this run: the fork's
`--max-fee-per-gas-gwei` flag rejects the upstream float syntax
(`0.05` → parse error) and low integer values (`1`, `2` → `errcode 108`,
`TX_PRIORITY_FEE_ABOVE_MAX_FEE`). Deploying without the flag (or with a
comfortably high integer such as `100`) works; the quick start now reflects
that.

## On-chain footprint (Pharos Atlantic testnet, chainId 688689)

| Item | Value |
| :--- | :--- |
| Contract (with `checkedAdd`) | `0xec1bb74f5799811c0c1bff94ef76fb40abccbe4a` |
| Deploy tx | `0xb492043d2b9e97bb4ffc737ed59c5448792354c40980c13e54b1694ffe41a76a` |
| Read `number()` (before write) | `2` |
| Write `increment()` tx | `0x5d68c13d77c3734ce56f098da339d1071a143213912b6247365295a4060cc7ae` |
| Read after write | `3` |
| Expected-failure `checkedAdd(UINT256_MAX)` tx (status 0) | `0xd1e596eab4837065aa4d0d4d02907e08463fdbc765a7352655964f687e707c15` |
| Revert reason decoded | `overflow` |

An earlier deployment of the same contract without the bonus method
(`0xfcfe742e19790dd67a627875ef8b45f17db1dac6a`, deploy tx
`0x1482330c1108e0ce8c34cd5d8b2d005a3db94e221011fb8cccc7c5a25d52bee0`) was
used for the first verified read/write series (`setNumber(42)`, `increment`,
`addNumber(100)`); the address above is the canonical one.

## Time spent, stop point, next steps

- **Total time**: ~4 hours of focused work, spread over two sessions:
  - ~1h research + environment (network params, faucet workaround, toolchain)
  - ~1h control run of the upstream template on Arbitrum Sepolia, to
    separate Pharos-specific behavior from general Stylus behavior
  - ~1.5h porting + debugging on Pharos (SDK fork, rustc pin, CLI API drift)
  - ~0.5h bonus (checkedAdd + revert-reason parsing) and the docs
- **Stop point**: all required deliverables are complete — contract deployed,
  read/write verified, bonus revert-parsing implemented and verified
  on-chain.
- **Next steps** (what I would do with more time):
  1. An EVM → WASM cross-call example was originally planned as a deep test
     of the shared address space (architecturally supported, but with no
     docs or examples). It was dropped when the time budget ran out — the
     two reference solutions already explore the Solidity-only path, so
     completing that half would add little.
  2. Explorer source verification for the WASM contract is not supported —
     try the manual verification API once Pharos documents one.
  3. Slim the wasm (drop `bulk-memory`/unused features) to cut the ~5M gas
     deploy-time compile cost and the 24 KB code-size ceiling.

## Documentation index

- [setup-notes.md](setup-notes.md) — Pharos testnet environment setup and friction
- [migration-guide.md](migration-guide.md) — Arbitrum → Pharos guide for Solidity devs
- [dx-feedback.md](dx-feedback.md) — top developer-experience pain points
- [ai-usage.md](ai-usage.md) — AI assistance disclosure
