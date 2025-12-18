import os
import openai
from dotenv import load_dotenv
import gradio as gr

system_message = "You're a professional and helpful assistant"
user_message = "What's the date today?"

load_dotenv(override=True)
api_key = os.getenv("OPENAI_API_KEY")
openai.api_key = api_key

def get_date(prompt):
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages = [
            {"role": "system", "content": system_message },
            {"role": "user", "content": prompt },
        ],
        stream=True
    )
    # return response.choices[0].message.content
    result = ""
    for chunk in response:
        result += chunk.choices[0].delta.content or ""
        yield result

view = gr.Interface(
    fn=get_date,
    inputs=[gr.Textbox(label="Your message:")],
    outputs=[gr.Textbox(label="Response:")],
    flagging_mode="never"
)
view.launch()


