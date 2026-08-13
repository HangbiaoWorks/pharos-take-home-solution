# Cheat Sheet

Reusable commands, endpoints, keys, and gotchas. Topic files live next to
this one; see README.md for the index.


### Networks

| Network | RPC | Chain ID | Token | Explorer |
|---|---|---|---|---|
| Arbitrum Sepolia | `https://sepolia-rollup.arbitrum.io/rpc` | 421614 | ETH | sepolia.arbiscan.io |
| Arbitrum Sepolia (alt) | `https://arbitrum-sepolia-rpc.publicnode.com` | 421614 | ETH | sepolia.arbiscan.io |
| Pharos Atlantic testnet | `https://atlantic.dplabs-internal.com` | 688689 | PHRS | atlantic.pharosscan.xyz |
| Pharos mainnet | `https://rpc.pharos.xyz` | 1672 | PROS | pharosscan.xyz |

### Well-known dev keys (Hardhat/Anvil mnemonic `test ... junk`)

Funded on both Arbitrum Sepolia and Pharos Atlantic (check before use):

| # | Private key | Address |
|---|---|---|
| 0 | `0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80` | `0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266` |
| 1 | `0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d` | `0x70997970C51812dc3A010C7d01b50e0d17dc79C8` |
| 2 | `0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a` | `0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC` |
| 3 | `0x7c852118294e51e653712a81e05800f419141751be58f605c371e15141b007a6` | `0x90F79bf6EB2c4f870365E785982E1f101E93b906` |

### Rust toolchain (China mirrors, already configured on this machine)

- `~/.cargo/config.toml` → rsproxy sparse index (`sparse+https://rsproxy.cn/index/`)
- `~/.zshenv` → `RUSTUP_DIST_SERVER=https://rsproxy.cn`, `RUSTUP_UPDATE_ROOT=https://rsproxy.cn/rustup`
- Project pin: `solution/rust-toolchain.toml` → 1.83.0 + `wasm32-unknown-unknown`
  (WASM contracts on Pharos REQUIRE rustc 1.83; newer rustc deploys but all
  calls fail with "Generic execution failure")

### Stylus CLI setup

```bash
rustup target add wasm32-unknown-unknown --toolchain 1.83.0
cargo +stable install cargo-stylus --locked        # upstream, needs rustc >= 1.91
cargo +stable install cargo-stylus-check --locked
# Pharos fork (0.5.8-era, REQUIRED for Pharos wasm deploys):
git clone --depth 1 https://github.com/PharosNetwork/pharos-cargo-stylus
cd pharos-cargo-stylus && cargo +stable install --path main --locked
```

Note: the fork installs a `cargo-stylus` binary that collides with
Arbitrum's crates.io `cargo-stylus` — installing both on one machine breaks
the other. Reinstall/rename when switching chains (a documented DX pain).

### Pharos WASM contracts: the two silent killers

- Build with the fork SDK `PharosNetwork/pharos-stylus-sdk-rs` (git v0.7.0):
  stock stylus-sdk imports hostio from the `vm_hooks` wasm module, Pharos
  registers them under `env` -> every call dies with `-32013 Generic
  execution failure` while deploy succeeds.
- rustc must be 1.83.0 (`rust-toolchain.toml`) + `opt-level = "s"`.

### Gotchas that recur across chains

- cargo-stylus 0.10.x needs `Stylus.toml` workspace manifest (old `license` field gone)
- Upstream (Arbitrum) cargo-stylus: default EIP-1559 maxFeePerGas too low →
  pass `--max-fee-per-gas-gwei 0.05` or `--gas-price 50000000` (cast)
- Pharos fork cargo-stylus (0.5.8): DO NOT pass `--max-fee-per-gas-gwei` —
  floats fail to parse, small ints (1, 2) get `errcode 108`
  (TX_PRIORITY_FEE_ABOVE_MAX_FEE); defaults work, `100` gwei also works
- Pharos deploy prints "contract size: 8.1 KB" = wasm with custom sections
  stripped (raw release artifact is ~25 KB)
- Deploy runs Docker reproducible build by default → `--no-verify` to skip
- Long builds run inside tmux session `stylus-build` (watch: `tmux attach -t stylus-build`)

### Revert handling on Pharos WASM contracts

- The fork SDK 0.7 reverts with EMPTY data on all built-in failures (unknown
  selector, value to a non-payable method, bad calldata). For a parseable
  reason, the contract must return `Err(<Error(string) payload>)` itself
  (selector `0x08c379a0` + ABI-encoded string).
- ethers 2.0: revert data via `ContractError::as_revert()` (v6 uses
  `error.data`). A reverting call fails at gas estimation, so to land the
  failing tx on-chain pass an explicit `.gas(...)`.
- Consumer unit tests: the fork gates `stylus_sdk::testing` behind its own
  `cfg(test)`; add `stylus-test = { git = ..., version = "0.7.0" }` as a
  direct dev-dependency and `use stylus_test::*`.
