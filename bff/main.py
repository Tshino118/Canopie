from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import os
import shutil
from datetime import datetime

from config import settings
from services.document_processor import DocumentProcessor
from services.llm_service import LLMService
from models.schemas import DocumentResponse, SummaryResponse, BatchProcessRequest

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

document_processor = DocumentProcessor()
llm_service = LLMService()

os.makedirs(settings.upload_folder, exist_ok=True)
os.makedirs(settings.summaries_folder, exist_ok=True)

@app.get("/")
async def root():
    return {
        "message": "Document Summarizer BFF API",
        "version": "2.0.0",
        "llm_provider": settings.llm_provider
    }

@app.get("/health")
async def health_check():
    """ヘルスチェックエンドポイント"""
    return {
        "status": "healthy",
        "llm_provider": settings.llm_provider,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/upload", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...)):
    """ドキュメントアップロード"""
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in settings.allowed_extensions:
        raise HTTPException(status_code=400, detail=f"File type {file_ext} not allowed")
    
    if file.size > settings.max_file_size:
        raise HTTPException(status_code=400, detail="File size exceeds maximum allowed")
    
    file_path = os.path.join(settings.upload_folder, file.filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    metadata = await document_processor.get_document_metadata(file_path)
    
    return DocumentResponse(
        file_name=file.filename,
        file_path=file_path,
        metadata=metadata,
        status="uploaded"
    )

@app.post("/api/v1/process/{file_name}", response_model=SummaryResponse)
async def process_document(file_name: str):
    """ドキュメント処理と要約生成"""
    file_path = os.path.join(settings.upload_folder, file_name)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        # テキスト抽出
        text = await document_processor.extract_text(file_path)
        
        # メタデータ取得
        metadata = await document_processor.get_document_metadata(file_path)
        
        # 差分検出
        diff = await document_processor.get_document_diff(file_path)
        
        # LLM要約（BFFのLLMサービスを使用）
        summary = await llm_service.summarize_text(text)
        
        # 要約保存
        summary_path = await document_processor.save_summary(file_name, summary, metadata)
        
        return SummaryResponse(
            file_name=file_name,
            summary=summary,
            diff=diff,
            metadata=metadata,
            summary_path=summary_path,
            status="processed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/batch-process")
async def batch_process(request: BatchProcessRequest):
    """バッチ処理"""
    results = []
    
    for file_name in request.file_names:
        try:
            result = await process_document(file_name)
            results.append(result)
        except Exception as e:
            results.append({
                "file_name": file_name,
                "status": "failed",
                "error": str(e)
            })
    
    return {"results": results}

@app.get("/api/v1/documents")
async def list_documents():
    """ドキュメント一覧"""
    upload_files = []
    if os.path.exists(settings.upload_folder):
        for file_name in os.listdir(settings.upload_folder):
            file_path = os.path.join(settings.upload_folder, file_name)
            upload_files.append({
                "file_name": file_name,
                "file_size": os.path.getsize(file_path),
                "uploaded_at": datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat()
            })
    
    return {"documents": upload_files}

@app.get("/api/v1/summaries")
async def list_summaries():
    """要約一覧"""
    summary_files = []
    if os.path.exists(settings.summaries_folder):
        for file_name in os.listdir(settings.summaries_folder):
            if file_name.endswith('.json'):
                summary_files.append(file_name)
    
    return {"summaries": summary_files}

@app.delete("/api/v1/document/{file_name}")
async def delete_document(file_name: str):
    """ドキュメント削除"""
    file_path = os.path.join(settings.upload_folder, file_name)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    os.remove(file_path)
    
    summary_file_name = f"{os.path.splitext(file_name)[0]}_summary.json"
    summary_path = os.path.join(settings.summaries_folder, summary_file_name)
    if os.path.exists(summary_path):
        os.remove(summary_path)
    
    return {"message": f"Document {file_name} deleted successfully"}

@app.get("/api/v1/llm-status")
async def llm_status():
    """LLMプロバイダーのステータス"""
    return {
        "provider": settings.llm_provider,
        "status": "active",
        "models": {
            "gemini": settings.gemini_model if settings.llm_provider == "gemini" else None,
            "openai": settings.openai_model if settings.llm_provider == "openai" else None,
            "ollama": settings.ollama_model if settings.llm_provider == "ollama" else None
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)