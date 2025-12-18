import os

import openai
import requests
from dotenv import load_dotenv
from bs4 import BeautifulSoup

load_dotenv(override=True)
api_key = os.getenv("OPENAI_API_KEY")
openai.api_key = api_key

if not api_key:
    print("No API key provided")
elif not api_key.startswith("sk-proj-"):
    print("Invalid API key")
else:
    print("OpenAI API key found")


headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}

class WebScrapper:

    def __init__(self, url):
        self.url = url
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.content, "html.parser")
        self.title = soup.title.string if soup.title else "No Title found"
        self.text = soup.body.get_text(separator="\n", strip=True) if soup.body else "No Text found"

def user_prompt(site):
    user_prompt = f"You're looking at website titled: {site.title}"
    user_prompt += "\nThe content of this website is as follows: \
                    please provide a short summary of this page in markdown. \
                    Don't hallucinate!. Here's the text: \n\n"
    user_prompt += site.text
    return user_prompt

def system_prompt():
    system_prompt = ("You are an assistant that analyzes the content of a website. \
                     and provide a short summary, ignoring text that might be navigation related or extra. "
                     "Respond in markdown!")
    return system_prompt

def messages(site):
    return [
        {"role": "system", "content": system_prompt() },
        {"role": "user", "content": user_prompt(site) }
    ]

def summarize(url):
    site = WebScrapper(url)
    print(f"\n{site.title}\n")
    response = openai.chat.completions.create(
        model = "gpt-3.5-turbo",
        messages = messages(site)
    )
    return response.choices[0].message.content

def display_summary(url):
    summary = summarize(url)
    print("**************************************************************************\n ", summary)
    print("*************************************************************************")

display_summary("https://edwarddonner.com")

