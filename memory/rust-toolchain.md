# Rust / Stylus toolchain

- China mirrors already configured: `~/.cargo/config.toml` (rsproxy sparse),
  `~/.zshenv` (`RUSTUP_DIST_SERVER`, `RUSTUP_UPDATE_ROOT` → rsproxy.cn)
- rustup is slow; use `--profile minimal` to skip rust-docs
- **Key finding**: Pharos testnet Dora VM executes wasm built with
  rust 1.83.0 + `opt-level = "s"`; 1.87.0 / opt-level 3 deploys but calls
  return empty/generic failure. `cargo clean` when switching toolchains.
- Deploy: `cargo stylus deploy --endpoint <RPC> --private-key <key>`
- Control example: `PharosNetwork/pharos-stylus-sdk-rs` `examples/counter`
