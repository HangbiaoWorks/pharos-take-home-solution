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
