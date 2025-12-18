import glob
import os

import gradio
import openai
from dotenv import load_dotenv
from langchain.chains.conversational_retrieval.base import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain_community.document_loaders import DirectoryLoader, TextLoader, Docx2txtLoader
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_community.chat_models import ChatOpenAI
from langchain_text_splitters import CharacterTextSplitter

load_dotenv(override=True)
api_key = os.getenv("OPENAI_API_KEY")
openai.api_key = api_key

files = glob.glob("personal-knowledge-base/*.docx")
print(files)
text_loader_kwargs = {}
documents = []
for file in files:
    print(os.path.basename(file))
    file_type = os.path.splitext(os.path.basename(file))[0]
    print(file_type)
    loader = Docx2txtLoader(file)
    file_load = loader.load()
    print(file_load)
    for files in file_load:
        files.metadata["file_type"] = file_type
        documents.append(files)
        print(documents)

text_splitter = CharacterTextSplitter(chunk_size=1300, chunk_overlap=200)
chunks = text_splitter.split_documents(documents)
print("CHUNKS: \n",chunks)
file_types = set(chunk.metadata["file_type"] for chunk in chunks)
print(",".join(file_types))

embeddings = OpenAIEmbeddings()
db_name = "my_vector_db"

if os.path.exists(db_name):
    Chroma(persist_directory=db_name, embedding_function=embeddings).delete_collection()

vectorstore = Chroma.from_documents(persist_directory=db_name, embedding=embeddings, documents= chunks)
print(vectorstore._collection.count())

llm = ChatOpenAI(temperature=0.7, model_name = "gpt-3.5-turbo")
memory = ConversationBufferMemory(memory_key='chat_history', return_messages=True)
retriever = vectorstore.as_retriever(search_kwargs={"k": 25})
conversation_chains = ConversationalRetrievalChain.from_llm(llm=llm, memory=memory, retriever=retriever)

def chat(question, history):
    result = conversation_chains.invoke({"question": question})
    return result['answer']

view = gradio.ChatInterface(chat, type="messages").launch(inbrowser=True)






