import os
from google.genai import types
from google.adk.agents import Agent

root_agent = Agent(
        name = "content_orchestrator",
        model = "gemini-2.5-flash",
        description = "An orchestrator agent that delegates content summarization tasks to specialized sub-agents.",
        instruction=f"""
        You are the central Content Onboarding Orchestrator.
        Your job:
            1. Receive a high-level request.
            2. Delegate to the appropriate specialized agents (sub-agents).
            - For summarization tasks, delegate to the 'summarizing_agent'.
        Do NOT perform the tasks yourself; always delegate to sub-agents.
        3. Combine their answers into a cohesive report.
        4. Always end with a '---JSON SUMMARY---' block.

        Do NOT fabricate data. Rely on the agents.
        """,
        sub_agents = ["summarizing_agent"],
        tools = [],
        generate_content_config=types.GenerateContentConfig(
        temperature=0.2,
        max_output_tokens=9216
    )
)