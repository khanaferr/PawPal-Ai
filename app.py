import streamlit as st
import os
import shutil
import uuid
from pathlib import Path
from dotenv import load_dotenv

from rag_loading import load_documents_from_folder
from rag_chunking import chunk_documents
from rag_embedding import embed_texts
from rag_vector_db import get_db_collection, get_vector_db_client
from agent_workflow import run_agent_system
from pawpal_db import (
    get_statistics,
    PET_DB,
    load_database,
    add_pet,
    delete_pet,
    get_all_pets
)

# --------------------------------------------------
# Setup
# --------------------------------------------------
load_dotenv()
load_database()

st.set_page_config(
    page_title="PawPal AI",
    page_icon="🐾",
    layout="wide"
)

# --------------------------------------------------
# Session State
# --------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello. I can help with pet adoption or veterinary questions. Upload documents to enable medical guidance."
        }
    ]

if "indexed" not in st.session_state:
    st.session_state.indexed = False

if "collection_count" not in st.session_state:
    st.session_state.collection_count = 0

# --------------------------------------------------
# API Detection
# --------------------------------------------------
deepseek_key = os.getenv("DEEPSEEK_API_KEY")
openai_key = os.getenv("OPENAI_API_KEY")

api_key = deepseek_key or openai_key
api_provider = "deepseek" if deepseek_key else ("openai" if openai_key else None)

if api_provider:
    st.session_state.api_provider = api_provider

# --------------------------------------------------
# Header
# --------------------------------------------------
header_left, header_right = st.columns([3, 1])

with header_left:
    st.title("PawPal AI")
    st.caption("AI-powered pet adoption and veterinary assistant using RAG and multi-agent systems")

with header_right:
    st.metric(
        "System",
        "Ready" if api_key else "API Missing"
    )

# --------------------------------------------------
# Sidebar
# --------------------------------------------------
with st.sidebar:
    st.subheader("Configuration")

    st.write(f"API Provider: `{api_provider or 'None'}`")
    st.write(f"API Status: `{'Connected' if api_key else 'Missing'}`")

    if not api_key:
        st.error("Add DEEPSEEK_API_KEY or OPENAI_API_KEY to .env")

    st.divider()

    with st.expander("Advanced RAG Settings"):
        chunk_size = st.slider("Chunk Size", 200, 1000, 500, 50)
        overlap = st.slider("Chunk Overlap", 0, 200, 50, 10)
        top_k = st.slider("Top K Results", 1, 10, 4)

    st.divider()

    st.subheader("Knowledge Base")

    uploaded_files = st.file_uploader(
        "Upload documents",
        type=["pdf", "txt", "docx"],
        accept_multiple_files=True
    )

    col_a, col_b = st.columns(2)
    index_btn = col_a.button("Index", use_container_width=True)
    clear_btn = col_b.button("Clear", use_container_width=True)

# --------------------------------------------------
# Index Documents
# --------------------------------------------------
if index_btn:
    if not uploaded_files:
        st.error("Upload files first.")
    else:
        upload_dir = Path("docs_temp")
        upload_dir.mkdir(exist_ok=True)

        for file in uploaded_files:
            with open(upload_dir / file.name, "wb") as f:
                f.write(file.getbuffer())

        with st.spinner("Indexing documents..."):
            try:
                docs = load_documents_from_folder(str(upload_dir))
                chunks = chunk_documents(docs, chunk_size, overlap)

                texts = [c["text"] for c in chunks]
                embeddings = embed_texts(texts)

                collection = get_db_collection("vet_knowledge_base")

                collection.upsert(
                    ids=[str(uuid.uuid4()) for _ in texts],
                    embeddings=embeddings,
                    documents=texts,
                    metadatas=[
                        {
                            "source": c.get("source", "unknown"),
                            "doc_id": c.get("doc_id", 0),
                            "chunk_id": c.get("chunk_id", 0)
                        }
                        for c in chunks
                    ]
                )

                st.session_state.indexed = True
                st.session_state.collection_count = collection.count()
                st.success("Documents indexed successfully.")

            except Exception as e:
                st.error(str(e))
            finally:
                shutil.rmtree(upload_dir)

