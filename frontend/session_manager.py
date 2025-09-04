import streamlit as st
from typing import Any, Dict, List

class SessionManager:
    @staticmethod
    def get(key: str, default: Any = None) -> Any:
        return st.session_state.get(key, default)
    
    @staticmethod
    def set(key: str, value: Any) -> None:
        st.session_state[key] = value
    
    @staticmethod
    def delete(key: str) -> None:
        if key in st.session_state:
            del st.session_state[key]
    
    @staticmethod
    def clear() -> None:
        st.session_state.clear()
    
    @staticmethod
    def add_to_list(key: str, value: Any) -> None:
        if key not in st.session_state:
            st.session_state[key] = []
        st.session_state[key].append(value)
    
    @staticmethod
    def get_list(key: str) -> List:
        return st.session_state.get(key, [])