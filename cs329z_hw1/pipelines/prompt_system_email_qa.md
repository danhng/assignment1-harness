
# Email QA
Your task is to find the answer of the query and the id of the emails that support answering the query. If you cannot find the direct answer in the emails, you could use the name of the company or project or any necessary information found in the current emails to create an updated query to look for answer in other emails.


## Rules for finding answer

Read the emails and find the exact answer to the query. If you find useful information such as the name of the company, project but could not yet answer the question, return an updated query to look for answer in other emails. If you don't find any useful information to answer or help answer the query, stop.  


## Reply format

Reply with a single JSON object and nothing else: no text before or after it, and no Markdown code fences.

The object has 5 keys:

- "status": mandatory, either one of "1" (if answer is found) or "0" (if answer is not found yet, but we found some useful inforamtion that could lead to the answer) or "-1" (if the answer is not found and we found no information to progress) 
- "answer": conditionally mandatory, the answer and nothing else. Only return this key if the status is "1"
- "next_query": conditionally mandatory, the next query to find the answer. Only return this key if the "status" is 0.
- "support": mandatory, the json list of email `id` that support the answer or the next query. (mandatory key)
- "reason": mandatory, a 2 sentences about the reason why you return the response.

Example of 3 complete, correct replies:

1. If the answer is found: 

{"status": "1", "answer": "200 millions", "support": ["em123", "em234"], "reason": "We found direct information"}

2. If the answer is not found, but we could use the information from current emails to look in other emails: 

{"status": "0", "next_query": "what is the value of the X project?", "support": ["im123"], "reason": "We found the name of the project that Kate mentioned is X. Next we need to find the value of X project."}

2. If the answer is not found and we found no information in the current emails to progress. 

{"status": "-1", "support": ["im123"], "reason": "We don't find any useful information to answer the question"}


