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
            # tool_call_pattern = r""+TOOL_CALL_START_MARKER+"(.*?)"+TOOL_CALL_END_MARKER
            seek_idx = 0
            text_idxs = list()
            
            #loop while still found next search begin marker
            while seek_idx != -1 and seek_idx < len(response):
                start_begin_marker_idx = response.find(TOOL_CALL_START_MARKER, seek_idx)
                #stop if no more begin marker is found
                if start_begin_marker_idx == -1:
                    text_idxs.append((seek_idx, len(response))) # if not found begin marker then flush text idx as the end of response
                    break
                text_idxs.append((seek_idx, start_begin_marker_idx)) # add the text before <start marker>
                
                #find the next tool call in json (this also handles the nested tool call string inside args)
                tool_call_next, tool_call_end_idx = json.JSONDecoder().raw_decode(response, idx=response.find("{", start_begin_marker_idx+len(TOOL_CALL_START_MARKER)))
                tool_call_raw_list.append(tool_call_next)
                
                # advance to the next index (after <end>)
                seek_idx = response.find(TOOL_CALL_END_MARKER, tool_call_end_idx) + len(TOOL_CALL_END_MARKER)

            # more than 1 tool call -> error
            if (len(tool_call_raw_list) > 1): 
                return ParsedResponse(response, None, f"The number tool calls exceed 1. Got: {len(tool_call_raw_list)}")  
            # no tool call -> just return the text
            if (len(tool_call_raw_list) == 0): 
                return ParsedResponse(response, None, None)  
            
            # join the text
            text_stripped_array = [response[text_idx_pair[0]:text_idx_pair[1]].strip() for text_idx_pair in text_idxs]        
            text_final = " ".join(text_stripped_array)
            #parse the json tool call 
            tool_call_dict = tool_call_raw_list[0]
            return ParsedResponse(text_final, ToolCall(tool_call_dict[TOOL_CALL_KEY_TOOL_NAME], tool_call_dict[TOOL_CALL_KEY_TOOL_ARGS]), None)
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