import json
import os
import gradio as gr
import openai
from dotenv import load_dotenv

load_dotenv(override=True)
api_key = os.getenv("OPENAI_API_KEY")
openai.api_key = api_key

ticket_prices = {
    "london": "$200",
    "new york": "$300",
    "berlin": "$400",
    "islamabad": "$500",
    "paris": "$600"
}

def get_ticket_prices(destination_city):
    city = destination_city.lower()
    return ticket_prices.get(city, "Unknown")

price_function = {
    "name": "get_ticket_prices",
    "description": "Get the price of the ticket to destination city. Call this whenever you need to know the ticket price, for example \
                   when a customer asks you 'How much is a ticket to  this city'",
    "parameters":{
        "type": "object",
        "properties": {
            "destination_city": {
                "type": "string",
                "description": "The destination city",
            }
        },
        "required": ["destination_city"],
        "additionalProperties": False
    }
}

system_message = "You are a very professional and helpul airline assistant. You guide customers get information about the bookings etc"
def chat(message,history):
    messages = [ {"role": "system", "content": system_message}] + history + [{"role": "user", "content": message }]
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=messages,
        tools=[{"type": "function", "function": price_function }]
    )

    if response.choices[0].finish_reason=="tool_calls":
        message = response.choices[0].message
        response, city = handle_tool_call(message)
        messages.append(message)
        messages.append(response)
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
        )
    return response.choices[0].message.content


def handle_tool_call(message):
    tool_call = message.tool_calls[0]
    arguments = json.loads(tool_call.function.arguments)
    city = arguments.get("destination_city")
    price = get_ticket_prices(city)
    response = {
        "role": "tool",
        "content": json.dumps({"destination_city": city, "price": price}),
        "tool_call_id": tool_call.id
    }
    return response, city

gr.ChatInterface(fn=chat, type="messages").launch()