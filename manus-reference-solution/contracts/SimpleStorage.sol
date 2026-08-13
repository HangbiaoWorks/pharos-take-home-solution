// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract SimpleStorage {
    uint256 private value;
    address public owner;

    event ValueChanged(uint256 newValue);

    constructor() {
        owner = msg.sender;
    }

    function set(uint256 _value) public {
        value = _value;
        emit ValueChanged(_value);
    }

    function get() public view returns (uint256) {
        return value;
    }

    function restrictedSet(uint256 _value) public {
        require(msg.sender == owner, "Only owner can call this function");
        value = _value;
        emit ValueChanged(_value);
    }
}
