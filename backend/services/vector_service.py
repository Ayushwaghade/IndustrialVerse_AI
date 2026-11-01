"""ChromaDB vector store service using LangChain and Google Generative AI Embeddings"""
import os

# Disable ChromaDB telemetry to prevent PostHog errors
os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")
os.environ.setdefault("CHROMA_TELEMETRY", "False")

from dotenv import load_dotenv
from pathlib import Path
load_dotenv()
env_backend = Path(__file__).parent.parent / ".env"
if env_backend.exists():
    load_dotenv(env_backend)

import logging
import json
from typing import List, Dict, Any, Optional

# Suppress broken posthog telemetry logger in chromadb
logging.getLogger("chromadb.telemetry.product.posthog").setLevel(logging.CRITICAL)
logging.getLogger("chromadb").setLevel(logging.WARNING)

# Patch ChromaDB sqlite seq_id decode bug where integer sequence IDs fail on len()
try:
    import chromadb.segment.impl.metadata.sqlite as chroma_sqlite
    _orig_decode_seq = chroma_sqlite._decode_seq_id
    def _safe_decode_seq_id(seq_id_bytes):
        if isinstance(seq_id_bytes, int):
            return seq_id_bytes
        return _orig_decode_seq(seq_id_bytes)
    chroma_sqlite._decode_seq_id = _safe_decode_seq_id
except Exception:
    pass

try:
    from chromadb.config import Settings
    _chroma_settings = Settings(anonymized_telemetry=False)
except Exception:
    _chroma_settings = None

try:
    from langchain_chroma import Chroma
except ImportError:
    try:
        from langchain_community.vectorstores import Chroma
    except ImportError:
        Chroma = None

try:
    from langchain_community.embeddings import DeterministicFakeEmbedding
except ImportError:
    try:
        from langchain_core.embeddings import FakeEmbeddings as DeterministicFakeEmbedding
    except ImportError:
        class DeterministicFakeEmbedding:
            def __init__(self, size=768): self.size = size
            def embed_documents(self, texts): return [[0.0]*self.size for _ in texts]
            def embed_query(self, text): return [0.0]*self.size

from langchain_core.documents import Document

logger = logging.getLogger(__name__)

# Guarantee absolute path to backend/db/chroma
DEFAULT_CHROMA_DIR = str(Path(__file__).parent.parent / "db" / "chroma")
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", DEFAULT_CHROMA_DIR)
_embedding_instance = None


def get_embedding_function():
    """
    Returns an embedding function:
    1. Google Generative AI Embeddings if GEMINI_API_KEY is available (cloud-based, 0 local RAM, fast)
    2. DeterministicFakeEmbedding fallback if no API key is set
    """
    global _embedding_instance
    if _embedding_instance is not None:
        return _embedding_instance

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if api_key:
        os.environ["GOOGLE_API_KEY"] = str(api_key)
        try:
            from langchain_google_genai import GoogleGenerativeAIEmbeddings
            model_name = os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-001")
            _embedding_instance = GoogleGenerativeAIEmbeddings(
                model=model_name
            )
            logger.info(f"Initialized GoogleGenerativeAIEmbeddings ({model_name}) for ChromaDB.")
            return _embedding_instance
        except Exception as e:
            logger.warning(f"Could not initialize GoogleGenerativeAIEmbeddings: {e}")

    logger.warning("Using DeterministicFakeEmbedding as fallback vector embedding function.")
    _embedding_instance = DeterministicFakeEmbedding(size=768)
    return _embedding_instance


def get_vectorstore(collection_name: str = "dataset_logs"):
    """Returns a LangChain Chroma instance for the given collection name."""
    if Chroma is None:
        return None
    try:
        chroma_kwargs = {
            "collection_name": collection_name,
            "embedding_function": get_embedding_function(),
            "persist_directory": CHROMA_PERSIST_DIR,
        }
        if _chroma_settings is not None:
            chroma_kwargs["client_settings"] = _chroma_settings
        return Chroma(**chroma_kwargs)
    except Exception as e:
        logger.warning(f"Could not initialize Chroma collection {collection_name}: {e}")
        return None


def build_dynamic_rag_query(machine_type: str, annotated_readings: Dict[str, dict]) -> str:
    """
    Constructs a targeted semantic search query from actual flagged anomalies.
    Example: 'Conveyor Belt failure anomalies: vibration temperature current'
    """
    anomalies = [
        param for param, info in annotated_readings.items()
        if info.get("status") in ("CRITICAL", "WARNING")
    ]
    if anomalies:
        return f"{machine_type} failure patterns: {' '.join(anomalies)}"
    return f"{machine_type} nominal operation baseline maintenance"


