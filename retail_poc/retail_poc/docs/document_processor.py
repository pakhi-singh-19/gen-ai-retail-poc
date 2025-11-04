from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from vector.vector import Vector
import os
import logging

vector = Vector()

class DocumentProcessor:
    def __init__(self, file_path: str):
        self.file_path = 'faqs/' + file_path

    def load_documents(self):
        try:
            logging.info(f"Trying to load: {os.path.abspath(self.file_path)}")
            loader = TextLoader(self.file_path, encoding="utf-8")
            documents = loader.load()
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=10)
            return text_splitter.split_documents(documents)
        except Exception as e:
            print(f"Error loading file {self.file_path}: {e}")
            raise
        