import os
import openai
from dotenv import load_dotenv

load_dotenv(override=True)
api_key = os.getenv("OPENAI_API_KEY")
openai.api_key = api_key

class Joke:

    def system_prompt(self):
        system_prompt = "Act as a professional juggler and tell the most hilarious joke. Act like you're an expert!"
        return system_prompt

    def user_prompt(self):
        user_prompt = "Tell jokes about a computer science. It should be actually funny amd makes other laugh"
        return user_prompt

    def messages(self):
        return [
            {"role" : "system", "content" : self.system_prompt() },
            {"role" : "user", "content" : self.user_prompt() }
        ]

    def make_a_joke(self):
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=self.messages()
        )
        return response.choices[0].message.content.strip()

if __name__ == "__main__":
    joke = Joke()
    response = joke.make_a_joke()
    print(response)