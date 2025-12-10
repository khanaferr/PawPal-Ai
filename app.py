import streamlit as st
import os
import shutil
import uuid
from pathlib import Path
from dotenv import load_dotenv
from rag_loading import load_documents_from_folder
from rag_chunking import chunk_documents
from rag_embedding import embed_texts
from rag_vector_db import get_db_collection
from agent_workflow import run_agent_system
from pawpal_db import get_statistics, PET_DB, load_database

load_dotenv()
load_database()

st.set_page_config(
    page_title="PawPal AI",
    page_icon="🐾",
    layout="wide"
)

st.title("🐾 PawPal: AI Vet & Adoption Center")
st.markdown("**Your intelligent pet adoption and veterinary assistant powered by RAG and Multi-Agent Systems**")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I can help you **Adopt a Pet** or answer **Vet Questions** based on your uploaded manuals. Upload documents to get started!"}
    ]

if "indexed" not in st.session_state:
    st.session_state.indexed = False

if "collection_count" not in st.session_state:
    st.session_state.collection_count = 0

with st.sidebar:
    st.header("⚙️ Configuration")
    
    deepseek_key = os.getenv("DEEPSEEK_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    api_key = deepseek_key or openai_key
    api_provider = "deepseek" if deepseek_key else ("openai" if openai_key else None)
    
    if api_provider:
        st.session_state.api_provider = api_provider
    
    if not api_key:
        st.error("⚠️ API Key not found in .env file. Please add DEEPSEEK_API_KEY or OPENAI_API_KEY to .env")
    
    st.markdown("---")
    
    with st.expander("🔧 Advanced Settings"):
        chunk_size = st.slider(
            "Chunk Size",
            min_value=200,
            max_value=1000,
            value=500,
            step=50,
            help="Size of text chunks for RAG"
        )
        
        overlap = st.slider(
            "Chunk Overlap",
            min_value=0,
            max_value=200,
            value=50,
            step=10,
            help="Overlap between chunks"
        )
        
        top_k = st.slider(
            "Top K Results",
            min_value=1,
            max_value=10,
            value=4,
            step=1,
            help="Number of relevant chunks to retrieve"
        )
    
    st.markdown("---")
    
    st.markdown("### 📚 Knowledge Base")
    
    uploaded_files = st.file_uploader(
        "Upload Vet Manuals (PDF/TXT/DOCX)",
        accept_multiple_files=True,
        type=['pdf', 'txt', 'docx'],
        help="Upload veterinary documents for RAG"
    )
    
    if st.button("📥 Index Documents", type="primary", use_container_width=True):
        if not uploaded_files:
            st.error("Please upload files first!")
        else:
            # Save uploaded files
            upload_dir = Path("docs_temp")
            upload_dir.mkdir(exist_ok=True)
            
            saved_files = []
            for file in uploaded_files:
                file_path = upload_dir / file.name
                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())
                saved_files.append(str(file_path))
            
            with st.spinner("🔄 Indexing Knowledge Base..."):
                try:
                    docs = load_documents_from_folder(str(upload_dir))
                    
                    if not docs:
                        st.error("No documents could be loaded!")
                    else:
                        chunks = chunk_documents(docs, chunk_size=chunk_size, overlap=overlap)
                        text_list = [c["text"] for c in chunks]
                        embeddings = embed_texts(text_list)
                        collection = get_db_collection("vet_knowledge_base")
                        
                        ids_list = [f"{uuid.uuid4()}" for _ in range(len(chunks))]
                        metadata_list = [
                            {
                                "source": c.get("source", "unknown"),
                                "doc_id": c.get("doc_id", 0),
                                "chunk_id": c.get("chunk_id", 0)
                            }
                            for c in chunks
                        ]
                        
                        collection.upsert(
                            ids=ids_list,
                            embeddings=embeddings,
                            documents=text_list,
                            metadatas=metadata_list
                        )
                        
                        st.session_state.indexed = True
                        st.session_state.collection_count = collection.count()
                        st.success(f"✅ Indexed {len(chunks)} chunks from {len(docs)} documents!")
                        
                except Exception as e:
                    st.error(f"Error indexing: {str(e)}")
                finally:
                    if upload_dir.exists():
                        shutil.rmtree(upload_dir)
    
    st.markdown("---")
    
    st.markdown("### 📊 Pet Database Stats")
    try:
        stats = get_statistics()
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Pets", stats['total_pets'])
        with col2:
            st.metric("Avg Age", f"{stats['average_age']:.1f} yrs")
        
        with st.expander("View Details"):
            st.json(stats)
    except Exception as e:
        st.error(f"Error loading stats: {e}")

