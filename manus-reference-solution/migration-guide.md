# Migrating from Arbitrum to Pharos: A Developer's Guide

For developers coming from the Arbitrum ecosystem, Pharos offers a familiar yet highly optimized environment. As a fully EVM-equivalent Layer 1 blockchain, Pharos maintains compatibility with existing Solidity tools while introducing significant performance enhancements through its parallel execution model.

### Key Similarities and Differences

Pharos and Arbitrum share a commitment to high performance, but their underlying architectures differ. The following table highlights the primary comparisons for a smooth transition.

| Feature | Arbitrum | Pharos |
| :--- | :--- | :--- |
| **Compatibility** | EVM-Equivalent (Nitro) | EVM-Equivalent |
| **Performance** | Optimistic Rollup (L2) | Parallel L1 (50K+ TPS) |
| **WASM Support** | Arbitrum Stylus | Pharos Stylus (Dora VM) |
| **Gas Model** | L2 Fees + L1 Calldata | Native L1 Gas (PHRS) |
| **Finality** | Depends on L1 Batching | Sub-second Finality |

### What Can Be Directly Migrated?

Since Pharos is EVM-equivalent, your existing Solidity smart contracts, Hardhat/Foundry configurations, and frontend libraries (ethers.js, viem) will work without modification. You can simply update your RPC URL and Chain ID to point to the Pharos Atlantic Testnet. Standard OpenZeppelin contracts for ERC20, ERC721, and Access Control are fully supported.

### The "Stylus" Advantage

One of the most exciting parallels for Arbitrum developers is Pharos's support for **Stylus**. Just as Arbitrum allows you to write smart contracts in Rust or C++ that run alongside Solidity, Pharos utilizes the **Dora VM** to support both EVM and WASM contracts in a single address space. This allows you to migrate high-performance logic from Arbitrum Stylus directly to Pharos, leveraging its hyper-parallelism for even greater throughput.

### Potential Pitfalls and Tips

> **Transaction Parallelism**: Pharos achieves its high TPS by executing independent transactions in parallel. To maximize performance, avoid creating "bottleneck" contracts where all users interact with the same state variable in a single block, as this may limit the benefits of parallel execution.

When deploying, ensure your deployment scripts account for the sub-second finality. You may find that transactions are confirmed much faster than on Arbitrum, allowing for a more responsive developer experience. However, always verify your contracts on the Pharos Explorer to ensure visibility for the community.
