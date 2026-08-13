import hre from "hardhat";

async function main() {
  const contractAddress = process.env.CONTRACT_ADDRESS;
  if (!contractAddress) {
    console.error("Please set CONTRACT_ADDRESS in .env");
    return;
  }

  const SimpleStorage = await hre.ethers.getContractFactory("SimpleStorage");
  const contract = SimpleStorage.attach(contractAddress);

  console.log("--- Step 1: Read Operation ---");
  const currentValue = await contract.get();
  console.log("Current Value:", currentValue.toString());

  console.log("\n--- Step 2: Write Operation ---");
  const newValue = Math.floor(Math.random() * 1000);
  console.log("Setting new value to:", newValue);
  const tx = await contract.set(newValue);
  await tx.wait();
  console.log("Transaction Hash:", tx.hash);
  
  const updatedValue = await contract.get();
  console.log("Updated Value:", updatedValue.toString());

  console.log("\n--- Step 3: Failed Write Operation (Bonus) ---");
  const [owner, otherAccount] = await hre.ethers.getSigners();
  
  let unauthorizedSigner = otherAccount;
  if (!unauthorizedSigner) {
    unauthorizedSigner = hre.ethers.Wallet.createRandom().connect(hre.ethers.provider);
    console.log("Created random unauthorized signer:", unauthorizedSigner.address);
  } else {
    console.log("Using second account from config:", unauthorizedSigner.address);
  }

  console.log("Attempting restrictedSet from unauthorized account...");
  try {
    const failedTx = await contract.connect(unauthorizedSigner).restrictedSet(9999);
    await failedTx.wait();
    console.log("Wait, the transaction succeeded? This shouldn't happen!");
  } catch (error) {
    console.log("Expected failure occurred!");
    
    let reason = "Unknown revert reason";
    if (error.data) {
        reason = error.data;
    } else if (error.message) {
        const match = error.message.match(/reverted with reason string '([^']+)'/);
        if (match) {
            reason = match[1];
        } else {
            reason = error.message;
        }
    }
    
    console.log("Decoded Revert Reason:", reason);
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
