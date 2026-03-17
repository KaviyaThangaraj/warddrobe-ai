from langchain_text_splitters import RecursiveCharacterTextSplitter


class Chunker():
    def __init__(self,chunk_size=100, chunk_overlap=10):
        self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    def split(self,text):
        return self.text_splitter.split_documents(text)

