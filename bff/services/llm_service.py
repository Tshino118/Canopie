from typing import Dict, Any, Optional
import os
import httpx
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document as LangchainDoc

from config import settings

class LLMService:
    def __init__(self):
        self.provider = settings.llm_provider
        
    async def summarize_text(self, text: str, max_length: int = 1000) -> str:
        """LLMプロバイダーに応じてテキストを要約"""
        
        if self.provider == "gemini":
            return await self._summarize_with_gemini(text, max_length)
        elif self.provider == "openai":
            return await self._summarize_with_openai(text, max_length)
        elif self.provider == "ollama":
            return await self._summarize_with_ollama(text, max_length)
        else:
            return self._fallback_summary(text, max_length)
    
    async def _summarize_with_gemini(self, text: str, max_length: int) -> str:
        """Gemini APIを使用した要約"""
        if not settings.gemini_api_key:
            return self._fallback_summary(text, max_length)
        
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings.gemini_api_key)
            model = genai.GenerativeModel(settings.gemini_model)
            
            prompt = f"""以下のテキストを{max_length}文字以内で要約してください:

{text[:5000]}

要約:"""
            
            response = model.generate_content(prompt)
            summary = response.text
            return summary[:max_length] if len(summary) > max_length else summary
        except Exception as e:
            print(f"Gemini summarization failed: {str(e)}")
            return self._fallback_summary(text, max_length)
    
    async def _summarize_with_openai(self, text: str, max_length: int) -> str:
        """OpenAI APIを使用した要約"""
        if not settings.openai_api_key:
            return self._fallback_summary(text, max_length)
        
        try:
            import openai
            from openai import OpenAI
            
            client = OpenAI(api_key=settings.openai_api_key)
            
            prompt = f"""以下のテキストを{max_length}文字以内で要約してください:

{text[:5000]}

要約:"""
            
            response = client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": "あなたは文書を要約する専門家です。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            summary = response.choices[0].message.content
            return summary[:max_length] if len(summary) > max_length else summary
        except Exception as e:
            print(f"OpenAI summarization failed: {str(e)}")
            return self._fallback_summary(text, max_length)
    
    async def _summarize_with_ollama(self, text: str, max_length: int) -> str:
        """Ollama APIを使用した要約"""
        try:
            async with httpx.AsyncClient() as client:
                prompt = f"""以下のテキストを{max_length}文字以内で要約してください:

{text[:3000]}

要約:"""
                
                response = await client.post(
                    f"{settings.ollama_base_url}/chat/completions",
                    json={
                        "model": settings.ollama_model,
                        "messages": [
                            {"role": "system", "content": "あなたは文書を要約する専門家です。"},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.3,
                        "stream": False
                    },
                    timeout=60.0
                )
                
                if response.status_code == 200:
                    result = response.json()
                    summary = result["choices"][0]["message"]["content"]
                    return summary[:max_length] if len(summary) > max_length else summary
                else:
                    print(f"Ollama API error: {response.status_code}")
                    return self._fallback_summary(text, max_length)
        except Exception as e:
            print(f"Ollama summarization failed: {str(e)}")
            return self._fallback_summary(text, max_length)
    
    def _fallback_summary(self, text: str, max_length: int) -> str:
        """フォールバック要約（LLMが使用できない場合）"""
        sentences = text.split('。')
        summary = []
        current_length = 0
        
        for sentence in sentences[:10]:
            sentence = sentence.strip()
            if sentence and current_length + len(sentence) <= max_length:
                summary.append(sentence)
                current_length += len(sentence)
        
        return '。'.join(summary) + '。' if summary else text[:max_length]
    
    async def compare_documents(self, old_text: str, new_text: str) -> Dict[str, Any]:
        """ドキュメントの比較"""
        if old_text == new_text:
            return {
                "has_changes": False,
                "change_summary": "変更なし"
            }
        
        # プロバイダーに応じて比較処理を実行
        if self.provider in ["gemini", "openai", "ollama"]:
            prompt = f"""以下の2つのドキュメントを比較し、主な変更点を説明してください:

旧バージョン:
{old_text[:2000]}

新バージョン:
{new_text[:2000]}

変更点の要約:"""
            
            try:
                summary = await self.summarize_text(prompt, 500)
                return {
                    "has_changes": True,
                    "change_summary": summary
                }
            except Exception as e:
                return {
                    "has_changes": True,
                    "change_summary": f"比較処理に失敗: {str(e)}"
                }
        
        return {
            "has_changes": True,
            "change_summary": "ドキュメントに変更があります"
        }