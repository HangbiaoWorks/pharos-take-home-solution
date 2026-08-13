# Porting stylus-hello-world to Pharos: what actually breaks

Live-run notes from porting the OffchainLabs stylus-hello-world counter
(Arbitrum Stylus) to Pharos Atlantic testnet (2026-08-13). Baseline:
`deploy-stylus-hello-world-on-arbitrum-sepolia.md`.

## Final working deployment (Pharos Atlantic)

- Contract: `0xfcfe742e19790dd67a627875ef8b45f17db1dac6`
- Deploy tx: `0x1482330c1108e0ce8c34cd5d8b2d005a3db94e221011fb8cccc7c5a25d52bee0`
- Interactions: `number()` 0 -> `setNumber(42)` -> 42 -> `increment()` -> 43 ->
  `addNumber(100)` -> 143 -> example script increment -> 144
  - setNumber tx `0xef526038841967b493794d219a3426447c3e8fd764b687a974d41a94598205ec`
  - increment tx `0x283cc539d96304afa7bfc330470904281728447385d163e6b7088d1208e59885`
  - addNumber tx `0xdaf61d8bf3cc97db3f75b5094449456659db241417dc65391bcc706bde2346e8`
- Repos: fork https://github.com/HangbiaoWorks/stylus-hello-world (template),
  port https://github.com/HangbiaoWorks/pharos-stylus-hello-world

## The three compatibility breaks (all confirmed on-chain)

1. **Host-function ABI: `vm_hooks` -> `env`.**
   Stock stylus-sdk (0.7.0 or 0.9.0) imports hostio from the `vm_hooks` wasm
   module; Pharos' Dora VM registers them under `env` with camelCase names
   (`env.storageLoad`, `env.callDataCopy`, `env.getCallDataSize`,
   `env.finish`, `env.revert`, `env.storageStore`, `env.getCallValue`).
   Contracts built with the stock SDK deploy fine but every call fails with
   `Generic execution failure` (-32013). Fix: depend on
   `PharosNetwork/pharos-stylus-sdk-rs` (git, v0.7.0) for `stylus-sdk` and
   `mini-alloc`. Verified imports of a working contract on-chain match the
   `env` table in dora-compiler (`crates/dora-compiler/src/wasm/mod.rs`).
   Note: Pharos' own stylus-hello-world template still pins crates.io
   stylus-sdk 0.7.0 (broken); only `PharosNetwork/examples` uses the fork.

2. **Rust toolchain: must be 1.83.0, not newer.**
   Same source, same flags, only rustc differs: 1.83.0 -> works; 1.87.0 ->
   `Generic execution failure` on every call (deploy itself succeeds and
   consumes ~4.3M gas compiling the wasm at CREATE time). Pharos' examples
   and the SDK fork both pin `1.83.0`. opt-level alone was not the cause
   (1.87 + `opt-level="s"` still fails).

3. **API drift in the fork: `print_from_args` -> `print_abi`.**
   `src/main.rs` under `export-abi` calls `print_abi("MIT-OR-APACHE-2.0",
   "pragma solidity ^0.8.23;")` in the fork (0.7 API) instead of
   `print_from_args()` (0.9 API). `cargo stylus deploy` rebuilds with
   `export-abi` to read the constructor, so this fails the deploy itself.

## Non-issues (things I suspected and eliminated)

- The `version` byte in the deploy prelude: a version-prefixed runtime
  (`0x00` + wasm) also works, but raw `\0asm` code works too once the SDK
  and toolchain are right. No prefix required.
- `.cargo/config.toml` rustflags (`-zstack-size=32768`,
  `-reference-types`): the fork example builds without them and works;
  keeping them also works. `+bulk-memory` was dropped to match the Pharos
  template but is not the failure cause.
- `Stylus.toml`: cargo-stylus >= 0.10 requires it; the Pharos fork
  (0.5.8-era) does not. Removed in the port.
- Contract logic: `src/lib.rs` unchanged from upstream (0.9.0 template),
  including the extra `addNumber`/`mulNumber`/`addFromMsgValue` methods.

## Deployment model differences vs Arbitrum (observed)

| | Arbitrum Sepolia | Pharos Atlantic |
|---|---|---|
| Deploy txs | deploy + activate (2) | single CREATE (1) |
| Data/activation fee | ~0.000072 ETH | none (ink billing removed) |
| Gas at CREATE | normal CREATE | ~4.3M gas (wasm -> native compile) |
| Code on chain | `0xeff0...` marker | raw `\0asm` wasm |
| Block tx gas cap | - | 20M (a 38KB wasm OOGs at CREATE) |
| Explorer verification | yes | EVM only, no wasm path documented |

## Working port recipe (from the upstream repo)

```bash
# Cargo.toml
#   stylus-sdk   = { git = "https://github.com/PharosNetwork/pharos-stylus-sdk-rs", version = "0.7.0" }
#   mini-alloc   = { git = "https://github.com/PharosNetwork/pharos-stylus-sdk-rs", version = "0.7.0" }
# rust-toolchain.toml -> 1.83.0 ; [profile.release] opt-level = "s"
# src/main.rs -> print_abi("MIT-OR-APACHE-2.0", "pragma solidity ^0.8.23;")

cargo install --git https://github.com/PharosNetwork/pharos-cargo-stylus  # 0.5.8-era fork
cargo build --release --target wasm32-unknown-unknown
cargo stylus deploy --endpoint https://atlantic.dplabs-internal.com --private-key $PK
cast call  <addr> "number()(uint256)" --rpc-url https://atlantic.dplabs-internal.com
cast send  <addr> "increment()" --private-key $PK --rpc-url https://atlantic.dplabs-internal.com
```

