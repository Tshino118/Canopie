import streamlit as st
import pandas as pd
from datetime import datetime
import json
import os

from config import config
from api_client import APIClient
from session_manager import SessionManager

st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon=config.PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

api_client = APIClient()
session_manager = SessionManager()

def initialize_session_state():
    if "uploaded_files" not in st.session_state:
        st.session_state.uploaded_files = []
    if "selected_files" not in st.session_state:
        st.session_state.selected_files = []
    if "processing_results" not in st.session_state:
        st.session_state.processing_results = []

def check_api_connection():
    if not api_client.health_check():
        st.error("⚠️ バックエンドAPIに接続できません。サービスが起動していることを確認してください。")
        return False
    return True

def main():
    initialize_session_state()
    
    st.title("📄 ドキュメント要約システム")
    st.markdown("---")
    
    if not check_api_connection():
        return
    
    sidebar()
    
    tab1, tab2, tab3, tab4 = st.tabs(["📤 アップロード", "📝 処理", "📊 結果", "📚 履歴"])
    
    with tab1:
        upload_section()
    
    with tab2:
        process_section()
    
    with tab3:
        results_section()
    
    with tab4:
        history_section()

def sidebar():
    with st.sidebar:
        st.header("📋 システム情報")
        
        # LLMステータス表示
        llm_status = api_client.get_llm_status()
        st.info(f"🤖 LLMプロバイダー: {llm_status.get('provider', 'Unknown')}")
        
        try:
            docs = api_client.list_documents()
            summaries = api_client.list_summaries()
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("アップロード済み", len(docs))
            with col2:
                st.metric("要約済み", len(summaries))
        except:
            st.error("統計情報の取得に失敗しました")
        
        st.markdown("---")
        st.header("⚙️ 設定")
        
        st.selectbox(
            "処理モード",
            ["バッチ処理", "個別選択"],
            key="processing_mode"
        )
        
        if st.button("🗑️ キャッシュクリア"):
            st.session_state.clear()
            st.rerun()

def upload_section():
    st.header("ドキュメントアップロード")
    
    uploaded_file = st.file_uploader(
        "ファイルを選択してください",
        type=["pdf", "docx", "doc", "txt"],
        help="対応形式: PDF, Word, テキスト"
    )
    
    if uploaded_file:
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.info(f"📎 {uploaded_file.name} ({uploaded_file.size / 1024:.2f} KB)")
        
        with col2:
            if st.button("アップロード", type="primary"):
                with st.spinner("アップロード中..."):
                    try:
                        result = api_client.upload_document(uploaded_file)
                        st.success(f"✅ {result['file_name']} をアップロードしました")
                        st.session_state.uploaded_files.append(result)
                    except Exception as e:
                        st.error(f"❌ アップロードに失敗しました: {str(e)}")
    
    if st.session_state.uploaded_files:
        st.markdown("### 📁 アップロード済みファイル")
        for file_info in st.session_state.uploaded_files:
            st.write(f"- {file_info['file_name']}")

def process_section():
    st.header("ドキュメント処理")
    
    # LLMプロバイダー情報の表示
    llm_status = api_client.get_llm_status()
    if llm_status.get('status') == 'active':
        st.success(f"✅ LLMプロバイダー: {llm_status.get('provider')} が有効です")
    else:
        st.warning("⚠️ LLMプロバイダーの状態を確認してください")
    
    try:
        documents = api_client.list_documents()
        
        if not documents:
            st.warning("処理可能なドキュメントがありません。まずファイルをアップロードしてください。")
            return
        
        df = pd.DataFrame(documents)
        df['選択'] = False
        
        if st.session_state.get("processing_mode") == "個別選択":
            st.markdown("### ファイル選択")
            
            edited_df = st.data_editor(
                df[['選択', 'file_name', 'file_size']],
                hide_index=True,
                use_container_width=True,
                column_config={
                    "選択": st.column_config.CheckboxColumn(
                        "選択",
                        help="処理するファイルを選択",
                        default=False,
                    ),
                    "file_name": "ファイル名",
                    "file_size": st.column_config.NumberColumn(
                        "サイズ (bytes)",
                        format="%d",
                    ),
                },
            )
            
            selected_files = edited_df[edited_df['選択']]['file_name'].tolist()
            
            if st.button("選択したファイルを処理", type="primary", disabled=len(selected_files) == 0):
                process_files(selected_files)
        
        else:  # バッチ処理
            st.markdown("### バッチ処理")
            st.info(f"📁 {len(documents)} 個のファイルが処理されます")
            
            if st.button("すべて処理", type="primary"):
                all_files = [doc['file_name'] for doc in documents]
                process_files(all_files)
    
    except Exception as e:
        st.error(f"ドキュメントリストの取得に失敗しました: {str(e)}")

def process_files(file_names):
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    results = []
    for i, file_name in enumerate(file_names):
        status_text.text(f"処理中: {file_name}")
        progress_bar.progress((i + 1) / len(file_names))
        
        try:
            result = api_client.process_document(file_name)
            results.append(result)
            st.success(f"✅ {file_name} の処理が完了しました")
        except Exception as e:
            st.error(f"❌ {file_name} の処理に失敗しました: {str(e)}")
            results.append({"file_name": file_name, "status": "failed", "error": str(e)})
    
    st.session_state.processing_results = results
    status_text.text("処理完了！")

def results_section():
    st.header("処理結果")
    
    if not st.session_state.processing_results:
        st.info("処理結果がありません。ドキュメントを処理してください。")
        return
    
    for result in st.session_state.processing_results:
        with st.expander(f"📄 {result.get('file_name', 'Unknown')}"):
            if result.get('status') == 'processed':
                st.markdown("### 要約")
                st.write(result.get('summary', 'N/A'))
                
                if result.get('diff'):
                    st.markdown("### 変更点")
                    st.info(result['diff'])
                
                st.markdown("### メタデータ")
                st.json(result.get('metadata', {}))
            else:
                st.error(f"処理に失敗しました: {result.get('error', 'Unknown error')}")

def history_section():
    st.header("処理履歴")
    
    try:
        summaries = api_client.list_summaries()
        
        if not summaries:
            st.info("処理履歴がありません。")
            return
        
        st.markdown(f"### 📊 要約ファイル一覧 ({len(summaries)} 件)")
        
        for summary_file in summaries:
            col1, col2 = st.columns([4, 1])
            
            with col1:
                st.write(f"📄 {summary_file}")
            
            with col2:
                if st.button("削除", key=f"del_{summary_file}"):
                    try:
                        doc_name = summary_file.replace("_summary.json", "")
                        api_client.delete_document(doc_name)
                        st.success(f"削除しました: {doc_name}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"削除に失敗しました: {str(e)}")
    
    except Exception as e:
        st.error(f"履歴の取得に失敗しました: {str(e)}")

if __name__ == "__main__":
    main()