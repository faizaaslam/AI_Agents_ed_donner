import json
import os

import openai
import requests
from bs4 import BeautifulSoup


from dotenv import load_dotenv
from openai import OpenAI

# openai = OpenAI(base_url='http://localhost:11434/v1', api_key='ollama')
load_dotenv(override=True)
api_key = os.getenv("OPENAI_API_KEY")
openai.api_key = api_key

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}
class Brochure:
    def __init__(self, url):
        self.url = url
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.content, 'html.parser')
        self.title = soup.title.string if soup.title else "Title not found"
        self.text = soup.body.get_text(separator="\n", strip=True)
        print(self.title)
        if soup.body:
            for irrelevent in soup.body(["script", "style", "images"]):
                irrelevent.decompose()
        links = [link.get('href') for link in soup.find_all('a')]
        self.links = [link for link in links if link]

    def get_contents(self):
        return f"Website Title: {self.title} \nWebpage Contents: {self.text}"

    def system_prompt_to_get_links(self):
        system_prompt = ("You are provided with a list of links provided on a webpage. \
                         You are able to decide which of the links would be most relavent to include in a brochure. \
                         After deciding, please give those links in JSON format as below example: ")
        system_prompt += """
                          {
                          "links": [
                                {"type": "about page", "url": "https://full.url/here"},
                                {"type": "careers page", "url": "https://full.url/here"}, 
                            ]
                         }
                          """
        return system_prompt

    def user_prompt_to_get_links(self):
        user_prompt = f"Here is the list of all URLs on the website: {self.url} "
        user_prompt += ("Now tell me which of these links are for a brochure about the company. \n"
                        "Respond with the full https URLs in the JSON format. \n"
                        "Do not include terms and conditions or any other irrelevent information. \n"
                        )
        user_prompt += "\n" .join(self.links)
        return user_prompt

    def get_important_links(self):
        response = openai.chat.completions.create(
            model = "gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": self.system_prompt_to_get_links() },
                {"role": "user", "content": self.user_prompt_to_get_links() },
            ],
        )
        content = response.choices[0].message.content.strip()
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            print("Error parsing JSON from model:\n", content)
            raise e

    def get_the_details(self):
        result = "Landing page: \n"
        result += f"Title: {self.title}\n"
        result += Brochure(self.url).get_contents()
        print("Results: ", result)
        links = self.get_important_links()
        for link in links["links"]:
            result += f"\n{link['type']}\n"
            result += Brochure(link["url"]).get_contents()
        return result

    def system_prompt_to_create_brochure(self):
        return "You are an assistant that analyzes the contents of several relevant pages from a company's website. \
        and create a highly funky and funky brochure that makes people chuckle hehe. Respond in Markdown and Include details"


    def user_prompt_to_create_brochure(self):
        user_prompt = "You are looking at company and I am providing you with the content, Build a small brochure."
        user_prompt += self.get_the_details()
        user_prompt += user_prompt[:5_000]
        return user_prompt

    def create_brochure(self):
        response = openai.chat.completions.create(
            model = "gpt-4o-mini",
            messages=[
                {"role": "system", "content": self.system_prompt_to_create_brochure() },
                {"role": "user", "content": self.user_prompt_to_create_brochure() },
            ]
        )
        return response.choices[0].message.content

if __name__ == '__main__':
    brochure = Brochure("https://edwarddonner.com")
    print("***************************************\n",brochure.create_brochure())
    print("****************************************")





