# Running the Upstream stylus-hello-world on Arbitrum Sepolia

Notes from a live run (2026-08-13) of the OffchainLabs `stylus-hello-world` example
(workshop repo, `stylus-sdk` 0.9.0, rust-toolchain pinned 1.87.0). This is the
baseline before porting to Pharos.

## Result

- Contract: `0xa6167515020a68d33f6ed1bdaf5f75365e51f94a` (Arbitrum Sepolia, chainId 421614)
- Activation tx: `0x37ca94853c9d554d44db90f291596acc9357906aa3a92e40447809f19d2d29f9`
- Deployer: anvil dev key 0 (`0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266`),
  started at 0.0015 ETH, ~0.00137 ETH left
- Contract size: 5.9 KB; wasm data fee 0.000072 ETH
- Interaction log (all on-chain):
  - `number()` = 0 → `increment()` → 1 → `setNumber(42)` → 42 →
    `increment()` (tx `0x5fe8e6b8bf4ba3b3a5a669232026c481b0bd7849164e602da89dbfd967995584`) → 43 →
    workshop example script (`cargo run --example counter`) → 44
  - `setNumber(42)` tx: `0xc0009db79135adcf6b9fefde8ab8a70a977429601ac43c683939e1d397352b9b`
- ABI export works: `cargo stylus export-abi` prints the `ICounter` Solidity interface
  (`number`, `setNumber`, `mulNumber`, `addNumber`, `increment`, `addFromMsgValue` payable)

## Toolchain (all from China network, rsproxy mirrors)

- Rust 1.87.0 (repo `rust-toolchain.toml`) + `wasm32-unknown-unknown` target
- `cargo-stylus` 0.10.9 + `cargo-stylus-check` 0.4.2
- `cargo build --release --target wasm32-unknown-unknown` and `cargo stylus check` pass

## Pitfalls / friction (upstream repo vs today's toolchain)

1. **rust-toolchain.toml pins 1.87.0, latest cargo-stylus needs rustc >= 1.91.0.**
   `cargo install cargo-stylus` inside the pinned dir fails with "requires rustc 1.91.0
   or newer". Fix: `cargo +stable install cargo-stylus --locked` (CLI is independent of
   the contract toolchain). Older cargo-stylus 0.10.2 would also work.
2. **`Stylus.toml` is now required and the format changed.** Old `license = "..."` is
   gone. cargo-stylus 0.10.9 requires a workspace manifest:
   ```toml
   [workspace.networks.arbitrum-sepolia]
   endpoint = "https://sepolia-rollup.arbitrum.io/rpc"
   ```
   `cargo stylus check` then needs `--endpoint <rpc>`.
   Official fix exists upstream: OffchainLabs/stylus-hello-world PR #59
   "Adapt to Stylus v0.10.0" (adds Stylus.toml, bumps .env.example, bumps alloy).
3. **EIP-1559 maxFeePerGas default is too low.** Deploy fails with
   "max fee per gas less than block base fee: maxFeePerGas: 20000000 baseFee: 20016000".
   Fix: `--max-fee-per-gas-gwei 0.05` on `cargo stylus deploy`, or
   `--gas-price 50000000` on `cast send`.
4. **Reproducible build wants Docker.** Newer cargo-stylus runs deploy in a Docker
   container by default for verification. Fix: `--no-verify` (we are not verifying
   on a block explorer anyway).
5. **Official RPC is flaky from here.** `https://sepolia-rollup.arbitrum.io/rpc` threw
   transient "error sending request" once; `https://arbitrum-sepolia-rpc.publicnode.com`
   was stable.
6. **China network mirrors required.** rustup toolchain/component downloads from
   rsproxy.cn; `~/.cargo/config.toml` uses `sparse+https://rsproxy.cn/index/`,
   `RUSTUP_DIST_SERVER=https://rsproxy.cn`.

## Commands (reproducible)

```bash
rustup toolchain install 1.87.0 --profile minimal
rustup target add wasm32-unknown-unknown --toolchain 1.87.0
cargo +stable install cargo-stylus --locked
cargo +stable install cargo-stylus-check --locked
git clone https://github.com/OffchainLabs/stylus-hello-world && cd stylus-hello-world
# add Stylus.toml as above (PR #59)
cargo build --release --target wasm32-unknown-unknown
cargo stylus check --endpoint https://arbitrum-sepolia-rpc.publicnode.com
cargo stylus deploy --no-verify \
  --endpoint https://arbitrum-sepolia-rpc.publicnode.com \
  --private-key 0xac0974... --max-fee-per-gas-gwei 0.05
cargo stylus export-abi
cast call <addr> "number()(uint256)" --rpc-url https://arbitrum-sepolia-rpc.publicnode.com
cast send <addr> "increment()" --private-key 0xac0974... \
  --rpc-url https://arbitrum-sepolia-rpc.publicnode.com --gas-price 50000000
PRIV_KEY_PATH=<keyfile> RPC_URL=... STYLUS_CONTRACT_ADDRESS=<addr> cargo run --example counter
```

## Notes for the Pharos port (next step)

- Pharos fork: `pharos-cargo-stylus` (drop-in fork, "removes ink billing") +
  `pharos-stylus-sdk-rs` (based on stylus-sdk-rs 0.7.0, rust >= 1.71.0).
- Apply the PR #59 changes (Stylus.toml + deps) when creating `pharos-stylus-hello-world`.
- Port checklist: endpoint → Pharos Atlantic RPC, gas model → standard EVM gas
  (no ink), activation flow identical, ABI export identical.