# --------------------------------------------------
# Clear Knowledge Base
# --------------------------------------------------
if clear_btn:
    try:
        client = get_vector_db_client()
        for col in client.list_collections():
            client.delete_collection(col.name)

        st.cache_resource.clear()
        st.session_state.indexed = False
        st.session_state.collection_count = 0
        st.success("Knowledge base cleared.")

    except Exception as e:
        st.error(str(e))

# --------------------------------------------------
# Tabs
# --------------------------------------------------
tab_chat, tab_db, tab_about = st.tabs(["Chat", "Pet Database", "About"])

# --------------------------------------------------
# Chat Tab
# --------------------------------------------------
with tab_chat:
    st.subheader("Chat Assistant")

    chat_box = st.container(height=450)
    with chat_box:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    prompt = st.chat_input("Ask about adoption or veterinary care")

    if prompt:
        if not api_key:
            st.error("API key missing.")
        else:
            st.session_state.messages.append({"role": "user", "content": prompt})

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        response = run_agent_system(
                            prompt,
                            api_key,
                            st.session_state.get("api_provider")
                        )
                        st.markdown(response)
                        st.session_state.messages.append(
                            {"role": "assistant", "content": response}
                        )
                    except Exception as e:
                        st.error(str(e))

# --------------------------------------------------
# Pet Database Tab
# --------------------------------------------------
with tab_db:
    st.subheader("Pet Database")

    add_tab, browse_tab = st.tabs(["Add Pet", "Browse Pets"])

    # -------- Add Pet --------
    with add_tab:
        with st.form("add_pet_form"):
            c1, c2, c3 = st.columns(3)

            with c1:
                name = st.text_input("Name *")
                species = st.selectbox("Species *", ["Dog", "Cat", "Other"])

            with c2:
                breed = st.text_input("Breed *")
                age = st.number_input("Age", 0, 30, 1)

            with c3:
                energy = st.selectbox("Energy", ["High", "Medium", "Low"])
                size = st.selectbox("Size", ["Small", "Medium", "Large"])

            temperament = st.text_input("Temperament")
            fee = st.number_input("Adoption Fee", 0, step=10)

            submitted = st.form_submit_button("Add Pet")

            if submitted:
                if not name or not breed:
                    st.error("Name and breed required.")
                else:
                    add_pet(
                        name=name,
                        species=species,
                        breed=breed,
                        age=age,
                        energy=energy,
                        size=size,
                        temperament=temperament,
                        adoption_fee=fee,
                        status="User Added"
                    )
                    st.success("Pet added successfully.")

    # -------- Browse Pets --------
    with browse_tab:
        f1, f2, f3 = st.columns(3)

        species_filter = f1.selectbox("Species", ["All", "Dog", "Cat", "Other"])
        energy_filter = f2.selectbox("Energy", ["All", "High", "Medium", "Low"])
        size_filter = f3.selectbox("Size", ["All", "Small", "Medium", "Large"])

        pets = get_all_pets()
        filtered = [
            p for p in pets
            if (species_filter == "All" or p["species"] == species_filter)
            and (energy_filter == "All" or p["energy"] == energy_filter)
            and (size_filter == "All" or p["size"] == size_filter)
        ]

        grid = st.columns(2)
        for i, pet in enumerate(filtered):
            with grid[i % 2]:
                with st.container(border=True):
                    st.markdown(f"### {pet['name']}")
                    st.caption(f"{pet['species']} • {pet['breed']}")
                    st.write(f"Age: {pet['age']}")
                    st.write(f"Energy: {pet['energy']}")
                    st.write(f"Size: {pet['size']}")
                    st.write(f"Status: {pet['status']}")

                    if st.button("Delete", key=f"del_{pet['id']}"):
                        delete_pet(pet["id"])
                        st.rerun()

# --------------------------------------------------
# About Tab
# --------------------------------------------------
with tab_about:
    st.subheader("About PawPal")

    st.markdown("""
    PawPal AI combines Retrieval-Augmented Generation with a multi-agent architecture
    to assist with pet adoption and veterinary guidance.

    **Core Features**
    - Document-based medical advice
    - Intelligent agent routing
    - Pet adoption database
    - Streamlit interactive UI
    """)

    st.divider()

    a, b, c = st.columns(3)
    a.metric("Knowledge Base", "Indexed" if st.session_state.indexed else "Empty")
    b.metric("Chunks", st.session_state.collection_count)
    c.metric("Pets", len(PET_DB["pets"]))
