import openai
import os
from dotenv import load_dotenv
from openai import OpenAI
import glob
import gradio as gr

from airline_assistant_tools import system_message

load_dotenv(override=True)
api_key = os.getenv("OPENAI_API_KEY")
openai.api_key = api_key

context = {}

# Store record for employees
employees = glob.glob("knowledge-base/employees/*")
for employee in employees:
    name = employee.split(" ")[-1][:-3]
    print(name)
    doc = ""
    with open(employee, "r", encoding="utf-8") as f:
        doc = f.read()
        context[name]=doc

def get_relevant_context(message):
    relevant_context = []
    for context_title, context_details in context.items():
        if context_title.lower() in message.lower():
            relevant_context.append(context_details)
    return relevant_context

print(get_relevant_context("Who is Lancaster"))

def add_context(message):
    relevant_context = get_relevant_context(message)
    if relevant_context:
        message = "The following additional context might be relevant in answering this question: \n"
        for relevant in relevant_context:
            message += relevant + "\n\n"
    return message

system_message = "You are an expert in answering accurate questions about Insurellm, the Insurance Tech company. Give brief, accurate answers. If you don't know the answer, say so. Do not make anything up if you haven't been provided with relevant context."

def chat(message, history):
    messages = [{"role": "system", "content": system_message}] + history
    message = add_context(message)
    messages.append({"role": "user", "content": message})

    stream = openai.chat.completions.create(model="gpt-4o-mini", messages=messages, stream=True)

    response = ""
    for chunk in stream:
        response += chunk.choices[0].delta.content or ''
        yield response
    print(chat("Who is Bishop", ""))



# view = gr.ChatInterface(chat, type="messages").launch()










