"""Clean, offline environment for the benchmark. Import this BEFORE mnemosyne.

Anything that could point the run at a private config, a paid embedding
endpoint or a real memory store is removed, so the default local embedder
(BAAI/bge-small-en-v1.5 through fastembed) runs on a throwaway home and
anyone can repeat the numbers.
"""
import os
import tempfile

KEEP = {"MNEMOSYNE_FASTEMBED_CACHE_DIR"}  # where the model files are cached, nothing else


def clean_env(flag=None):
    for key in list(os.environ):
        if key.startswith(("MNEMOSYNE_", "HERMES_")) and key not in KEEP:
            del os.environ[key]
    for key in ("OPENAI_API_KEY", "OPENROUTER_API_KEY", "HF_ENDPOINT"):
        os.environ.pop(key, None)
    home = tempfile.mkdtemp(prefix="mnemosyne-bench-home-")
    os.environ["HERMES_HOME"] = home
    os.environ["MNEMOSYNE_DATA_DIR"] = home
    if flag is not None:
        os.environ["MNEMOSYNE_RECALL_CANONICAL_SEMANTIC"] = "1" if flag else "0"
    return home


def assert_local_embedder():
    from mnemosyne.core import embeddings as emb

    model = emb._DEFAULT_MODEL
    if emb._is_disabled() or emb._is_api_model(model):
        raise SystemExit(f"benchmark needs the local embedder, found model={model!r} api={emb._is_api_model(model)}")
    return model
