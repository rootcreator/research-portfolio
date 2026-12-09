# 🤖 AgentOS 

![License](https://img.shields.io/badge/license-MIT-blue)
![Network](https://img.shields.io/badge/network-Arc_Testnet-orange)
![Frontend](https://img.shields.io/badge/frontend-Next.js_14-black)
![Backend](https://img.shields.io/badge/backend-Django_Channels-darkgreen)

**AgentOS** is a production-grade Autonomous Economic Agent Operating System built natively for the **Arc Blockchain**. 

It provides a secure, observable, and intelligent runtime for AI agents to plan, reason, and execute financial transactions autonomously. By leveraging the Arc network's **native USDC gas** mechanics, AgentOS achieves deterministic, dollar-denominated treasury management and sub-second execution speeds.

---

## ✨ Key Features

* 🧠 **Intelligence Layer**: Multi-agent orchestration (Planners, Researchers, Executors) powered by cutting-edge LLMs (Llama 3, Claude, GPT) via OpenRouter.
* 🛡️ **Immune System (Governance)**: Real-time spending policies, max-transaction limits, and an integrated **Groq AI Safety Oracle** to heuristically audit smart contract interactions and prevent drainer attacks.
* ⚡ **Arc Native Execution**: Sandboxed local EIP-712 and EVM transaction signing. Agents pay for gas natively in USDC on the Arc Testnet.
* 📊 **Real-time Observability**: A Next.js Governance Dashboard with WebSocket-powered trace feeds, giving humans x-ray vision into the agents' reasoning, vector memories, and live network states.

---

## 🏗️ Architecture

AgentOS is designed with a strict separation of concerns, ensuring private keys are never exposed to external APIs. The system is divided into four distinct layers:
1. **The Brain** (Orchestration)
2. **The Nervous System** (Observability & Memory)
3. **The Immune System** (Governance & Safety)
4. **The Hands** (Execution & Treasury)

For a deep dive into the system's design and protocol integrations, please read our [Architecture Documentation](/Documentation/ARCHITECTURE.md).

---

## 🚀 Getting Started

### Prerequisites
* Python 3.10+
* Node.js 18+
* PostgreSQL (or Supabase)

### 1. Backend Setup (Django + Channels)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
pip install -r requirements.txt
```

**Environment Variables:**
Create a `.env` file in the `backend` directory. You will need:
*   `ARC_RPC_URL` (Arc Testnet RPC)
*   `AGENT_OPERATOR_PRIVATE_KEY` (Wallet funded with testnet USDC)
*   `OPENROUTER_API_KEY` & `GROQ_API_KEY`
*   `LIVE_EXECUTION_MODE=False` (Set to `True` for live Arc execution)

```bash
python manage.py migrate
python manage.py runserver
```

### 2. Frontend Setup (Next.js)
```bash
cd frontend
npm install
npm run dev
```
Navigate to `http://localhost:3000` to access the Governance Hub and Agent Dashboard.

---

## 🏆 Hackathon Context

AgentOS was built to showcase the power of **AI-driven agentic commerce** on the Arc network. By solving the two biggest hurdles to autonomous AI finance—**gas token volatility** and **smart contract security**—AgentOS proves that enterprise-grade AI workforces are ready for production.

---

## 📄 License
This project is licensed under the MIT License.
