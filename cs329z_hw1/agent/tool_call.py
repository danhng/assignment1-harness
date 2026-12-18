import json

from cs329z_hw1.types import ParsedResponse, ToolCall

with open('cs329z_hw1/agent/prompt_system_tool_call.md') as fp:
  prompt_system_tool_call = fp.read()

TOOL_CALL_TYPE_TEXT = "text"
TOOL_CALL_TYPE_TOOL_USE = "tool_use"
TOOL_CALL_KEY_TEXT = "text"
TOOL_CALL_KEY_TYPE = "type"
TOOL_CALL_KEY_TOOL_NAME = "name"
TOOL_CALL_KEY_TOOL_ARGS = "input"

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
    response = ""
    try: 
        response = json.loads(text)
        type = response["type"]
        if type == TOOL_CALL_TYPE_TEXT: 
            return ParsedResponse(response[TOOL_CALL_KEY_TEXT], None, "No tool call is returned")
        if type == TOOL_CALL_TYPE_TOOL_USE: 
            args = json.loads(response[TOOL_CALL_KEY_TOOL_ARGS])
            name = response[TOOL_CALL_KEY_TOOL_NAME]
            return ParsedResponse(response[TOOL_CALL_KEY_TEXT], ToolCall(name, args))
        return ParsedResponse(response[TOOL_CALL_KEY_TEXT], None, f"Reply parse error, invalid type: {type}")
        #1. get the "text" key
        #2. feed the name and input to ToolCall if type if "tool_use"
    except json.JSONDecodeError as e:
        return ParsedResponse(response, None, str(e))

"""
run_format_tool_call: (text: str, call: ToolCall) -> str Writes a reply con-
taining text and call in your format. Parsing it must give back the same name and
args, with their JSON types.
"""
def run_format_tool_call(text: str, call: ToolCall) -> str:
    r = {}
    r[TOOL_CALL_KEY_TYPE]=  TOOL_CALL_TYPE_TOOL_USE
    r[TOOL_CALL_KEY_TEXT]=  text
    r[TOOL_CALL_KEY_TOOL_NAME]=  call.name
    r[TOOL_CALL_KEY_TOOL_ARGS]=  call.args
    return json.dumps(r)
     
