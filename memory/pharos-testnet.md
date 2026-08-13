# Pharos testnet essentials

- RPC: `https://atlantic.dplabs-internal.com`
- Well-known dev key: `0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80`
  (address `0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266`)
- Node caps per-tx gas limit at 20M
- WASM runtime code format: raw `\0asm` (no version-byte prefix required)
- WASM compile happens at CREATE and burns real gas: ~4.3M gas for an 8KB
  wasm; a 38KB wasm exceeds the 20M cap and OOGs at deploy
- `cast call` here lacks `--raw` flag (use raw RPC when needed)
