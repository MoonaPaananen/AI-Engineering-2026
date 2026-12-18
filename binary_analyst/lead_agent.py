from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool

from conf import api_model
from .triage_agent import triage_agent
from .decompiler_agent import decompiler_agent
from .report_agent import report_writer

root_agent = LlmAgent(
    name="LeadAnalyst",
    model=api_model,
    instruction="""You lead a binary analysis. 
1. Call TriageAgent with the binary path.
2. Call DecompilerAgent for every program function found by the triage (at most 5),
   with the path, function name and related triage findings
3. Call ReportWriter with all findings, including security issues.
""",
    tools=[
        AgentTool(agent=triage_agent),
        AgentTool(agent=decompiler_agent),
        AgentTool(agent=report_writer),
    ],
)
