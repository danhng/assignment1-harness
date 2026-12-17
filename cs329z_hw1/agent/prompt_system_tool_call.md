# Tool description and calling

The following tools are available. Read the query, return the response and optionally a tool that you need to call. If you don't need or could not find any suitable tool from the provided list, just provide the response only. Do not make up any tool name and arguments that are not provided.


1. Tool Description
{tool_description}

1. Instruction 
The responses strictly follow the following JSON format. 
{
    "type": "the type of response, either of 'text' or 'tool_use'", 
    "text": "the response", 
    "name": "the name of the tool to call, must be one of the provided tools in section 1. Tool Description", 
    "input": "the arguments of the tool call in json format, must strictly follow the description of the tool, do not make up any argument not provided in the description"
}

1. Examples of response
- When a tool call is needed:

{"type": "tool_use", "name": "call_weather", "input": {city: "hanoi"}, "text" : "We need to find the weather of hanoi"}
- When you don't need to call a tool or you could not find the tool you need:

{"type": "text", "text": "the capital of vietnam is hanoi"}

