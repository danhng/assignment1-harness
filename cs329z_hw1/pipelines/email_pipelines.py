import json
import logging
from typing import Callable
from cs329z_hw1.data import email_text, load_emails
from cs329z_hw1.llm import LM
from cs329z_hw1.pipelines.bm25 import BM25_Index
from cs329z_hw1.types import Email, LMCallable
from cs329z_hw1.tokenizer import tokenize
lm = LM() # the model we grade with

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('main')

VALID_CATEGORIES = {"urgent", "normal", "ignore"}

with open('cs329z_hw1/pipelines/prompt_system_email_urgent_summary.md') as fp:
  prompt_summary_urgent = fp.read()
with open('cs329z_hw1/pipelines/prompt_system_email_normal_summary.md') as fp:
  prompt_summary_normal = fp.read()
with open('cs329z_hw1/pipelines/prompt_system_email_priority_prompt.md') as fp:
  prompt_email_priority = fp.read()
with open('cs329z_hw1/pipelines/prompt_system_email_qa.md') as fp:
  PROMPT_SYSTEM_EMAIL_QA = fp.read()
  
EMAIL_QA_STATUS_SUCCESS = "1"
EMAIL_QA_STATUS_NEXT_QUERY = "0"
EMAIL_QA_STATUS_FAILED = "-1"

EMAIL_QA_MAX_HOP = 3
EMAIL_QA_TOP_K = 5
EMAIL_QA_DEFAULT_RETURN =  {"answer":None, "support": []}


def check_contract(reply): 
  default_return = {"category":"unknown", "reason":"incorrect lm reply"}  
  try:
      data = json.loads(reply)
      if not isinstance(data, dict):
        return default_return                      # JSON, but wrong shape
      cat = data.get("category")
      if cat not in VALID_CATEGORIES: 
        return default_return
      return data
  except json.JSONDecodeError:
      return  default_return                   # not JSON at all

def run_priority(email: Email, lm: LMCallable) -> dict:
    """Problem (priority).

    Classify one email for its recipient, calling the model through ``lm``.
    Return {"category": "urgent" | "normal" | "ignore" | "unknown", "reason": str}.
    ``unknown`` means the reply stated no label.

    Rules the tests check:
    * Whatever the model replies, ``category`` is one of the four lower-case
      values and ``reason`` is a non-empty string.
    * A reply with no label word in it (empty, whitespace, text that names
      none of the three) gives "unknown", not a guess.
    * Live: the real model never gets "unknown".
    * The function does not raise and does not modify ``email``.
    * Live: at least 85% agreement with tests/fixtures/priority_gold.json.
    """
    reply = lm([{"role": "system", "content": prompt_email_priority}, {"role": "user", "content": json.dumps(email)}])
    return check_contract(reply)

def run_priority_list(emails: list[Email], lm: LMCallable) -> dict:

    replies = [lm([{"role": "system", "content": prompt_email_priority}, {"role": "user", "content": json.dumps(email)}]) for email in emails]
    replies_checked_contract = [check_contract(reply) for reply in replies]
    ids = [email["id"] for email in emails]
    by_id = dict(zip(ids, replies_checked_contract))
    return by_id

def _lm_simple(system_prompt, user_message, lm):
  return lm([{"role": "system", "content": system_prompt}, {"role": "user", "content": user_message}])
    

def run_daily_digest(emails: list[Email], lm: LMCallable) -> str:
    """Problem (daily_digest).

    ``emails`` is a list of emails from one calendar day (UTC date); it may
    be empty. Return the morning summary as a string.

    Rules the tests check:
    * Returns a string for every model reply, and for an empty day.
    * The function does not modify ``emails``.
    * Live (tests/fixtures/digest_days.json): the digest is not empty and
      at most 300 words (``len(digest.split())``) as the model wrote it; for
      each gold urgent email it contains the name of the company, project or
      site that email is about; it contains no term listed for the gold
      ignore emails.
    """
    email_ids = [email["id"] for email in emails]
    emails_dict = dict(zip(email_ids, emails))
    logger.info(emails_dict )
    
    # step 1. break emails into priority queues as per label. 
    responses = run_priority_list(emails, lm) # id -> {label: urgent, reason: ...}
    with open('cs329z_hw1/pipelines/summary_template.txt') as fp:
      template = fp.read()
    urgent_indices = [indices for indices, rep in responses.items() if rep["category"] == "urgent"]
    emails_urgent = [emails_dict[urgent_index] for urgent_index in urgent_indices]
    
    # step 2. prepare the answer template.
    template = str.replace(template, "<total_email>", str(len(emails)))
    
    # step 3. Append the urgent email summary (incl company name, project or site)
    emails_urgent_summary = _lm_simple(prompt_summary_urgent, json.dumps(emails_urgent), lm)
    logger.info(f"Summary of urgent: {emails_urgent_summary}")
    template = str.replace(template, "<urgent_emails_summary>", emails_urgent_summary)
    
    # step 4. Append the normal, unknown part. 
    normal_indices = [indices for indices, rep in responses.items() if rep["category"] != "urgent" and rep["category"] != "ignore"]
    emails_normal = [emails_dict[normal_index] for normal_index in normal_indices]
    word_count_left = 300 - len(template.split())
    prompt_summary_normal_new = str.replace(prompt_summary_normal, "%word_count%", str(word_count_left))
    emails_normal_summary = _lm_simple(prompt_summary_normal_new, json.dumps(emails_normal), lm)
    template = str.replace(template, "<normal_emails_summary>", emails_normal_summary)
    
    print(template)
    return template
  
