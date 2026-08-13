# Pharos Developer Experience Feedback

Ranked list of the pain points hit while building this project (Rust/WASM
contract via the Stylus toolchain on Pharos Atlantic testnet).

## 1. Silent failure mode: deploy succeeds, every call dies — Blocker

**What happened**: Contracts built with the stock crates.io `stylus-sdk`
(or with rustc newer than 1.83) deploy successfully and even burn ~5M gas
compiling the wasm on-chain. Every subsequent call then fails with
`Generic execution failure` (-32013). The node gives no reason, no hostio
trace, and the failure is only diagnosable by extracting the wasm imports of
a working contract from the node console and diffing them against the SDK.

**Why it hurt**: The deploy "succeeds", so the failure appears hours into the
work, pointing at the wrong layer. It cost most of the session budget.

**Fix**: The VM should surface host-function binding failures (unknown wasm
imports) in the revert data or at least in a node log the user can see; and
the `cargo stylus` fork should run a static import check before broadcasting,
so a contract whose imports do not match the VM never deploys.

## 2. Undocumented rustc version sensitivity — Blocker

**What happened**: Identical source, identical flags; rustc 1.83.0 works,
1.87.0 deploys but fails on every call. Nothing in the docs mentions a
toolchain requirement.

**Fix**: Document the supported toolchain on the Rust developer page and pin
it in the official template's `rust-toolchain.toml`; ideally fix the VM so
recent rustc output works.

## 3. Toolchain lives in stale GitHub forks — Annoyance

**What happened**: `pharos-cargo-stylus` and `pharos-stylus-sdk-rs` are
GitHub-only forks roughly a year behind Arbitrum upstream. The CLI fork has
no `Stylus.toml` support, no Docker reproducible builds, and a README that
still says "deploying Arbitrum Stylus contracts". Its
`--max-fee-per-gas-gwei` flag rejects upstream's float syntax (`0.05` fails
to parse) and small integers fail with `TX_PRIORITY_FEE_ABOVE_MAX_FEE`
(errcode 108) — the defaults are the only reliable path. The identical
binary name makes this worse: AI assistants (and humans) naturally pass it
the flags they know from upstream `cargo-stylus`, and the resulting errors
give no hint that the flag belongs to a different CLI generation. Installing
via `cargo install --git` is the only option — and it installs a binary that
collides with Arbitrum's `cargo-stylus` on the same machine, so developers
who build on both chains (exactly the audience a migration guide targets)
end up juggling two incompatible CLIs under one name.

**Fix**: Publish the forked SDK and CLI to crates.io — git-only
dependencies have no docs.rs page, so every consumer has to clone the
source just to read the API. A proper product name would also help: today
the forks read as "yet another Arbitrum fork", which undersells the network.
Plus rename the CLI binary to avoid the collision above, and rebase on
upstream periodically.

## 4. Built-in failures revert with empty data — Annoyance

**What happened**: Unknown selectors, value sent to a non-payable method, and
malformed calldata all revert with no data on the fork SDK; the reason only
appears in the node console. Tooling like ethers therefore cannot show users
why a call failed, and revert-based UX patterns break. I had to add an
explicit `Error("overflow")` return to my own method to make the bonus
(revert-reason parsing) possible.

**Fix**: Wire the VM's error strings through as standard `Error(string)`
revert data for built-in failure paths, matching Solidity behavior.

## 5. WASM is first-class in architecture, not in infrastructure — Annoyance

**What happened**: The Dora VM treats WASM contracts as first-class (shared
address space with EVM, unified gas), but the infrastructure around them has
not caught up. Solidity contracts verify normally on
`atlantic.pharosscan.xyz`, while a WASM contract has no verification path
and shows as raw `\0asm` bytecode. The official docs' coverage of WASM
topics is thin — the common pitfalls (SDK fork, rustc pin, deploy-time gas)
appear nowhere — and the official Pharos skill engine has no Rust/WASM
knowledge built in, so the first hours of any WASM build are spent
reverse-engineering the node console and the VM source.

**Fix**: Add a WASM verification flow (wasm hash + source + build flags),
and fold the known WASM pitfalls into the official docs and skill engine.

## Notable non-issues

For balance: RPC stability, tx propagation, block times, and EVM tooling
compatibility were all smooth. The EVM half of Pharos needs no feedback.

## Other observation: faucets are hostile to agents

Not a blocker for this project (the well-known dev-key trick bypassed it),
but worth flagging: the Atlantic faucet options all require a human
(account login, social post, captchas). This stalled an autonomous-agent
attempt at the same assignment before it could deploy anything, and it will
quietly discourage CI pipelines and AI-assisted newcomers from even trying
Pharos. Suggestion: a rate-limited PoW faucet or a CLI/API faucet for
authenticated developers would cost little and remove the single biggest
first-run barrier.
