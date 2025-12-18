import requests
from bs4 import BeautifulSoup
from openai import OpenAI

openai = OpenAI(base_url='http://localhost:11434/v1', api_key='ollama')

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}

class WebScrapper:
    def __init__(self, url):
        self.url = url
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.content, 'html.parser')
        self.title = soup.title.string if soup.title else "Title not present"
        self.text = soup.body.get_text(separator="\n", strip=True) if soup.body else "No Text found"

    def get_user_prompt(self):
        user_prompt = f"You're looking at website titled: {site.title}"
        user_prompt += "\nThe content of this website is as follows: \
                            please provide a short summary of this page in markdown. \
                            Don't hallucinate!. Here's the text: \n\n"
        user_prompt += site.text
        return user_prompt

    def get_system_prompt(self):
        system_prompt = ("You are an assistant that analyzes the content of a website. \
                     and provide a short summary, ignoring text that might be navigation related or extra. "
                     "Respond in markdown!")
        return system_prompt

    def messages(self):
        return [
            {"role": "system", "content": self.get_system_prompt() },
            {"role": "user", "content": self.get_user_prompt()},
        ]


    def get_website_summary(self):
        response = openai.chat.completions.create(
            model="llama3.2",
            messages = self.messages()
        )
        return response.choices[0].message.content

    def display_summary(self):
        print(self.get_website_summary())

if __name__ == '__main__':
    site = WebScrapper("https://edwarddonner.com")
    print("Title is: ", site.title)
    site.display_summary()

