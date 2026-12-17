# Tool description and calling

The following tools are available. Read the query and return the tool name and arguments needed to answer the query. If you don't need any tool provided, just provide the answer. Do not return any tool name and arguments that are not provided. If you cannot find the tool you need, just simply return the response containing the reason.


1. Tool Description
{tool_description}

2. Instruction 
The responses strictly follow the following JSON format. 
{
    type: "the type of response, either of 'text' or 'tool_use'", 
    text: "the answer, only return this key when you could answer directly or the required tool is not found", 
    name: "the name of the tool, must be one of the provided tools in section 1. Tool Description", 
    input: "the arguments of the tool call in json format, must strictly follow the description of the tool, do not make up any argument not provided in the description"
}

3. Examples of response
- When a tool call is needed:
{type: "tool_use", name: "call_weather", input: {city: "hanoi"}}
- When you don't need to call a tool or you could not find the tool you need:
{type: "text", text: "the capital of vietnam is hanoi"}

