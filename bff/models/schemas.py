from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from datetime import datetime

class DocumentResponse(BaseModel):
    file_name: str
    file_path: str
    metadata: Dict[str, Any]
    status: str

class SummaryResponse(BaseModel):
    file_name: str
    summary: str
    diff: Optional[str]
    metadata: Dict[str, Any]
    summary_path: str
    status: str

class BatchProcessRequest(BaseModel):
    file_names: List[str]

class DocumentInfo(BaseModel):
    file_name: str
    file_size: int
    uploaded_at: datetime