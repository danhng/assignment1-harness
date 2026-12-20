import json
import logging

from cs329z_hw1.llm import LM
from cs329z_hw1.pipelines.email_pipelines import _run_email_qa_internal, run_priority, run_daily_digest, run_email_qa
from cs329z_hw1.agent.tool_call import ToolProtocol



logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('main')
lm = LM() # the model we grade with


if __name__ == '__main__':
    # test_reply = "Hello how are you __start_tool_call__{\"name\": \"thanh\", \"input\":{\"a\": 1}}__end_tool_call__"
    test_reply = "Hello how are you __start_tool_call__{\"name\": \"thanh\", \"input\":{\"a\": 1}}__end_tool_call__ This is part 2 __start_tool_call__{\"name\": \"thanh\", \"input\":{\"a\": 1}}__end_tool_call__"
    # test_reply = "abc__start_tool_call__{\"name\": \"thanh\", \"input\":{\"a\": 1}}__end_tool_call__"
    # print(json.JSONDecoder().raw_decode(test_reply, idx=3))
    response = ToolProtocol.run_parse_response_2(test_reply)
    print(response)
    

    # ddas<Start>{"hello":"call","arg":{key:"<Start> ... <End>"}} <End> cds <Start>{"hello":"call"}<End>