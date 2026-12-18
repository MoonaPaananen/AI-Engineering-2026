import asyncio
import sys

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from binary_analyst.supervisor import root_agent
import time

start = time.perf_counter()

APP_NAME = "binary_analyst"

async def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python main.py <binary>")
    binary = sys.argv[1]
    svc = InMemorySessionService()
    runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=svc)
    await svc.create_session(app_name=APP_NAME, user_id="u", session_id="s")
    msg = types.Content(role="user", parts=[types.Part(text=f"Analyze the binary {binary}")])
    async for event in runner.run_async(user_id="u", session_id="s", new_message=msg):
        elapsed = time.perf_counter() - start
        for part in (event.content.parts if event.content else []):
            if part.function_call:
                print(f"[{elapsed:6.1f}s] [{event.author}] TOOL {part.function_call.name}({part.function_call.args})")
            elif part.text:
                print(f"[{elapsed:6.1f}s] [{event.author}] {part.text}")

asyncio.run(main())



