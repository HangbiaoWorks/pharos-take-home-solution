# Migrating from Arbitrum to Pharos

For Solidity developers with Arbitrum experience. Everything below comes from
actually porting the OffchainLabs `stylus-hello-world` counter (Rust/WASM)
to the Pharos Atlantic testnet, plus a control deploy of the untouched
upstream template on Arbitrum Sepolia to separate Pharos-specific behavior
from general Stylus behavior.

## What migrates unchanged

If you only build EVM (Solidity) contracts, your migration is mostly config:

- **Solidity contracts, Hardhat/Foundry, ethers/viem/cast** all work as-is.
  Pharos is EVM-equivalent; change the RPC URL and chain ID and you are done.
- **Transaction model**: standard EIP-1559, normal gas semantics, same JSON
  RPC surface. EVM deploys are a single CREATE, verified on the explorer like
  anywhere else.

Network values: RPC `https://atlantic.dplabs-internal.com`, chain ID
`688689`, token `PHRS`, explorer `https://atlantic.pharosscan.xyz`.
Mainnet (Pacific): RPC `https://rpc.pharos.xyz`, chain ID `1672`, token
`PROS`, explorer `https://pharosscan.xyz`.

## What is different (Stylus/WASM work)

If you also use Arbitrum Stylus (Rust contracts), read this carefully — I
lost most of my time to one of these.

1. **The SDK fork is mandatory.** The stock `stylus-sdk` from crates.io
   imports host functions from the `vm_hooks` WASM module. Pharos' Dora VM
   registers them under `env` with camelCase names. A contract built with
   the stock SDK **deploys successfully** and then **every call fails** with
   `Generic execution failure` (-32013) — no reason, no diagnosis. Point
   `stylus-sdk` and `mini-alloc` at
   `PharosNetwork/pharos-stylus-sdk-rs` (git, v0.7.0).
2. **Pin rustc to 1.83.0.** Identical source compiled with 1.87 also deploys
   and then fails on every call. `rust-toolchain.toml` with `1.83.0` and
   `[profile.release] opt-level = "s"` is part of the recipe.
3. **The CLI is a fork too.** `PharosNetwork/pharos-cargo-stylus` (0.5.8-era)
   replaces crates.io `cargo-stylus`: no `Stylus.toml`, no Docker
   reproducible builds, and its README still describes Arbitrum.
4. **Deploy model changed.** Arbitrum Stylus uses deploy + activate (two
   transactions, plus ink billing for the data). Pharos uses a **single
   CREATE** that compiles the WASM to native code on-chain — this contract
   (8.1 KB deployed wasm) cost ~5M gas at deploy. The block gas cap is 20M
   and the code-size ceiling is 24 KB (compressed), so a fat wasm can OOG
   at deploy.
5. **Revert reasons are silent by default.** On the fork SDK, built-in
   failure paths (unknown selector, value sent to a non-payable method,
   malformed calldata) revert with **empty data** — the reason only reaches
   the node console, so EVM tooling cannot decode it. If you want a
   parseable reason, return `Err(<Error(string) payload>)` from your method
   explicitly, and have clients send the failing tx with an explicit gas
   limit (otherwise ethers dies at gas estimation and never broadcasts).
6. **Explorer verification is EVM-only.** WASM contracts show as raw `\0asm`
   bytecode with no verification path.

## Pitfalls checklist

- **Deploy success proves nothing.** After every deploy, immediately run a
  read call. The two silent killers above (stock SDK, new rustc) both pass
  deploy and fail on first call.
- **Do not reuse Arbitrum's fee flags.** The fork's
  `--max-fee-per-gas-gwei` accepts an integer only (upstream's float syntax
  `0.05` fails to parse), and small integers are rejected with
  `TX_PRIORITY_FEE_ABOVE_MAX_FEE`. Deploy with the defaults, or a high
  integer like `100`.
- **Watch the CLI name collision.** The fork's `cargo install --git` puts a
  `cargo-stylus` binary on your PATH that shadows Arbitrum's crates.io
  `cargo-stylus`. If you build on both chains, expect to reinstall or
  rename between projects. The shared name is also a trap for agents and
  humans alike: the upstream flags you know (float fee syntax, Docker
  verify flags) get passed to the fork and fail with errors that do not
  point at the flag.
- **Testnet faucets are captcha-walled**, but the standard Hardhat/Anvil dev
  accounts are pre-funded on Atlantic — use key `0xac0974...f2ff80` and skip
  the faucet entirely.
- **Docs drift.** Pharos' own Stylus template repo still pins the broken
  crates.io SDK, while the `examples` repo uses the fork. Trust the examples
  repo — and note the official skill engine covers only Solidity, so none of
  the WASM pitfalls above are indexed anywhere.

## Bottom line

EVM/Solidity work migrates in minutes. Stylus work needs the fork + the
rustc pin, and its failure mode is silent — budget debugging time for the
first deploy. Once past that, the rest of your EVM stack (tooling, txs,
ABIs) behaves exactly as you expect.
