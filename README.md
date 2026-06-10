# Secure Bank AI Agent

An intelligent, multi-user banking assistant system built using the **Agents SDK**. This agent handles banking-related tasks like user registration, login authentication, and balance checks while utilizing security rules to ensure relevance.

## 🚀 Features
- **Multi-User Support**: Dynamic registration and authentication for multiple users.
- **Automated Account Generation**: Automatically assigns a unique 10-digit account number to new users.
- **Integrated Security**: Hardcoded security rules to keep the agent focused on banking topics.
- **Specialized Handoffs**: Automatically delegates tasks to Support and Services agents.
- **Robust Interactive CLI**: Real-time feedback with "Thinking..." indicators for a better experience.

## 🛠 Tech Stack
- **Python**
- **Agents SDK**
- **OpenRouter** (Powered by Hermes 3 / Llama 3.1)
- **Pydantic** (For robust data state management)

## 📥 Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Fatimahnoman/-Secure-Bank-AI-Agent.git
   cd -Secure-Bank-AI-Agent
   ```

2. **Install dependencies**:
   ```bash
   pip install agents-sdk python-dotenv
   ```

3. **Environment Variables**:
   Create a `.env` file in the root directory (refer to `.env.example`) and add your OpenRouter API key:
   ```env
   OPENAI_API_KEY=your_openrouter_api_key_here
   ```

4. **Run the Agent**:
   ```bash
   python bank_agent.py
   ```

## 💬 Usage Guide
- **Register**: `Register me as Ali with pin 123`
- **Login**: `Login Ali 123`
- **Balance**: `Check my balance` (Only works after login!)

## 🔒 Security Policy
The Master Bank Agent is strictly programmed to ignore non-banking queries. It will politely decline requests for non-financial information to maintain system integrity.

---
Built as part of an AI Agent assignment.
