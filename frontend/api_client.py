import requests
from typing import List, Dict, Any, Optional
import json

from config import config

class APIClient:
    def __init__(self):
        self.base_url = config.BFF_URL
        self.session = requests.Session()
    
    def upload_document(self, file) -> Dict[str, Any]:
        url = config.get_api_url("upload")
        files = {"file": (file.name, file, file.type)}
        
        response = self.session.post(url, files=files)
        response.raise_for_status()
        return response.json()
    
    def process_document(self, file_name: str) -> Dict[str, Any]:
        url = config.get_api_url(f"process/{file_name}")
        
        response = self.session.post(url)
        response.raise_for_status()
        return response.json()
    
    def batch_process(self, file_names: List[str]) -> Dict[str, Any]:
        url = config.get_api_url("batch-process")
        
        response = self.session.post(url, json={"file_names": file_names})
        response.raise_for_status()
        return response.json()
    
    def list_documents(self) -> List[Dict[str, Any]]:
        url = config.get_api_url("documents")
        
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()["documents"]
    
    def list_summaries(self) -> List[str]:
        url = config.get_api_url("summaries")
        
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()["summaries"]
    
    def delete_document(self, file_name: str) -> Dict[str, Any]:
        url = config.get_api_url(f"document/{file_name}")
        
        response = self.session.delete(url)
        response.raise_for_status()
        return response.json()
    
    def get_llm_status(self) -> Dict[str, Any]:
        """LLMプロバイダーのステータスを取得"""
        url = config.get_api_url("llm-status")
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
        except:
            return {"provider": "unknown", "status": "error"}
    
    def health_check(self) -> bool:
        try:
            response = self.session.get(f"{self.base_url}/health")
            return response.status_code == 200
        except:
            return False