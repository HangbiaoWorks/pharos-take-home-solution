# Assignment deliverables (`solution/`)

State of the five ASSIGNMENT.md docs, with the facts they cite (all verified
on-chain 2026-08-13).

## Files

- `solution/README.md` — what/why (Rust→WASM counter, why the WASM path),
  quick start, on-chain footprint, time/stop/next
- `solution/setup-notes.md` — network params, no-faucet dev-key trick,
  WASM toolchain setup, deploy flags, friction table
- `solution/migration-guide.md` — EN, 571 words (cap 800)
- `solution/dx-feedback.md` — 5 ranked pain points + non-issues
- `solution/ai-usage.md` — Crush/DeepSeek disclosure

## Canonical facts

- Network: RPC `https://atlantic.dplabs-internal.com`, chainId `688689`,
  token PHRS, explorer `https://atlantic.pharosscan.xyz`
- Contract v5: `0xec1bb74f5799811c0c1bff94ef76fb40abccbe4a`
- Deploy tx: `0xb492043d2b9e97bb4ffc737ed59c5448792354c40980c13e54b1694ffe41a76a`
  (block 28096050, ~4.98M gas, from dev key #0)
- Interaction run: read 2 -> increment
  `0x5d68c13d77c3734ce56f098da339d1071a143213912b6247365295a4060cc7ae`
  (block 28099558) -> read 3 -> `"overflow"` decoded -> failing tx
  `0xd1e596eab4837065aa4d0d4d02907e08463fdbc765a7352655964f687e707c15`
  (block 28099575, status 0) -> read 3
- Earlier deploy without bonus: `0xfcfe742e19790dd67a627875ef8b45f17db1dac6a`
  (deploy tx `0x1482330c1108e0ce8c34cd5d8b2d005a3db94e221011fb8cccc7c5a25d52bee0`)

## Proof of work & Q&A links

- Main Crush session export (the working session, shows the human's
  directional hints + the checkedAdd request):
  <https://gist.github.com/btwiuse/204d1e7b50b41a970c23c9eb4bfa4284>
- AI Q&A over the repo (zread):
  <https://zread.ai/HangbiaoWorks/pharos-take-home-solution>
- Repo: `HangbiaoWorks/pharos-take-home-solution`

## Editing rules for these docs

- Re-verify any tx hash/state you quote before publishing; balances drift
  and the counter state changes when the example script runs.
- `migration-guide.md` must stay ≤800 words (English).
- Keep the "stop point / next steps" honest; do not claim the EVM→WASM
  direction was tested until it actually is.
- Keep the honesty disclosures intact: the sibling reference solutions were
  found/produced as stated (see `repo-layout.md` provenance section), and
  the README's tutorial link is the candidate's own two-year-old work.
