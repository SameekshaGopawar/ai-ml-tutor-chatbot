"""
Environment verification script for the domain-specific RAG chatbot project.
Run this after activating the venv to confirm every core library imports
and behaves as expected before we start building.
"""

import sys

print(f"Python: {sys.version}\n")

# --- PyTorch ---
import torch
print(f"torch: {torch.__version__}")
x = torch.tensor([1.0, 2.0, 3.0])
y = x * 2
assert y.tolist() == [2.0, 4.0, 6.0]
print(f"  tensor math check passed: {x.tolist()} * 2 = {y.tolist()}")
print(f"  CUDA available: {torch.cuda.is_available()} (expected False on this machine, CPU only)\n")

# --- Hugging Face ---
import transformers
print(f"transformers: {transformers.__version__}")

import sentence_transformers
print(f"sentence-transformers: {sentence_transformers.__version__}\n")

# --- LangChain ---
import langchain
print(f"langchain: {langchain.__version__}")

import langchain_community
print(f"langchain-community: {langchain_community.__version__}")

import langchain_openai
print(f"langchain-openai: {langchain_openai.__version__}\n")

# --- Vector search ---
import faiss
print(f"faiss: {faiss.__version__}")
index = faiss.IndexFlatL2(4)
index.add(torch.rand(3, 4).numpy())
assert index.ntotal == 3
print("  FAISS index build/add check passed\n")

# --- UI frameworks ---
import streamlit
print(f"streamlit: {streamlit.__version__}")

import gradio
print(f"gradio: {gradio.__version__}\n")

# --- OpenAI client ---
import openai
print(f"openai: {openai.__version__}")

print("\nAll core libraries imported and passed basic sanity checks.")
