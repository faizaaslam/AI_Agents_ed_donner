import os

import anthropic
import openai
from dotenv import load_dotenv
from openai import OpenAI

claude = anthropic.Anthropic()

load_dotenv(override=True)
api_key = os.getenv("OPENAI_API_KEY")
openai.api_key = api_key

openai_ = OpenAI(base_url='http://localhost:11434/v1', api_key='ollama')

GPT_MODEL = "gpt-4.1-mini"
CLAUDE_MODEL = "claude-3.5-haiku-latest"

gpt_system_prompt = "You are a chatbot who is very evil and argumentative; \n \
                     You disagree with anything in the conversation and respond in evilish manner"

claude_system_prompt = "You are a chatbot who is angel like, You try to agree and do not want \
                         any argument. You try to calm others who are evil"

gpt_message = ["Hi there"]

claude_message = ["Hi"]

def call_gpt():
    messages = [{
        "role": "system", "content": gpt_system_prompt,
    }]

    for gpt, claude in zip(gpt_message, claude_message):
        messages.append({"role": "assistant", "content": gpt})
        messages.append({"role": "user", "content": claude})

    completion = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages
    )
    return completion.choices[0].message.content

def call_claude():
    messages = []
    for gpt, claude_mess in zip(gpt_message, claude_message):
        messages.append({"role": "user", "content": gpt})
        messages.append({"role": "assistent", "content": claude_mess})
    messages.append({"role": "user", "content": gpt_message[-1]})
    # completion = claude.messages.create(
    #     model=CLAUDE_MODEL,
    #     system = claude_system_prompt,
    #     messages=messages,
    #     max_tokens=500,
    # )
    # return completion.content[0].text
    completions = openai_.chat.completions.create(
        model="llama3.2",
        messages=messages
    )
    return completions.choices[0].message.content

for i in range(5):
    gpt_next = call_gpt()
    claude_next = call_claude()
    print("CHATGPT: ",gpt_next)
    print("CLAUDE: ",claude_next)
    gpt_message.append(gpt_next)
    claude_message.append(claude_next)


