def _run_email_qa_internal(question: str,  index: BM25_Index, archive, max_hop = 3, k = 5):
    """Problem (email_qa).

    Answer ``question`` from the email archive. ``search(query, k)`` returns
    the top-k emails for a query (the tests build it from YOUR BM25 index;
    you choose k). Return {"answer": str | None, "support": list[str]};
    ``answer`` is None when no answer was found.

    Rules the tests check:
    * ``search`` is called at most 3 times per question (the hop budget),
      whatever the model replies.
    * ``support`` is a list of email ids, each the id of an email that
      ``search`` returned during this call. It may be empty.
    * The function does not raise when ``search`` returns no emails or the
      model's reply follows no format.
    * Live (tests/fixtures/email_qa.json): at least 70% of the answers
      contain an accepted answer, and the ``support`` of every correct
      answer includes at least one gold email.
    """
    
    # Step 1. run bm25 on question. 
    with open('cs329z_hw1/pipelines/prompt_user_email_qa.txt') as fp:
      prompt_email_qa = fp.read()
    
    next_query = question
    
    for i in range(max_hop): 
      index_results = index.search(next_query, k)
      emails = [archive[result[0]] for result in index_results]
      prompt_user_new = prompt_email_qa
      prompt_user_new = prompt_user_new.replace("{question}", question)
      prompt_user_new = prompt_user_new.replace("{emails}", json.dumps(emails))
      response = _lm_simple(PROMPT_SYSTEM_EMAIL_QA, prompt_user_new, lm)
      try:
        data = json.loads(response)
        if data["status"] == EMAIL_QA_STATUS_SUCCESS:
          return {"answer":data["answer"], "support":data["support"]}  
        if data["status"] == EMAIL_QA_STATUS_FAILED:
          return {"answer":None}  
        if data["status"] == EMAIL_QA_STATUS_NEXT_QUERY:
          next_query = data["next_query"]
      except (KeyError, json.JSONDecodeError):
        return EMAIL_QA_DEFAULT_RETURN   
    return EMAIL_QA_DEFAULT_RETURN
  


def run_email_qa(
    question: str,
    search: Callable[[str, int], list[Email]],
    lm: LMCallable,
) -> dict:
    """Problem (email_qa).

    Answer ``question`` from the email archive. ``search(query, k)`` returns
    the top-k emails for a query (the tests build it from YOUR BM25 index;
    you choose k). Return {"answer": str | None, "support": list[str]};
    ``answer`` is None when no answer was found.

    Rules the tests check:
    * ``search`` is called at most 3 times per question (the hop budget),
      whatever the model replies.
    * ``support`` is a list of email ids, each the id of an email that
      ``search`` returned during this call. It may be empty.
    * The function does not raise when ``search`` returns no emails or the
      model's reply follows no format.
    * Live (tests/fixtures/email_qa.json): at least 70% of the answers
      contain an accepted answer, and the ``support`` of every correct
      answer includes at least one gold email.
    """
 # Step 1. run bm25 on question. 
    with open('cs329z_hw1/pipelines/prompt_user_email_qa.txt') as fp:
      prompt_email_qa = fp.read()
    next_query = question
    for i in range(EMAIL_QA_MAX_HOP): 
      index_results = search(next_query, EMAIL_QA_TOP_K)
      prompt_user_new = prompt_email_qa
      prompt_user_new = prompt_user_new.replace("{question}", question)
      prompt_user_new = prompt_user_new.replace("{emails}", json.dumps(index_results))
      response = lm([{"role": "system", "content": PROMPT_SYSTEM_EMAIL_QA}, {"role": "user", "content": prompt_user_new}])
      try:
        data = json.loads(response)
        if data["status"] == EMAIL_QA_STATUS_SUCCESS:
          return {"answer":data["answer"], "support":data["support"]}  
        if data["status"] == EMAIL_QA_STATUS_FAILED:
          return {"answer":None}  
        if data["status"] == EMAIL_QA_STATUS_NEXT_QUERY:
          next_query = data["next_query"]
      except (KeyError, json.JSONDecodeError):
        return EMAIL_QA_DEFAULT_RETURN   
    return EMAIL_QA_DEFAULT_RETURN