import json

from cs329z_hw1.types import ParsedResponse

with open('cs329z_hw1/agent/prompt_system_tool_call.md') as fp:
  prompt_system_tool_call = fp.read()


def run_render_tools(schemas: list[dict]) -> str: 
    tool_description = json.dumps(schemas)
    prompt = prompt_system_tool_call.replace("{tool_description}", tool_description)
    return prompt
    