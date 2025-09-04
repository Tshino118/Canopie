#!/usr/bin/env python3
"""
API動作確認スクリプト
"""

import requests
import json
import time
from typing import Dict, Any

API_BASE_URL = "http://localhost:8000"

def test_health_check():
    """ヘルスチェック"""
    try:
        response = requests.get(f"{API_BASE_URL}/")
        if response.status_code == 200:
            print("✅ API Health Check: OK")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ API Health Check Failed: Status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        return False

def test_list_documents():
    """ドキュメント一覧取得"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/v1/documents")
        if response.status_code == 200:
            docs = response.json()["documents"]
            print(f"✅ List Documents: OK ({len(docs)} files)")
            return True
        else:
            print(f"❌ List Documents Failed: Status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ List Documents Error: {e}")
        return False

def test_upload_file():
    """テストファイルアップロード"""
    try:
        # テストファイル作成
        test_content = """This is a test document.
        It contains some sample text for testing the document summarization system.
        The system should be able to process this text and generate a summary."""
        
        files = {
            'file': ('test.txt', test_content, 'text/plain')
        }
        
        response = requests.post(f"{API_BASE_URL}/api/v1/upload", files=files)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ File Upload: OK")
            print(f"   File: {result['file_name']}")
            return result['file_name']
        else:
            print(f"❌ File Upload Failed: Status {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ File Upload Error: {e}")
        return None

def test_process_document(file_name: str):
    """ドキュメント処理"""
    try:
        response = requests.post(f"{API_BASE_URL}/api/v1/process/{file_name}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Document Processing: OK")
            print(f"   Summary: {result['summary'][:100]}...")
            return True
        else:
            print(f"❌ Document Processing Failed: Status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Document Processing Error: {e}")
        return False

def test_list_summaries():
    """要約一覧取得"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/v1/summaries")
        if response.status_code == 200:
            summaries = response.json()["summaries"]
            print(f"✅ List Summaries: OK ({len(summaries)} summaries)")
            return True
        else:
            print(f"❌ List Summaries Failed: Status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ List Summaries Error: {e}")
        return False

def main():
    print("="*50)
    print("Document Summarizer API Test")
    print("="*50)
    
    # APIが起動するまで待機
    print("\n📡 Waiting for API to be ready...")
    for i in range(10):
        if test_health_check():
            break
        if i < 9:
            print(f"   Retrying in 2 seconds... ({i+1}/10)")
            time.sleep(2)
    else:
        print("\n❌ API is not responding. Please check if the service is running.")
        print("   Run: make up")
        return
    
    print("\n📋 Running API Tests...")
    print("-"*30)
    
    # テスト実行
    test_list_documents()
    
    file_name = test_upload_file()
    if file_name:
        time.sleep(1)  # 少し待機
        test_process_document(file_name)
    
    test_list_summaries()
    
    print("\n" + "="*50)
    print("✅ All tests completed!")
    print("="*50)

if __name__ == "__main__":
    main()