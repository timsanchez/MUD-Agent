import os
from langchain.llms import Ollama
from langchain.chains.conversational_retrieval import ConversationalRetrievalChain
from langchain.vectorstores import Chroma
from langchain.document_loaders import TextLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain.embeddings import OllamaEmbeddings  # Import OllamaEmbeddings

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

  # Load the document
  loader = TextLoader(document_path)
  documents = loader.load()

  # Split the document into chunks
  text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
  texts = text_splitter.split_documents(documents)

  # Create a Chroma vectorstore
  db = Chroma.from_documents(texts, embedding_function=OllamaEmbeddings())

  # Create the conversational retrieval chain
  ollama_llm = Ollama(model=ollama_model)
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

  # Run the agent
  while True:
      query = input("Enter your query (or type 'exit"): ")
      if query.lower() == "exit":
          break
      result = rag_agent({"question": query})
      print(result["answer"])