def store_dataset_embeddings(dataset_path: str, max_records: int = 5000):
    """
    Indexes failure dataset records into ChromaDB for RAG recall.
    Uses batching to avoid API burst limits.
    """
    if not os.path.exists(dataset_path):
        logger.warning(f"Dataset not found at {dataset_path}")
        return

    vectorstore = get_vectorstore("dataset_logs")
    if vectorstore is None:
        return

    try:
        current_count = vectorstore._collection.count()
        if current_count >= 100:
            logger.info(f"Dataset embeddings already present in ChromaDB ({current_count} records). Skipping re-index.")
            return
    except Exception as e:
        logger.debug(f"Chroma count check: {e}")

    try:
        with open(dataset_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        logger.error(f"Failed to read dataset file {dataset_path}: {e}")
        return

    docs = []
    for log in data[:max_records]:
        sensors = log.get("sensor_data", {})
        sensor_str = ", ".join(f"{k}={v}" for k, v in sensors.items())
        text = (
            f"Machine: {log.get('machine_type')} | ID: {log.get('machine_id')}\n"
            f"Failure Label: {log.get('failure_label')} | Criticality: {log.get('criticality')}\n"
            f"Health Score: {log.get('health_score')}% | Days to Failure: {log.get('failure_in_days')}\n"
            f"Sensors: {sensor_str}\n"
            f"Log: {log.get('log_text', '')}\n"
            f"Action: {log.get('maintenance_action', '')}"
        )
        metadata = {
            "machine_id": str(log.get("machine_id", "")),
            "machine_type": str(log.get("machine_type", "")),
            "failure_label": str(log.get("failure_label", "")),
            "criticality": str(log.get("criticality", "")),
        }
        docs.append(Document(page_content=text, metadata=metadata))

    # Add in batches of 100
    batch_size = 100
    for i in range(0, len(docs), batch_size):
        batch = docs[i:i + batch_size]
        try:
            vectorstore.add_documents(batch)
        except Exception as e:
            logger.error(f"Error adding vector batch {i}-{i+batch_size}: {e}")
            break

    logger.info(f"Indexed {len(docs)} failure records into ChromaDB.")


def store_hitl_correction_embedding(machine_id: str, machine_type: str, correction: str, previous_diagnosis: dict):
    """
    Stores human engineer corrections into ChromaDB so future diagnostics recall them!
    """
    vectorstore = get_vectorstore("hitl_corrections")
    if vectorstore is None:
        return

    text = (
        f"HUMAN CORRECTION on {machine_type} ({machine_id}):\n"
        f"Correction: {correction}\n"
        f"Previous Erroneous Diagnosis: {json.dumps(previous_diagnosis)[:500]}"
    )
    doc = Document(
        page_content=text,
        metadata={"machine_id": machine_id, "machine_type": machine_type}
    )
    try:
        vectorstore.add_documents([doc])
        logger.info(f"Stored HITL correction in ChromaDB for {machine_id}")
    except Exception as e:
        logger.error(f"Error storing HITL embedding: {e}")


def query_rag_context(query_text: str, machine_type: str = None, n_results: int = 3) -> str:
    """
    Queries both historical failures and prior human engineer corrections.
    Returns synthesized text context for agent prompts.
    """
    context_parts = []

    # 1. Query past human corrections first (highest priority domain knowledge)
    hitl_store = get_vectorstore("hitl_corrections")
    if hitl_store:
        try:
            hitl_results = hitl_store.similarity_search(query_text, k=2)
            if hitl_results:
                context_parts.append("=== PAST HUMAN OPERATOR CORRECTIONS ===")
                for r in hitl_results:
                    context_parts.append(r.page_content[:400])
        except Exception as e:
            logger.debug(f"HITL RAG query error: {e}")

    # 2. Query historical failure records
    dataset_store = get_vectorstore("dataset_logs")
    if dataset_store:
        try:
            filter_kwargs = {"filter": {"machine_type": machine_type}} if machine_type else {}
            results = dataset_store.similarity_search(query_text, k=n_results, **filter_kwargs)
            if not results and machine_type:
                # Fallback without type filter
                results = dataset_store.similarity_search(query_text, k=n_results)

            if results:
                context_parts.append("=== HISTORICAL SIMILAR FAILURE PATTERNS ===")
                for r in results:
                    context_parts.append(r.page_content[:450])
        except Exception as e:
            logger.debug(f"Dataset RAG query error: {e}")

    return "\n\n".join(context_parts) if context_parts else "Standard operational baseline"


# Backwards compatibility wrappers
def store_machine_embeddings(session_id: str, machines: List[Dict[str, Any]]):
    pass

def query_similar_logs(query_text: str, session_id: str = None, n_results: int = 5):
    return []

def query_dataset(query_text: str, n_results: int = 5):
    store = get_vectorstore("dataset_logs")
    if not store:
        return []
    try:
        results = store.similarity_search(query_text, k=n_results)
        return [{"text": doc.page_content, "metadata": doc.metadata} for doc in results]
    except Exception:
        return []