## Material for the assignment docs

- migration-guide: "compile with the fork SDK + rustc 1.83, or your calls
  fail with a generic error" is the single biggest gotcha; the rest of the
  EVM stack (RPC, gas, tx format, cast/ethers tooling) migrates unchanged.
- dx-feedback: silent failure mode (deploy succeeds, calls die with
  -32013 and no diagnosis), stale/inconsistent official examples (template
  repo vs examples repo disagree on the SDK source), CLI fork one year
  behind upstream (no Stylus.toml, Docker-free, README still says Arbitrum).

## Final verification run (2026-08-13, this session)

- Build `cargo build --release --target wasm32-unknown-unknown` OK (2 warnings);
  `cargo test --lib` 1 test passes (test_counter).
- Deploy flag matrix (fork 0.5.8, on-chain confirmed):
  - no flag -> works. Contract `0xae9ed85de2670e3112590a2bb17b7283ddf44d9c`,
    tx `0x90b6e2a82312125ec0bea5b4d4c1a84ba3972ca1de2c9a7cc3ed24a8b623e6d7`
  - `--max-fee-per-gas-gwei 0.05` -> parse error ("invalid digit found in
    string") — the fork takes an INTEGER, upstream takes a float
  - `--max-fee-per-gas-gwei 1` / `2` -> `errcode 108
    TX_PRIORITY_FEE_ABOVE_MAX_FEE` (fork's tip estimate exceeds the max)
  - `--max-fee-per-gas-gwei 100` -> works. Contract
    `0xd1760aa0fcd9e64ba4ea43399ad789cfd63c7809`, tx
    `0x7de82f769fdbd99e7b012163a86f66e98a4f5167a8c6976de025ed83e7b2e532`
- The `0.05` in the earlier docs was copied from the Arbitrum control run's
  upstream CLI; the same-name CLI makes agents/humans leak upstream flags
  into the fork (hard-to-trace errors). Docs now say: no flag.
- Deployed size: CLI prints "contract size: 8.1 KB" — the CLI strips custom
  sections; the raw release artifact is ~25 KB (24.9 KB), gzip 9.6 KB. The
  earlier "8 KB" notes were right about the deployed size.
- Example script against the fresh no-flag deploy, all verified: read 0 ->
  increment tx `0xd5e9eb6c561ef337a66b1b120030ab185fadcc79d76b4b5f63d5ddfd34599e75`
  (block 28102217, status 1) -> read 1 -> `"overflow"` decoded -> failing tx
  `0x84d9a7f4db541a770380c9a365a3e06fd0ce04864a689dc17c83a3833172f7e3`
  (block 28102230, status 0) -> read 1 unchanged.
- Reviewer-facing docs must NOT mention v5/v6/deploy-version history.

## Bonus run (expected-failure call with revert parsing)

- Contract v5: `0xec1bb74f5799811c0c1bff94ef76fb40abccbe4a`
  (deploy tx `0xb492043d2b9e97bb4ffc737ed59c5448792354c40980c13e54b1694ffe41a76a`)
- Fresh verification run (2026-08-13) for the README: read 2 -> increment
  tx `0x5d68c13d77c3734ce56f098da339d1071a143213912b6247365295a4060cc7ae`
  (block 28099558, status 1) -> read 3 -> decoded `"overflow"` -> failing
  tx `0xd1e596eab4837065aa4d0d4d02907e08463fdbc765a7352655964f687e707c15`
  (block 28099575, status 0) -> read 3 unchanged
- `src/lib.rs` gained `checkedAdd(uint256)` which reverts with the standard
  `Error("overflow")` payload (`0x08c379a0` + ABI-encoded string), so EVM
  tooling can decode the reason from revert data.
- Finding: in the fork SDK 0.7 every BUILT-IN failure path reverts with
  EMPTY data (unknown selector, value sent to a non-payable method, bad
  calldata - the "reason" only goes to the node console). A parseable
  revert reason therefore requires an explicit method that returns
  `Err(<Error(string) payload>)`.
- Finding: the fork gates `stylus_sdk::testing` behind its own `cfg(test)`,
  so consumer unit tests must depend on `stylus-test` directly.
- `examples/counter.rs` end-to-end on Pharos (all verified):
  - read `number()` -> 0/1/2 across runs
  - write `increment()` tx success
  - simulate `checkedAdd(UINT256_MAX)` -> decodes and prints
    `On-chain revert reason decoded: "overflow"`
  - broadcast the failing write with explicit gas (ethers otherwise dies at
    the reverting gas estimation, so no tx would be sent) ->
    `status=Some(0)` on-chain
  - read again -> state unchanged
- Note: ethers 2.0 (workshop version) exposes revert data via
  `ContractError::as_revert()`, not v6's `error.data`.
