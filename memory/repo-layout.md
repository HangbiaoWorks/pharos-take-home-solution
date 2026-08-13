# Repo layout & rules

- `solution/` — candidate's own submission; primary edit target
- `wuzhong-reference-solution/` (Foundry, git submodule) and
  `manus-reference-solution/` (Hardhat) — read-only references, do not modify
- `memory/` — this dir: research writeups + consolidated memory, one file per
  topic, tracked in git; `README.md` index auto-loaded per session
- Remote repos: `HangbiaoWorks/stylus-hello-world` (fork of the OffchainLabs
  example, marked as a GitHub template) and
  `HangbiaoWorks/pharos-stylus-hello-world` (the port, created from the
  template, tracked as submodule under `solution/contract/`)
- `AGENTS.md` — project instructions loaded per session

## Provenance of the reference solutions (honesty context)

- `wuzhong-reference-solution/` was found by the candidate via a GitHub
  search before starting; read, not copied.
- `manus-reference-solution/` came from handing the assignment to the Manus
  agent as a capability test; it stalled on testnet-token acquisition.
- Neither is the base of `solution/`; the candidate deliberately explored a
  separate Stylus/WASM route (also makes the migration guide first-hand).
- Purpose of keeping both in-repo: Crush set them up from scratch to hit
  their pain points first-hand and distil the lessons into `memory/` — a
  supplement to the official skill engine (which covers only Solidity).
  `solution/` was built independently; nothing was copied.
- These disclosures live in `solution/README.md` and `solution/ai-usage.md`;
  keep them intact when editing.

## Candidate background (why stylus-hello-world was chosen)

- The candidate built a Stylus tutorial around `stylus-hello-world` two years
  ago: https://www.youtube.com/watch?v=StnB2HgOHUo — the port doubles as a
  two-year regression test of the Stylus toolchain (Arbitrum vs Pharos fork).

