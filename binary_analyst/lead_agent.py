from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool
from dotenv import load_dotenv
from conf import api_model
from .triage_agent import triage_agent
from .decompiler_agent import decompiler_agent
from .report_agent import report_writer

load_dotenv()
triage_agent = triage_agent
decompiler_agent = decompiler_agent
report_writer = report_writer

root_agent = LlmAgent(
    name="LeadAnalyst",
    model=api_model,
    instruction="You lead a binary analysis. First call TriageAgent. "
                "Then call DecompilerAgent for each interesting function. "
                "When you understand the program, call ReportWriter with all findings.",
    tools=[
        AgentTool(agent=triage_agent),
        AgentTool(agent=decompiler_agent),
        AgentTool(agent=report_writer),
    ],
)
