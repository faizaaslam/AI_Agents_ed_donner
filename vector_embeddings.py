import glob
import os

import gradio as gr
import numpy as np
from langchain_community.chat_models import ChatOpenAI
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import CharacterTextSplitter
import openai
from dotenv import load_dotenv
from sklearn.manifold import TSNE
import plotly.graph_objects as go
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain

load_dotenv(override=True)
api_key = os.getenv("OPENAI_API_KEY")
openai.api_key = api_key

folders = glob.glob("knowledge-base/*")
text_loader_kwargs = {'encoding': 'utf-8'}
documents = []

for folder in folders:
    doc_type = os.path.basename(folder)
    loader = DirectoryLoader(folder, glob="**/*.md", loader_cls = TextLoader, loader_kwargs=text_loader_kwargs)
    folder_docs = loader.load()
    print(folder_docs)
    for doc in folder_docs:
        doc.metadata["doc_type"] = doc_type
        documents.append(doc)
        print(documents)

text_splitter = CharacterTextSplitter(chunk_size=1100, chunk_overlap=200)
chunks =text_splitter.split_documents(documents)
print(chunks)

doc_types = set(chunk.metadata["doc_type"] for chunk in chunks)
print(','.join(doc_types))

embeddings = OpenAIEmbeddings()

db_name = "vector_db"

if os.path.exists(db_name):
    Chroma(persist_directory=db_name, embedding_function=embeddings).delete_collection()
    print("Deleted existing vector database")

# Create chroma vector store
vector_store = Chroma.from_documents(documents=chunks, embedding=embeddings, persist_directory=db_name)
print(f"Vector store created with {vector_store._collection.count()} documents")

# Get one vector and find its dimensions
collection = vector_store._collection
sample_embeddings = collection.get(limit=1, include=["embeddings"])["embeddings"][0]
dimensions = len(sample_embeddings)
print(f"Vector dimensions: {dimensions}")

# Visualize vector store

# Prework:

result = collection.get(include=['embeddings', 'documents', 'metadatas'])
vectors = np.array(result['embeddings'])
documents = result['documents']
doc_types = [metadata['doc_type'] for metadata in result['metadatas']]
colors = [['blue', 'green', 'red', 'orange'][['products', 'employees', 'contracts', 'company'].index(t)] for t in doc_types]

tsne = TSNE(n_components=2, random_state=42)
reduced_vectors = tsne.fit_transform(vectors)

# Create the 2D scatter plot
fig = go.Figure(data=[go.Scatter(
    x=reduced_vectors[:, 0],
    y=reduced_vectors[:, 1],
    mode='markers',
    marker=dict(size=5, color=colors, opacity=0.8),
    text=[f"Type: {t}<br>Text: {d[:100]}..." for t, d in zip(doc_types, documents)],
    hoverinfo='text'
)])

fig.update_layout(
    title='2D Chroma Vector Store Visualization',
    scene=dict(xaxis_title='x',yaxis_title='y'),
    width=800,
    height=600,
    margin=dict(r=20, b=10, l=10, t=40)
)

fig.show()
#
# llm = ChatOpenAI(temperature=0.7, model_name="gpt-3.5-turbo")
#
# memory = ConversationBufferMemory(memory_key='chat_history', return_messages=True)
#
# retriever = vector_store.as_retriever()
#
# conversation_chain = ConversationalRetrievalChain.from_llm(llm=llm, memory=memory, retriever=retriever)
#
# query = "please explain insurellm in a couple of sentences"
# result = conversation_chain.invoke({"question": query})
# print(result["answer"])
#
# def chat(question, history):
#     result = conversation_chain.invoke({"question": question})
#     return result['answer']

# view = gradio.ChatInterface(chat, type="messages").launch(inbrowser=True)

# from langchain_core.callbacks import StdOutCallbackHandler
#
# llm = ChatOpenAI(temperature=0.7, model_name="gpt-3.5-turbo")
# memory = ConversationBufferMemory(memory_key='chat_history', return_messages=True)
# retriever = vector_store.as_retriever()
# conversation_chain = ConversationalRetrievalChain.from_llm(llm=llm, memory=memory, retriever=retriever, callbacks=[StdOutCallbackHandler()])
# query = "Who received the prestigious IIOTY award in 2023?"
# answer = result["answer"]
# print("\nAnswer:", answer)

llm = ChatOpenAI(temperature=0.7, model_name="gpt-3.5-turbo")

memory = ConversationBufferMemory(memory_key='chat_history',return_messages=True)
retriever = vector_store.as_retriever(search_kwargs={"k":25})

conversation_chains = ConversationalRetrievalChain.from_llm(llm=llm, memory=memory, retriever=retriever)


def chat(question, history):
    result = conversation_chains.invoke({"question": question})
    return result['answer']

view = gr.ChatInterface(chat, type="messages").launch(inbrowser=True)


























