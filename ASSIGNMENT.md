Take-home Assignment（候选人可见）

Build & Document on Pharos（3–4 小时）

在 Pharos testnet 上部署一个合约，并写一个最小脚本与它交互（读 + 写各一次）。

- 加分（非必须）：写操作里包含一次预期会失败的调用（权限不足 / 参数非法 / 余额不够），并在脚本里把链上的 revert 原因解析出来打印给用户，而不是抛原始 stack trace。

时间：按 3–4 小时设计。到 4 小时停止，在 README 里标注停在哪、下一步会做什么。

AI 使用：鼓励使用 AI 工具。只需在提交里如实说明你用了什么、做了什么修改。

提交（一个 GitHub repo，需涵盖以下内容）

1. README.md：你构建了什么、为什么选这个合约（而不是别的）；能照着跑起来的步骤；合约地址 + Pharos testnet tx hash；以及用时 / 停在哪 / 下一步。

2. setup-notes.md：描述你在 Pharos testnet 上部署 dapp 的环境配置过程——RPC 端点、chainId、测试币领取、区块浏览器验证等 Pharos 特有的配置步骤，以及你遇到的任何 Pharos 特有的摩擦点。

3. migration-guide.md（英文）：以"有 Arbitrum 构建经验的 Solidity 开发者"为目标读者，写一份转到 Pharos 的指南——什么能直接迁移、什么不一样、哪里容易踩坑。必须基于你这次真实构建的经历，不能只搬文档。≤800 字。

4. dx-feedback.md：你踩到的 Top 3–5 个开发者体验痛点，每条包含：发生了什么、严重度（阻断 / 烦扰 / 小瑕）、具体修复建议。排序

5. ai-usage.md：你用了哪些 AI、做什么用、你对它的产出改了什么。
