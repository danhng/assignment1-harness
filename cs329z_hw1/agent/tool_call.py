import json
import re

from cs329z_hw1.types import ParsedResponse, ToolCall

with open('cs329z_hw1/agent/prompt_system_tool_call.md') as fp:
  prompt_system_tool_call = fp.read()

TOOL_CALL_TYPE_TEXT = "text"
TOOL_CALL_TYPE_TOOL_USE = "tool_use"
TOOL_CALL_KEY_TEXT = "text"
TOOL_CALL_KEY_TYPE = "type"
TOOL_CALL_KEY_TOOL_NAME = "name"
TOOL_CALL_KEY_TOOL_ARGS = "input"
TOOL_CALL_START_MARKER = "__start_tool_call__"
TOOL_CALL_END_MARKER = "__end_tool_call__"

class ToolProtocol():
    @staticmethod 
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
    @staticmethod
    def run_parse_response(text: str) -> ParsedResponse: 
        response = text.strip()
        try: 
            # partitions = response.partition(TOOL_CALL_START_MARKER)[2]  # Output: "target_value"
            # tool_call_detected = partitions[1] != ""
            # if not tool_call_detected: 
                # return ParsedResponse(response, None, None)
            tool_call_raw_list = list()
            tool_call_pattern = r""+TOOL_CALL_START_MARKER+"(.*?)"+TOOL_CALL_END_MARKER
            for m in re.finditer(tool_call_pattern, response, re.DOTALL):
                print(m.start(), m.end(), repr(m.group(1)))
                tool_call_raw_list.append((m.start(), m.end(), m.group(1)))
            has_tool_call = response.find(TOOL_CALL_START_MARKER) >= 0
            
            if (len(tool_call_raw_list) == 0): 
                if has_tool_call: 
                    return ParsedResponse(response, None, "End tool call marker not found. perhaps the response's cut off?")
                return ParsedResponse(response, None, None) # normal text will no tool call
            if (len(tool_call_raw_list) > 1): 
                return ParsedResponse(response, None, f"The number tool calls exceed 1. Got: {len(tool_call_raw_list)}")
            
            # iterate through the list to construct the response
            # text_idx = list()
            first_idx = 0
            text_final = ""
            for match in tool_call_raw_list: 
                # text_idx.append((first_idx, match[0]))
                text_final += response[first_idx:match[0]]
                first_idx = match[1] + 1
            if first_idx < len(response) - 1 :
                # text_idx.append((first_idx, len(response) - 1)) # last pair after last markers
                text_final += response[first_idx:len(response) - 1]
            
            #parse the json tool call 
            tool_call_dict = json.loads(tool_call_raw_list[0][2])
            return ParsedResponse(text_final.strip(), ToolCall(tool_call_dict[TOOL_CALL_KEY_TOOL_NAME], tool_call_dict[TOOL_CALL_KEY_TOOL_ARGS]), None)

            # for idx in text_idx:
                # text_final += response[idx[0]:idx[1]]
            
            # todo for loop that get tool calls
            # tool_call_raw = json.JSONDecoder.raw_decode()
            # response = json.loads(text)
            # type = response["type"]
            # if type == TOOL_CALL_TYPE_TEXT: 
            #     return ParsedResponse(response[TOOL_CALL_KEY_TEXT], None, "No tool call is returned")
            # if type == TOOL_CALL_TYPE_TOOL_USE: 
            #     args = json.loads(response[TOOL_CALL_KEY_TOOL_ARGS])
            #     name = response[TOOL_CALL_KEY_TOOL_NAME]
            #     return ParsedResponse(response[TOOL_CALL_KEY_TEXT], ToolCall(name, args))
            # return ParsedResponse(response[TOOL_CALL_KEY_TEXT], None, f"Reply parse error, invalid type: {type}")
            #1. get the "text" key
            #2. feed the name and input to ToolCall if type if "tool_use"
        except Exception as e:
            return ParsedResponse(response, None, str(e))

    """
    run_format_tool_call: (text: str, call: ToolCall) -> str Writes a reply con-
    taining text and call in your format. Parsing it must give back the same name and
    args, with their JSON types.
    """
    @staticmethod
    def run_format_tool_call(text: str, call: ToolCall) -> str:
        response = text
        dict_call_text = {}
        dict_call_text[TOOL_CALL_KEY_TOOL_NAME] = call.name
        dict_call_text[TOOL_CALL_KEY_TOOL_ARGS] = call.args
        call_text = json.dumps(dict_call_text)
        response += TOOL_CALL_START_MARKER + call_text + TOOL_CALL_END_MARKER
        return response