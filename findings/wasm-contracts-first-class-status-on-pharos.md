# WASM 合约在 Pharos 上是一等公民吗？

结论：**架构上是一等公民，生态上实际是二等公民。**

## 一等公民的证据（设计层面）

- **Dora VM**：EVM 和 WASM 统一编译进 MLIR/LLVM 中间表示，再编译成原生机器码，不是模拟器，共享同一地址空间。
- **Gas 统一**：fork Stylus 时特意移除了 Arbitrum 的 ink 计费，WASM 合约走标准 EVM gas + EIP-1559。
- **双向互调**：WASM → EVM 有官方文档和示例（Rust 合约调 Solidity ERC20，见 `PharosNetwork/examples/interoperability/call-evm-from-wasm`）。

## 二等公民的证据（实践层面）

| 维度 | 现状 |
|---|---|
| 工具链 | `pharos-cargo-stylus` 是 GitHub fork，没上 crates.io，README 仍写着 "deploying Arbitrum Stylus contracts" |
| 浏览器验证 | 官方文档只描述 EVM 验证流程，WASM 合约无验证支持 |
| EVM → WASM | 架构支持（共享地址空间），但无文档、无官方示例（examples 仓库只有反向的） |
| 文档 | Rust 开发者页面一年未更新，部分章节内容为空 |
| 限制 | 24KB 压缩体积上限、禁浮点数、部署需两笔交易（上传 + 激活，激活易因 gas limit 过紧而 OOM） |
| Dora 自身 | README 自称 "MVP stage"，稳定 WASM 目标为 Q1 2025，多语言 SDK 目标为 Q3 2025 |

## Dora VM 的统一机制（EVM 与 WASM 如何兼容）

不是"两个引擎拼一起"，而是**方言转换（dialect conversion）**：

- EVM 字节码和 WASM 字节码都先转换为统一的中间表示（基于 MLIR/LLVM 的 Dora IR / EVM dialect）
- 优化后编译成原生机器码，共用一个执行器
- 官方描述："deeply compiled VM arch with native interoperability"

**兼容发生在 VM 运行时（统一 IR → 原生编译），而不是"不区分"**：部署方式、ABI 导出、工具链仍然泾渭分明。类比 Java/Kotlin 在 JVM 上统一为字节码，但语言和工具链各自独立。

## 仍存在的区分（协议层 / 工具层）

| 层面 | 区分点 |
|---|---|
| 部署 | WASM 需两笔交易：上传字节码 + 激活（链上编译为原生），Solidity 只有一笔 |
| ABI | WASM 合约要用 `cargo stylus export-abi` 导出 Solidity ABI，才能被 EVM 侧调用 |
| Gas | 统一为 EVM gas，但 WASM 有体积上限、禁浮点数 |
| 工具链 | Foundry / Hardhat vs cargo-stylus，互不相通 |

## 与官方 Skill Engine 的关系

官方文档明确支持 Rust（`developer-guide/rust`，fork 自 Arbitrum Stylus 工具链和 SDK），但官方 Skill Engine（本仓库 `.crush/skills/pharos-skill-engine`）**只覆盖 Solidity（cast/forge）+ JS/TS/Python 脚本，没有任何 Rust 模板**。Rust 路线需要手动使用 `cargo stylus` + `pharos-stylus-sdk-rs`。

## 对 assignment 的意义

- 选 Rust 路线是差异化选题，能真实体现 `setup-notes` / `dx-feedback` 的摩擦点（工具链 fork 未适配、验证缺失、EVM→WASM 无文档、两笔交易部署）。
- 风险：流程更脆弱，3–4 小时预算可能不够；Solidity + Foundry 是稳妥路线。

## 主要来源

- https://docs.pharos.xyz/developer-guide/rust
- https://docs.pharos.xyz/developer-guide/interoperability/call-evm-from-wasm
- https://docs.pharos.xyz/resources/evm
- https://docs.pharos.xyz/getting-started/gas-model
- https://docs.pharos.xyz/tooling-and-infrastructure/pharos-skill-engine-guide
- https://github.com/PharosNetwork/pharos-cargo-stylus
- https://github.com/PharosNetwork/pharos-stylus-sdk-rs
- https://github.com/dp-labs/dora
- https://github.com/PharosNetwork/examples
- https://www.pharos.xyz/blog/a-comprehensive-technical-deep-dive-into-pharos-network-architecture