tab1, tab2, tab3 = st.tabs(["💬 Chat", "📊 Database", "ℹ️ About"])

with tab1:
    st.header("Chat with PawPal")
    
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
    
    if prompt := st.chat_input("Ask about adoption or medical advice..."):
        if not api_key:
            st.error("⚠️ API Key not found. Please add DEEPSEEK_API_KEY or OPENAI_API_KEY to your .env file.")
        else:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.write(prompt)
            
            with st.chat_message("assistant"):
                with st.spinner("🤔 Thinking..."):
                    try:
                        response = run_agent_system(prompt, api_key, st.session_state.get("api_provider", None))
                        st.write(response)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                    except Exception as e:
                        error_msg = f"❌ Error: {str(e)}"
                        st.error(error_msg)
                        st.session_state.messages.append({"role": "assistant", "content": error_msg})

with tab2:
    st.header("🐕 Pet Database")
    
    sub_tab1, sub_tab2 = st.tabs(["➕ Add Your Pet", "🔍 Browse Pets"])
    
    with sub_tab1:
        st.subheader("Add Your Pet to the Database")
        st.markdown("Share information about your pet!")
        
        with st.form("add_pet_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                pet_name = st.text_input("Pet Name *", placeholder="e.g., Max")
                pet_species = st.selectbox("Species *", ["Dog", "Cat", "Other"])
                pet_breed = st.text_input("Breed *", placeholder="e.g., Golden Retriever")
                pet_age = st.number_input("Age (years) *", min_value=0, max_value=30, value=1, step=1)
            
            with col2:
                pet_energy = st.selectbox("Energy Level *", ["High", "Medium", "Low"])
                pet_size = st.selectbox("Size *", ["Small", "Medium", "Large"])
                pet_temperament = st.text_input("Temperament (comma-separated)", placeholder="e.g., Friendly, Active, Loyal")
                pet_fee = st.number_input("Adoption Fee (optional)", min_value=0, value=0, step=10)
            
            submitted = st.form_submit_button("🐾 Add Pet", type="primary", use_container_width=True)
            
            if submitted:
                if not pet_name or not pet_breed:
                    st.error("⚠️ Please fill in all required fields (marked with *)")
                else:
                    from pawpal_db import add_pet
                    result = add_pet(
                        name=pet_name,
                        species=pet_species,
                        breed=pet_breed,
                        age=pet_age,
                        energy=pet_energy,
                        size=pet_size,
                        temperament=pet_temperament,
                        adoption_fee=pet_fee,
                        status="User Added"
                    )
                    
                    if result["success"]:
                        st.success(f"✅ Successfully added {pet_name} to the database! (ID: {result['pet_id']})")
                        st.balloons()
                    else:
                        st.error(f"❌ Error: {result.get('error', 'Unknown error')}")
    
    with sub_tab2:
        st.subheader("Browse Pet Database")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            species_filter = st.selectbox(
                "Species",
                ["All", "Dog", "Cat", "Other"],
                index=0
            )
        
        with col2:
            energy_filter = st.selectbox(
                "Energy Level",
                ["All", "High", "Medium", "Low"],
                index=0
            )
        
        with col3:
            size_filter = st.selectbox(
                "Size",
                ["All", "Small", "Medium", "Large"],
                index=0
            )
        
        from pawpal_db import search_pets_tool, get_all_pets
        
        all_pets = get_all_pets()
        filtered_pets = [
            pet for pet in all_pets
            if (species_filter == "All" or pet.get("species", "").lower() == species_filter.lower())
            and (energy_filter == "All" or pet.get("energy", "").lower() == energy_filter.lower())
            and (size_filter == "All" or pet.get("size", "").lower() == size_filter.lower())
        ]
        
        st.metric("Total Pets Found", len(filtered_pets))
        
        if filtered_pets:
            cols = st.columns(2)
            for idx, pet in enumerate(filtered_pets):
                with cols[idx % 2]:
                    with st.container():
                        col_header, col_delete = st.columns([4, 1])
                        with col_header:
                            if pet.get("status") == "User Added":
                                st.markdown(f"### {pet['name']} 🐾 👤")
                            else:
                                st.markdown(f"### {pet['name']} 🐾")
                        
                        with col_delete:
                            st.markdown("<br>", unsafe_allow_html=True)
                            delete_key = f"delete_{pet['id']}"
                            if st.button("🗑️", key=delete_key, help="Delete this pet"):
                                from pawpal_db import delete_pet
                                result = delete_pet(pet['id'])
                                if result["success"]:
                                    st.success(f"✅ {pet['name']} deleted successfully!")
                                    st.rerun()
                                else:
                                    st.error(f"❌ {result.get('error', 'Failed to delete pet')}")
                        
                        st.markdown(f"**Species:** {pet['species']}")
                        st.markdown(f"**Breed:** {pet['breed']}")
                        st.markdown(f"**Age:** {pet['age']} years")
                        st.markdown(f"**Energy:** {pet['energy']}")
                        st.markdown(f"**Size:** {pet['size']}")
                        
                        if pet.get('temperament'):
                            st.markdown(f"**Temperament:** {', '.join(pet['temperament']) if isinstance(pet['temperament'], list) else pet['temperament']}")
                        
                        if pet.get('adoption_fee', 0) > 0:
                            st.markdown(f"**Adoption Fee:** ${pet['adoption_fee']}")
                        
                        st.markdown(f"**Status:** {pet['status']}")
                        st.markdown(f"**ID:** #{pet['id']}")
                        st.markdown("---")
        else:
            st.info("No pets match your filters.")

with tab3:
    st.header("ℹ️ About PawPal")
    
    st.markdown("""
    ### 🎯 Features
    
    **1. RAG (Retrieval-Augmented Generation)**
    - Upload veterinary documents
    - Automatic chunking and embedding
    - Semantic search for relevant context
    - Context-aware responses
    
    **2. Multi-Agent Workflow**
    - **Router Agent**: Intelligently routes queries to specialists
    - **Adoption Agent**: Helps find the perfect pet match
    - **Vet Agent**: Provides medical advice using RAG
    - **Statistics Agent**: Shows database insights
    - **Sequential Orchestrator**: Coordinates agents in sequence
    
    **3. Python Data Structures**
    - Extensive use of dictionaries for data organization
    - List comprehensions for efficient data processing
    - Dictionary comprehensions for transformations
    
    **4. Interactive UI**
    - Multiple Streamlit widgets (sliders, selectboxes, expanders, metrics)
    - Real-time chat interface
    - Database browsing
    - Advanced configuration options
    """)
    
    st.markdown("---")
    
    st.subheader("📈 System Status")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status = "✅ Indexed" if st.session_state.indexed else "❌ Not Indexed"
        st.metric("Knowledge Base", status)
    
    with col2:
        st.metric("Chunks Indexed", st.session_state.collection_count)
    
    with col3:
        st.metric("Total Pets", len(PET_DB["pets"]))
