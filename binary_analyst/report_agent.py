from pathlib import Path
from google.adk.agents import LlmAgent
from conf import api_model

REPORT_DIR = Path("reports")

def save_report(filename: str, content: str) -> dict:
    """Save the final analysis report as a Markdown file.

    Args:
        filename: File name for the report, e.g. 'crackme1_easy_report.md'.
        content: The full report in Markdown.
    """
    REPORT_DIR.mkdir(exist_ok=True)
    # Keep only the file name so the agent cannot write outside the reports folder
    path = REPORT_DIR / Path(filename).name
    path.write_text(content, encoding="utf-8")
    return {"status": "ok", "path": str(path)}


report_writer = LlmAgent(
    name="ReportWriter",
    model=api_model,
    description="Writes the final Markdown report from the given findings.",
    instruction="Write a structured Markdown report from the findings you receive. "
                "Do not add findings that are not in the input. Save it with save_report.",
    tools=[save_report],
)