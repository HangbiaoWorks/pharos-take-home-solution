# Pharos Testnet Setup Notes

How the environment for this project was configured, and the Pharos-specific
friction hit along the way. The contract here is a **Rust → WASM** (Stylus)
contract, so setup covers both the standard EVM part (RPC, chainId, tokens,
explorer) and the WASM toolchain part (which is where all the friction was).

## Network parameters

| Parameter | Value |
| :--- | :--- |
| Network | Pharos Atlantic testnet |
| RPC endpoint | `https://atlantic.dplabs-internal.com` |
| Chain ID | `688689` |
| Native token | PHRS |
| Block explorer | `https://atlantic.pharosscan.xyz` |

Verified live with `cast chain-id --rpc-url https://atlantic.dplabs-internal.com`.

## Test tokens (no faucet required)

The faucet options listed in the ecosystem (ZAN faucet, Faucet Trade, and a
captcha-gated third-party faucet) all require an account login, a social
post, and/or captchas, so this project sidestepped them entirely: the
classic Hardhat/Anvil dev accounts (mnemonic
`test test test test test test test test test test test junk`) are
**pre-funded on Pharos Atlantic**. Key #0 was used for every deploy and
interaction in this repo:

- Private key: `0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80`
- Address: `0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266` (~5 PHRS at time of writing)

Check the balance first, since it drifts:

```bash
cast balance 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266 \
  --rpc-url https://atlantic.dplabs-internal.com --ether
```

If key #0 is drained, the faucets above are the fallback (login/captcha
required); the dev-key trick is the faster path for local development. This
trick is also what unstuck this project: an earlier autonomous-agent attempt
at the same assignment stalled on exactly this token acquisition problem
(see `ai-usage.md`). For agent/CI friendliness in general, a PoW-based or
otherwise captcha-free faucet would remove the biggest onboarding barrier
Pharos currently has — see `dx-feedback.md`.

## WASM toolchain setup (Pharos-specific)

This is the part with no Arbitrum equivalent to copy from. Two requirements,
both mandatory:

1. **The Pharos Stylus SDK fork** (`PharosNetwork/pharos-stylus-sdk-rs`,
   git dependency at v0.7.0) for `stylus-sdk` and `mini-alloc` in
   `contract/pharos-stylus-hello-world/Cargo.toml`. The stock crates.io
   `stylus-sdk` (0.7.0 or 0.9.0) imports host functions from the `vm_hooks`
   WASM module; Pharos' Dora VM registers them under `env` with camelCase
   names. Contracts built with the stock SDK deploy fine but every call
   fails with `Generic execution failure` (-32013).
2. **rustc pinned to 1.83.0** (`rust-toolchain.toml` at the repo root and
   inside the contract) plus `[profile.release] opt-level = "s"`. The same
   source compiled with rustc 1.87 deploys but every call fails with the
   same generic error.

The deploy CLI also needs the fork, since `cargo-stylus` on crates.io
targets Arbitrum and needs newer rustc:

```bash
rustup toolchain install 1.83.0 --target wasm32-unknown-unknown
cargo install --git https://github.com/PharosNetwork/pharos-cargo-stylus
```

(The fork is 0.5.8-era: no `Stylus.toml`, no Docker reproducible builds,
README still says "deploying Arbitrum Stylus contracts".)

**China network note**: crates.io, rustup, and GitHub are slow or flaky
from mainland China. This machine uses the rsproxy mirrors — sparse index
in `~/.cargo/config.toml`
(`registry = "sparse+https://rsproxy.cn/index/"` plus the `[source.crates-io]`
replace-with block) and `RUSTUP_DIST_SERVER` / `RUSTUP_UPDATE_ROOT` set to
`https://rsproxy.cn` in `~/.zshenv`. Use `rustup --profile minimal` to skip
the docs component, and expect the `cargo install --git` of the fork CLI to
need a GitHub proxy or retries.

**Unit tests**: the fork gates `stylus_sdk::testing` behind its own
`cfg(test)`, so the contract's `#[cfg(test)]` module depends on
`stylus-test` (same git source, v0.7.0) as a direct dev-dependency and
`use stylus_test::*` instead of the upstream path.

## Deploying

One command, but two gotchas:

```bash
cd contract/pharos-stylus-hello-world
cargo build --release --target wasm32-unknown-unknown
cargo stylus deploy --endpoint https://atlantic.dplabs-internal.com \
  --private-key $PK
```

- Do not pass `--max-fee-per-gas-gwei` to the fork: it only accepts an
  integer (the upstream float syntax `0.05` fails to parse), and small
  integers (`1`, `2`) are rejected by the node with `errcode 108`
  (`TX_PRIORITY_FEE_ABOVE_MAX_FEE`) because the fork's priority-fee
  estimate exceeds them. The defaults work, as does a comfortably high
  integer (verified: `100`). This exact trap caught this repo's own first
  draft, which copied the float syntax from the Arbitrum control run — the
  two CLIs sharing one name makes the mistake easy for agents and humans
  alike, and the errors give no hint of the real cause.
- Unlike Arbitrum Stylus, Pharos deploys in a **single CREATE** that compiles
  the WASM to native code on-chain: ~5M gas for the 8.1 KB deployed wasm
  (the CLI strips custom sections; the raw release artifact is ~25 KB). The
  block gas cap is 20M, so a large wasm can OOG at deploy.

## Explorer verification

EVM (Solidity) contracts verify on `atlantic.pharosscan.xyz` as usual.
**WASM contracts have no verification path** — the explorer simply shows the
raw `\0asm` bytecode. The contract above is documented by its tx hashes in
`README.md` instead.

## AI-assisted workflow setup

Most of this assignment was built by steering a CLI AI agent (Crush) rather
than hand-writing every line, so part of the setup was configuring the
agent's working environment:

- **`.crushrc`** (repo root): registers the DeepSeek provider, selects the
  model (`deepseek-v4-pro`), and auto-loads `memory/README.md` into every
  session via `option context-path`.
- **`AGENTS.md`**: repository-level instructions the agent reads at the
  start of each session — which directory is the edit target (`solution/`),
  which directories are read-only references, and where findings should be
  documented.
- **`memory/`**: a per-topic note system where every live run is written
  down (network constants, toolchain gotchas, revert-decoding specifics,
  tx hashes), one file per topic plus a README index loaded into each new
  session.

Why this matters for this assignment in particular: the Pharos WASM
pitfalls are almost entirely undocumented and the official skill engine
covers only the Solidity path, so the accumulated notes were the only
"documentation" that knew the working recipe (forked SDK + rustc 1.83.0 +
explicit gas fees). Every new session starts from the previous session's
verified findings instead of rediscovering them — which is precisely what
kept the work inside the 3–4 hour budget. Those notes are what
`dx-feedback.md` is distilled from; the friction points hit while running
the steps above are ranked there with severity and concrete fixes.
