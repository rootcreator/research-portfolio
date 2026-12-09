# AgentOS Architecture Overview

AgentOS is an Autonomous Economic Agent Operating System built specifically to leverage the **Arc Blockchain**. It provides a unified runtime for AI agents to plan, reason, and autonomously execute financial transactions in a secure, observable environment.

This document outlines how the system functions, how the internal layers connect, and why Arc is the foundational core of the platform.

---

## 🌐 Why Arc is the Core
While AgentOS supports multi-chain operations, **Arc** serves as the primary execution settlement layer for the system. 

Arc is a Layer-1 EVM-compatible blockchain that uses **USDC as its native gas token**. For an autonomous AI agent, this is revolutionary:
1. **Deterministic Economics**: Agents do not need to hold volatile assets (like ETH or MATIC) just to pay for network fees. Gas is paid in stable, dollar-denominated USDC.
2. **Predictable Treasury Management**: The `Trade Executor` agent can calculate exact profit margins and operational costs down to the cent without factoring in gas token volatility.
3. **High-Frequency Feasibility**: Arc's sub-second finality allows our agents to execute complex, multi-step workflows (like cross-exchange arbitrage or rapid liquidity provisioning) instantly.

The `ArcExecutionService` in our backend is hardwired to utilize this feature, broadcasting native USDC transfers on the `ARC-TESTNET` seamlessly.

---

## 🏗️ System Layers

AgentOS is separated into four distinct, decoupled layers that communicate asynchronously.

### 1. The Brain: Intelligence & Orchestration Layer
This layer is responsible for breaking down high-level user goals into actionable steps.
* **Component**: `WorkflowEngine` & `RuntimeCoordinator`
* **Agents**: Specialized AI workers (Planner, Researcher, Risk Manager, Trade Executor) powered by LLMs (Llama 3, GPT, Claude via OpenRouter).
* **Flow**: When a workflow is triggered, the **Planner** decomposes the goal into a graph of tasks. The `RuntimeCoordinator` assigns these tasks to specific agents based on their roles.

### 2. The Nervous System: Observability & Memory Layer
AI agents are black boxes without proper observability. This layer provides full transparency into what the agents are thinking and learning.
* **Component**: `Trace & Memory Explorer` (Frontend) & `VectorMemoryService` (Backend).
* **Flow**: Every thought, decision, and API call an agent makes emits an event to the `EventBus`. These traces are streamed live to the frontend via WebSockets. Important conclusions are vectorized and stored in a HuggingFace-powered vector database so agents can "remember" past successful strategies.

### 3. The Immune System: Governance & Safety Layer
Because these agents control real capital, they cannot be allowed to execute trades blindly.
* **Component**: `PolicyEditor` & `SafetyService` (Groq Oracle).
* **Flow**: Before any execution task is finalized, it passes through two gates:
  1. **Deterministic Guardrails**: The `Risk Manager` checks the database for user-defined limits (e.g., Max Single Transaction). If a trade exceeds `$10,000`, it is instantly rejected.
  2. **Heuristic AI Audit**: The transaction payload is sent to the Groq Safety Oracle. The Oracle analyzes the "To" address and the context to ensure it isn't interacting with a known scam or drainer contract.

### 4. The Hands: Execution & Treasury Layer
This is where the AI's intent becomes an on-chain reality.
* **Component**: `TreasuryAccountService` & `ExecutionService`.
* **Flow**: Private keys are securely sandboxed in `.env` and are **never** exposed to APIs. When an agent decides to execute a trade, the Execution service pulls the secure key, constructs the transaction locally, signs it, and broadcasts it to the blockchain RPC.

---

## 🔌 Protocol Integrations

AgentOS supports a vast array of DeFi protocols, seamlessly integrated into the Execution Layer.

### On-Chain EVM Executions (0x, Li.Fi, Aave, Arc)
For standard protocols on Ethereum, Polygon, or Arc, the system uses standard Web3 integration:
1. The agent requests a quote from the protocol's REST API (e.g., `api.0x.org`).
2. The API returns transaction data (`to`, `value`, `data`).
3. The `ExecutionService` builds the raw EVM transaction, signs it locally with the `AGENT_OPERATOR` private key, and pushes it to the blockchain node.

### Off-Chain Structured Signatures (Hyperliquid, Polymarket)
For orderbook or specialized protocols, standard smart contract calls aren't used.
1. The agent formulates a trade intent (e.g., *Long BTC*).
2. The `HyperliquidExecutionService` constructs an **EIP-712 Structured Data** payload.
3. The payload is signed locally, and the cryptographic signature is sent via a standard HTTP POST request to the protocol's matching engine.

---

## 🔄 End-to-End Execution Flow

Here is exactly what happens when you tell AgentOS to *"Optimize treasury yield"* on the Arc network:

1. **User Input** ➔ The user submits the prompt via the Dashboard.
2. **Planning** ➔ The `Network Planner` agent queries its vector memory for past strategies and creates a multi-step task list.
3. **Research** ➔ The `Market Researcher` agent fetches live APY data from Arc-native protocols.
4. **Risk Assessment** ➔ The `Risk Manager` audits the proposed allocation against the `SpendingPolicy` limits in the Governance database.
5. **AI Safety Audit** ➔ The Groq Oracle verifies the destination smart contract addresses.
6. **Execution** ➔ The `ArcExecutionService` signs the transaction and pays gas natively in USDC, executing the yield strategy on-chain.
7. **Observability** ➔ The frontend Trace Explorer lights up, showing the user the exact reasoning chain and the final Arc block explorer URL.
