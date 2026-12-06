"""ANSAR local RAG application."""

from .rag import RAGEngine

__all__ = ["RAGEngine"]


def main() -> None:
    print("Run: streamlit run src/ansar/app.py")
