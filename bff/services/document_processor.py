import os
import hashlib
from typing import Optional, Dict, Any
from datetime import datetime
import json

import PyPDF2
from docx import Document
import aiofiles

from config import settings

class DocumentProcessor:
    def __init__(self):
        self.upload_dir = settings.upload_folder
        self.summaries_dir = settings.summaries_folder
        
    async def extract_text_from_pdf(self, file_path: str) -> str:
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text += page.extract_text()
        return text
    
    async def extract_text_from_docx(self, file_path: str) -> str:
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    
    async def extract_text_from_txt(self, file_path: str) -> str:
        async with aiofiles.open(file_path, 'r', encoding='utf-8') as file:
            text = await file.read()
        return text
    
    async def extract_text(self, file_path: str) -> str:
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pdf':
            return await self.extract_text_from_pdf(file_path)
        elif file_ext in ['.docx', '.doc']:
            return await self.extract_text_from_docx(file_path)
        elif file_ext == '.txt':
            return await self.extract_text_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
    
    def calculate_file_hash(self, file_path: str) -> str:
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    async def get_document_metadata(self, file_path: str) -> Dict[str, Any]:
        file_name = os.path.basename(file_path)
        file_hash = self.calculate_file_hash(file_path)
        file_size = os.path.getsize(file_path)
        
        metadata = {
            "file_name": file_name,
            "file_hash": file_hash,
            "file_size": file_size,
            "processed_at": datetime.now().isoformat(),
            "file_type": os.path.splitext(file_name)[1].lower()
        }
        
        return metadata
    
    async def save_summary(self, file_name: str, summary: str, metadata: Dict[str, Any]) -> str:
        summary_file_name = f"{os.path.splitext(file_name)[0]}_summary.json"
        summary_path = os.path.join(self.summaries_dir, summary_file_name)
        
        summary_data = {
            "metadata": metadata,
            "summary": summary,
            "created_at": datetime.now().isoformat(),
            "version": 1
        }
        
        if os.path.exists(summary_path):
            async with aiofiles.open(summary_path, 'r') as f:
                existing_data = json.loads(await f.read())
                summary_data["version"] = existing_data.get("version", 0) + 1
                summary_data["previous_versions"] = existing_data.get("previous_versions", [])
                summary_data["previous_versions"].append({
                    "summary": existing_data["summary"],
                    "created_at": existing_data["created_at"],
                    "version": existing_data["version"]
                })
        
        async with aiofiles.open(summary_path, 'w') as f:
            await f.write(json.dumps(summary_data, indent=2))
        
        return summary_path
    
    async def get_document_diff(self, file_path: str) -> Optional[str]:
        file_name = os.path.basename(file_path)
        summary_file_name = f"{os.path.splitext(file_name)[0]}_summary.json"
        summary_path = os.path.join(self.summaries_dir, summary_file_name)
        
        if not os.path.exists(summary_path):
            return None
        
        async with aiofiles.open(summary_path, 'r') as f:
            summary_data = json.loads(await f.read())
        
        current_hash = self.calculate_file_hash(file_path)
        stored_hash = summary_data["metadata"].get("file_hash")
        
        if current_hash != stored_hash:
            return "Document has been modified since last processing"
        
        return None