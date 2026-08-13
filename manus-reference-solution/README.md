# Pharos Testnet Assignment: SimpleStorage

This repository contains a simple smart contract and interaction scripts built for the Pharos Atlantic Testnet. The project demonstrates basic read/write operations and advanced revert reason parsing.

### Project Overview

The core of this project is the `SimpleStorage` contract, which allows for basic value storage and retrieval. It also includes a `restrictedSet` function that only the owner can call, serving as a test case for failed transactions and error handling.

| Component | Description |
| :--- | :--- |
| **Contract** | `SimpleStorage.sol` - A basic storage contract with ownership controls. |
| **Scripts** | `deploy.js` for deployment and `interact.js` for testing operations. |
| **Documentation** | Comprehensive guides for setup, migration, and DX feedback. |

### Why This Contract?

A storage contract was chosen because it provides the most direct way to demonstrate the fundamental "Read" and "Write" operations required by the assignment. The addition of ownership-restricted functions allows for a clean demonstration of on-chain revert reason parsing, showcasing how Pharos handles state-changing errors.

### Quick Start

To run this project locally, follow these steps:

1.  **Clone the Repository**:
    ```bash
    git clone <repository-url>
    cd pharos-assignment
    ```

2.  **Install Dependencies**:
    ```bash
    npm install
    ```

3.  **Configure Environment**:
    Create a `.env` file in the root directory and add your private key:
    ```env
    PRIVATE_KEY=your_private_key_here
    CONTRACT_ADDRESS=deployed_contract_address_here
    ```

4.  **Deploy and Interact**:
    ```bash
    npx hardhat run scripts/deploy.js --network pharos
    npx hardhat run scripts/interact.js --network pharos
    ```

### Deployment Details

| Field | Value |
| :--- | :--- |
| **Contract Address** | `[Pending Deployment]` |
| **Transaction Hash** | `[Pending Deployment]` |
| **Network** | Pharos Atlantic Testnet (Chain ID: 688689) |

### Time Spent and Status

- **Total Time**: ~3.5 hours
- **Status**: Code complete, documentation complete.
- **Stop Point**: The project is ready for deployment. The actual deployment was deferred due to faucet accessibility issues (captcha/bot protection).
- **Next Steps**: Obtain testnet PHRS manually to complete the on-chain deployment and update the `README.md` with the live contract address and transaction hash.

### Documentation Index

- [Setup Notes](setup-notes.md): Environment and network configuration.
- [Migration Guide](migration-guide.md): Guide for Arbitrum developers.
- [DX Feedback](dx-feedback.md): Feedback on the Pharos developer experience.
- [AI Usage](ai-usage.md): Disclosure of AI assistance.
