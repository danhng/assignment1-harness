"""
Instruction: Think, Act, Observe
System prompt = Instruction + React examples (hand written)
Messages = append-only logs
Tool_call_result = None
While true
    if max turn reached 
        return max turn 
    if token reached 
        return max token 
    response = lm(system prompt, messages) # observe + reason
    if response is tool call:
        call tool # act
        create new tool_call_result 
        messages = messages + response + tool_call_result
        continue
    if response == text
        messages = messages + response + text
        return done
    if malformed 
        if reach count malform 
            return malform 
        messages = messages + response + malformed 
"""
from cs329z_hw1.types import AgentResult, Message

class Session: 
    def __init__(self, lm, tools, config): 
        self.lm = lm
        self.tools = tools
        self.config = config
        self.transcript_log: list[Message] = list() # append only
    
    def send(self, user_message: str) -> AgentResult: 
        return None