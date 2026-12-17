import json

from cs329z_hw1.types import ParsedResponse

with open('cs329z_hw1/agent/prompt_system_tool_call.md') as fp:
  prompt_system_tool_call = fp.read()


def run_render_tools(schemas: list[dict]) -> str: 
    tool_description = json.dumps(schemas)
    prompt = prompt_system_tool_call.replace("{tool_description}", tool_description)
    return prompt


"""
Returns the reply’s text (the
reply with the call removed and surrounding whitespace stripped) and its tool_call
(a ToolCall with a name and an args dict, or None). A reply may contain at most
one call. For a reply with several calls, or a call you cannot parse, set error and
return no call. Never raise.
"""
def run_parse_response(text: str) -> ParsedResponse: 
    #1. get the "text" key
    #2. feed the name and input to ToolCall if type if "tool_use"
    return None