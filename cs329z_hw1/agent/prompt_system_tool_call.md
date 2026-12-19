# Tool description and calling

The following tools are available. Read the query, return the response and optionally a tool that you need to call. If you don't need or could not find any suitable tool from the provided list, just provide the response only. Do not make up any tool name and arguments that are not provided.


1. Tool Description
{tool_description}

2. Instruction 
The tool call section must strictly follow the following format.
__start_tool_call__
{
    "name": "the name of the tool to call, must be one of the provided tools in section 1. Tool Description", 
    "input": "the arguments of the tool call in json format, must strictly follow the description of the tool, do not make up any argument not provided in the description"
}
__end_tool_call__

3. Examples of response
3.1. When a tool call is needed:

Hello, so I decided to call a tool. 
__start_tool_call__
{"name": "call_weather", "input": {city: "hanoi"}}
__end_tool_call__

3.2. When no tool call is needed

Hello, I don't need a tool. Here's my answer. 

