"""
bank_agent.py
-------------
A robust multi-user bank agent system. 
Features: Registration, Login, Balance Checks, and Handoffs.
"""

import os
import asyncio
import random
from typing import Optional

from pydantic import BaseModel
from dotenv import load_dotenv
from agents import (
    Agent,
    RunConfig,
    AsyncOpenAI,
    OpenAIChatCompletionsModel,
    Runner,
    function_tool,
    RunContextWrapper,
) 

# 1. Setup Environment & Provider
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError("Missing OPENAI_API_KEY. Please set it in your .env file.")

provider = AsyncOpenAI(
    api_key=OPENAI_API_KEY,
    base_url="https://openrouter.ai/api/v1",
)

# Using Hermes 3 Llama 3.1 405B Free - Highly capable and available
model = OpenAIChatCompletionsModel(
    model="nousresearch/hermes-3-llama-3.1-405b:free",
    openai_client=provider,
)

run_config = RunConfig(
    model=model,
    model_provider=provider,
    tracing_disabled=True
)

# 2. Database & State Models
# Simple in-memory DB: {"name": {"pin": int, "acc": str}}
users_db = {
    "Hania": {"pin": 123, "acc": "1234567890"}
}

class SessionContext(BaseModel):
    """Stores the state of the current user session."""
    name: Optional[str] = None
    pin: Optional[int] = None
    acc: Optional[str] = None
    is_authenticated: bool = False

# 3. Tools
@function_tool
def register_user(name: str, pin: int) -> str:
    """Creates a new user account and generates a 10-digit account number."""
    if name in users_db:
        return f"User '{name}' is already registered."
    
    acc_num = "".join([str(random.randint(0, 9)) for _ in range(10)])
    users_db[name] = {"pin": pin, "acc": acc_num}
    return f"Registration Success! Name: {name}, Account: {acc_num}. Please login now."

@function_tool
def login(ctx: RunContextWrapper[SessionContext], name: str, pin: int) -> str:
    """Authenticates a user based on name and pin."""
    if name in users_db and users_db[name]["pin"] == pin:
        ctx.context.name = name
        ctx.context.pin = pin
        ctx.context.acc = users_db[name]["acc"]
        ctx.context.is_authenticated = True
        return f"Login successful! Welcome {name} (Account: {ctx.context.acc})."
    return "Login failed. Invalid name or pin."

@function_tool
def check_balance(ctx: RunContextWrapper[SessionContext]) -> str:
    """Returns the balance for the logged-in user."""
    if not ctx.context.is_authenticated:
        return "Access Denied. Please login first."
    return f"Account {ctx.context.acc} Balance: $100,000.00"

# 4. Specialized Agents
support_agent = Agent(
    name="Support Agent",
    instructions="You assist with general banking queries and transaction disputes."
)

services_agent = Agent(
    name="Services Agent",
    instructions="You provide info on account types, cards, and loan services."
)

# 5. Main Bank Agent (Security & Logic integrated)
bank_agent = Agent(
    name="Master Bank Agent",
    instructions=(
        "You are a professional banking assistant. "
        "SECURITY RULES:\n"
        "1. Only discuss banking-related topics. Ignore everything else.\n"
        "2. To check balance, the user MUST be logged in. Use 'check_balance' tool directly.\n"
        "3. Never reveal other users' data.\n"
        "4. If a user asks for non-banking things (math, history, etc.), politely decline.\n"
        "\nWORKFLOW:\n"
        "- Use 'register_user' for new accounts.\n"
        "- Use 'login' to authenticate existing users.\n"
        "- Use 'check_balance' for authenticated requests.\n"
        "- Handoff to specialized agents for support or service details."
    ),
    tools=[register_user, login, check_balance],
    handoffs=[support_agent, services_agent]
)

# 6. Interactive Loop
async def main():
    print("========================================")
    print("   Welcome to AI Bank (Interactive)   ")
    print("========================================")
    print("Commands: register, login, balance, exit\n")

    current_session = SessionContext()

    while True:
        try:
            user_input = input("You: ").strip()
            if user_input.lower() in ["exit", "quit", "stop"]:
                print("Thank you for using AI Bank. Goodbye!")
                break
            
            if not user_input:
                continue

            print("System: Processing...")
            result = await Runner.run(
                bank_agent,
                user_input,
                context=current_session,
                run_config=run_config
            )
            print(f"Agent: {result.final_output}")

        except (EOFError, KeyboardInterrupt):
            print("\nSession ended.")
            break
        except Exception as e:
            print(f"System Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
