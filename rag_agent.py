import os
from langchain.llms import Ollama
from langchain.chains import ConversationalRetrievalChain  # Updated import
from langchain.vectorstores import Chroma
from langchain.document_loaders import TextLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.embeddings import OllamaEmbeddings  # Import OllamaEmbeddings
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

# Replace with your Ollama model name
OLLAMA_MODEL = "hello" # Or any other Ollama model you have

def create_rag_agent(document_path, ollama_model):
 """
 Creates a basic Agentic RAG agent using Langchain and Ollama.

 Args:
     document_path (str): Path to the text document to use as the knowledge base.
     ollama_model (str): The name of the Ollama model to use.

 Returns:
     ConversationalRetrievalChain: The conversational retrieval chain.
 """

# Build prompt
 ollama_llm = Ollama(model=ollama_model)

 
 # Load the document
 loader = TextLoader(document_path)
 documents = loader.load()

 print (documents)
 # Split the document into chunks
 text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
 texts = text_splitter.split_documents(documents)

 # Create a Chroma vectorstore
 db = Chroma.from_documents(texts, embedding=OllamaEmbeddings())

 template = """Given the following context answer the question.
    Context:
    {context}
    ------------------
    Question: {query}
    Answer:"""

# LLM chain
 QA_CHAIN_PROMPT = PromptTemplate.from_template(template)
 qa_chain = RetrievalQA.from_chain_type(
    ollama_llm,
    retriever=db.as_retriever(),
    return_source_documents=True,
    chain_type_kwargs={"prompt": QA_CHAIN_PROMPT}
 )

 # Create the conversational retrieval chain
 #ollama_llm = Ollama(model=OLLAMA_MODEL)
 qa_chain = ConversationalRetrievalChain.from_llm(
    ollama_llm, retriever=db.as_retriever(search_kwargs={"k": 2})
 )

 return qa_chain


if __name__ == "__main__":
 # Create a dummy document for testing
 with open("test_document.txt", "w") as f:
    f.write("This is a test document. It contains information about Langchain and RAG. RAG stands for Retrieval Augmented Generation. Langchain is a framework for building LLM applications.")

 # Create the RAG agent
 rag_agent = create_rag_agent("test_document.txt", OLLAMA_MODEL)
 chat_history = ''
 # Run the agent
 while True:
    query = input("Enter your query (or type 'exit')")
    if query.lower() == "exit":
        break
    result = rag_agent({"question": query, "chat_history": chat_history})
    chat_history = [(query, result["answer"])]
    print(result["answer"])
