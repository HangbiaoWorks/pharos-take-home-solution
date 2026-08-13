# Ongoing work & environment

- Other Crush session `0d9c7053` ported stylus-hello-world →
  `solution/contract/pharos-stylus-hello-world`; forked repo → template
  `HangbiaoWorks/pharos-stylus-hello-world`, submodules under `solution/contract/`
- Its tmux session: `stylus-build`. `tmex` belongs to the user's vibex app —
  do not touch
- Current state (this session):
  - Port verified on Pharos Atlantic (v2 `0x0f527785...`, read/write OK)
  - Bonus added: `checkedAdd(uint256)` reverts with `Error("overflow")`;
    example script simulates + decodes the reason + broadcasts the failing
    tx (explicit gas, `status=0`). Latest deploy v5:
    `0xec1bb74f5799811c0c1bff94ef76fb40abccbe4a`
  - Submodule pushed to `e708b61`; parent repo tracks it (`3013069`)
  - See `porting-stylus-hello-world-to-pharos.md` for the full run log and
    the ethers 2.0 revert-data specifics (`ContractError::as_revert()`)
- Next: deploy an EVM (Solidity) contract that calls this WASM contract to
  test the undocumented EVM→WASM direction, then write the assignment docs
  (`solution/` deliverables per `ASSIGNMENT.md`)
