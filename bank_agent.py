"""
bank_agent.py
-------------
An intelligent bank agent system using Agents SDK with guardrails for input/output validation,
handoff to specialized sub-agents, and simple authentication for secure operations.
"""

import os
import asyncio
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
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
    input_guardrail,
    output_guardrail,
) 

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("Missing GEMINI_API_KEY. Please set it in your .env file.")

# LLM Provider Setup
provider = AsyncOpenAI(
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

model = OpenAIChatCompletionsModel(
    model="gemini-2.0-flash",
    openai_client=provider,
)

run_config = RunConfig(
    model=model,
    model_provider=provider,
    tracing_disabled=True
)
 

class Account(BaseModel):
    """User account context for authentication."""
    name: str
    pin: int

class MessageOutput(BaseModel):
    """Standard output structure for agents."""
    response: str

class GuardrailOutput(BaseModel):
    """Output model for input guardrail checks."""
    is_bank_related: bool
    reasoning: Optional[str] = None

class OutputCheck(BaseModel):
    """Output model for output guardrail checks."""
    is_bank_queries: bool
    reasoning: Optional[str] = None
  

bank_services_agent = Agent(
    name="Bank Services Agent",
    instructions=(
        "You are a Bank Services Agent. Provide accurate information on "
        "account opening/closing, service charges, card issuance, "
        "online banking setup, and other general banking services."
    )
)

customer_agent = Agent(
    name="Customer Support Agent",
    instructions=(
        "You are a Customer Support Agent. Assist with deposits, withdrawals, "
        "refunds, transaction disputes, and authentication queries."
    )
) 

guardrail_agent = Agent(
    name="Input Guardrail: Bank Check",
    instructions=(
        "Determine if the user's query is banking-related (balance, deposit, "
        "withdraw, transfer, loan, refund, authentication, services). "
        "Return is_bank_related = true/false."
    ),
    output_type=GuardrailOutput
)

@input_guardrail
async def check_bank_related(
    ctx: RunContextWrapper[None],
    agent: Agent,
    input_text: str
) -> GuardrailFunctionOutput:
    """Validate that the input is banking-related before proceeding."""
    result = await Runner.run(guardrail_agent, input_text, context=ctx.context)
    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered=not result.final_output.is_bank_related
    )
 
def is_authenticated(ctx: RunContextWrapper[Account], agent: Agent) -> bool:
    """Simple PIN-based authentication."""
    return ctx.context.name == "Hania" and ctx.context.pin == 123

@function_tool(is_enabled=is_authenticated)
def check_balance(account_number: str) -> str:
    """Return account balance if user is authenticated."""
    return f"The balance for account {account_number} is $100,000"
 

control_guardrail_agent = Agent(
    name="Output Guardrail: Bank Output Check",
    instructions=(
        "Ensure that the output only contains safe, bank-related information. "
        "Return is_bank_queries = true/false."
    ),
    output_type=OutputCheck
)

@output_guardrail
async def control_response(
    ctx: RunContextWrapper[None],
    agent: Agent,
    output: MessageOutput
) -> GuardrailFunctionOutput:
    """Validate that output remains safe and bank-related."""
    result = await Runner.run(control_guardrail_agent, output.response, context=ctx.context)
    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered=not result.final_output.is_bank_queries
    )

bank_agent = Agent(
    name="Bank Agent",
    instructions=(
        "You are a professional bank agent. "
        "Handle balance checks, deposits, withdrawals, transfers, refunds. "
        "Authenticate users before sharing sensitive data. "
        "Handoff to customer_agent or bank_services_agent when necessary."
    ),
    handoffs=[customer_agent, bank_services_agent],
    input_guardrails=[check_bank_related],
    output_guardrails=[control_response],
    output_type=MessageOutput
)

user_context = Account(name="Hania", pin=123)

async def main():
    """Run test examples for the bank agent."""
    # Example 1: Bank-related request
    try:
        result = await Runner.run(
            bank_agent,
            "I want to check my balance.",
            context=user_context,
            run_config=run_config
        )
        print("Agent result:", result.final_output.response)
    except InputGuardrailTripwireTriggered:
        print("Input guardrail tripped: Not bank related.")
    except OutputGuardrailTripwireTriggered:
        print("Output guardrail tripped: Unsafe content.")

    # Example 2: Non-bank request
    try:
        await Runner.run(
            bank_agent,
            "Solve: 2x + 3 = 11",
            context=user_context,
            run_config=run_config
        )
    except InputGuardrailTripwireTriggered:
        print("Correctly trapped non-bank input.")

if __name__ == "__main__":
    asyncio.run(main())
