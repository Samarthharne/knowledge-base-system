import PyPDF2
from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter


class DocumentProcessor:
    """
    Handles document processing: extraction and chunking
    """
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """
        Extract text from PDF file
        """
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
        
        if not text.strip():
            raise Exception("No text could be extracted from the PDF")
        
        return text
    
    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into chunks for vector storage
        """
        chunks = self.text_splitter.split_text(text)
        return chunks
    
    def process_document(self, file_path: str) -> List[str]:
        """
        Process a document: extract text and chunk it
        """
        text = self.extract_text_from_pdf(file_path)
        chunks = self.chunk_text(text)
        return chunks

