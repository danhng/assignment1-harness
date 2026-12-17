import jsonschema

from cs329z_hw1.types import ToolResult, ToolSpec

TOOL_REGISTRY_KEY_NAMES = "name"
TOOL_REGISTRY_KEY_DESCRIPTION = "description"
TOOL_REGISTRY_KEY_PARAMETERS = "parameters"

TOOL_REGISTRY_RESULT_INVALID_ARGS = "invalid_args"
TOOL_REGISTRY_RESULT_UNKNOWN_TOOLS = "unknown_tool"
TOOL_REGISTRY_RESULT_OK = "ok"
TOOL_REGISTRY_RESULT_TOOL_ERROR = "tool_error"

class ToolRegistry(): 
    
    def __init__(self, list_toolbox: list[ToolSpec]): 
        self.tool_map: dict[str, ToolSpec]= {}
        for tool in list_toolbox: 
            self.tool_map[tool.name] = tool
        
    
    """
    () -> list[dict] One dict per tool, in registration order, with
    exactly the keys name, description, and parameters. This is all the model sees of a
    tool.
    """
    def schemas(self): 
        output = list()
        for name, tool in self.tool_map.items(): 
            output.append({TOOL_REGISTRY_KEY_NAMES: name, TOOL_REGISTRY_KEY_DESCRIPTION: tool.description, TOOL_REGISTRY_KEY_PARAMETERS: tool.parameters})
        return output
    
    """
    Look up
    the tool and check args against its parameters schema. Return the unknown_tool
    or invalid_args result, or None if the call can run. It never calls the tool and never
    raises. Use jsonschema.Draft202012Validator for the check
    """
    def validate(self, name, args) -> ToolResult|None: 
        if name not in self.tool_map: 
            return ToolResult(TOOL_REGISTRY_RESULT_UNKNOWN_TOOLS, f"Unknown tool: {name}")
        try: 
            jsonschema.validate(args, self.tool_map[name].parameters)
        except jsonschema.ValidationError as e: 
            return ToolResult(TOOL_REGISTRY_RESULT_INVALID_ARGS, repr(e))
        return None
    
    """
    Validate, then run the tool. It always returns a ToolResult and never raises
    """
    def execute(self, name, args) -> ToolResult: 
        validate_result = self.validate(name, args)
        if validate_result != None: 
            return validate_result
        try: 
            result = self.tool_map[name].fn(**args)
            return ToolResult(TOOL_REGISTRY_RESULT_OK, str(result))
        except Exception as e: 
            return ToolResult(TOOL_REGISTRY_RESULT_TOOL_ERROR, repr(e))
        
        