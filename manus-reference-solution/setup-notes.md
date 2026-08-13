# Pharos Testnet Setup Notes

Setting up the development environment for Pharos Atlantic Testnet is largely similar to other EVM-compatible chains, with a few network-specific parameters that must be correctly configured in the development framework (e.g., Hardhat or Foundry).

### Network Configuration

The following parameters are required to connect a wallet or development tool to the Pharos Atlantic Testnet.

| Parameter | Value |
| :--- | :--- |
| **Network Name** | Pharos Atlantic Testnet |
| **RPC Public Endpoint** | [https://atlantic.dplabs-internal.com](https://atlantic.dplabs-internal.com) |
| **Chain ID** | 688689 |
| **Currency Symbol** | PHRS |
| **Block Explorer** | [https://atlantic.pharosscan.xyz/](https://atlantic.pharosscan.xyz/) |

### Environment Configuration Steps

To begin building on Pharos, the project was initialized using Hardhat. The core dependencies included `@nomicfoundation/hardhat-toolbox` for standard EVM development and `dotenv` for secure credential management. The `hardhat.config.js` was updated to include the Pharos network definition using the parameters listed above.

> **Note on Private Keys**: It is recommended to use a dedicated development wallet and store the private key in a `.env` file. Ensure that `.env` is included in your `.gitignore` to prevent accidental exposure.

### Faucet and Test Tokens

Acquiring test PHRS is the primary friction point in the setup process. Developers can obtain tokens from the following sources, though most require manual verification:
1.  **ZAN Faucet**: A stable provider that requires a ZAN account login.
2.  **Faucet Trade**: Requires a social media post and captcha verification.
3.  **ZalalenA Faucet**: Offers a no-login option but is heavily protected by captchas.

Once tokens are acquired, the native PHRS balance can be verified using the Pharos Explorer or via the `ethers` provider in a script. For complex dApps, additional ERC20 tokens like USDC and USDT can be found in the official **Atlantic Testnet Token Registry**.
