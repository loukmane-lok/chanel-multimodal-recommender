from pathlib import Path
import numpy as np, pandas as pd, joblib, torch, streamlit as st
from transformers import AutoImageProcessor, AutoModel
from sentence_transformers import SentenceTransformer
from utils import preprocess, clean_title

D = Path(__file__).parent / "data"
K = 10


def _l2(x):
    return x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12)


def _z(s):
    return (s - s.mean()) / (s.std() + 1e-9)


@st.cache_resource(show_spinner="Loading models and index...")
def load_all():
    meta = pd.read_parquet(D / "platform_meta.parquet").reset_index(drop=True)
    paths = {p.stem: p for p in (D / "images").iterdir()}
    meta["img_path"] = meta.product_code.map(paths)
    emb = {n: np.load(D / "emb" / f"{n}.npy") for n in ["dinov2_s", "clip_b32", "tfidf_char"]}
    assert all(len(v) == len(meta) for v in emb.values())
    proc = AutoImageProcessor.from_pretrained("facebook/dinov2-small")
    dino = AutoModel.from_pretrained("facebook/dinov2-small").eval()
    clip_txt = SentenceTransformer("sentence-transformers/clip-ViT-B-32-multilingual-v1")
    tfidf = joblib.load(D / "emb" / "tfidf_char_vec.joblib")
    return dict(meta=meta, emb=emb, proc=proc, dino=dino, clip_txt=clip_txt, tfidf=tfidf)


def embed_image(img):
    """img: path or file-like (Streamlit upload). Same pipeline as the index."""
    R = load_all()
    im = preprocess(img)
    x = R["proc"](images=[im], return_tensors="pt", do_resize=False, do_center_crop=False)
    with torch.no_grad():
        v = R["dino"](**x).last_hidden_state[:, 0].numpy()
    return _l2(v)[0].astype(np.float32)


def embed_text_clip(q):
    return _l2(load_all()["clip_txt"].encode([q]))[0].astype(np.float32)


def tfidf_query(q):
    v = load_all()["tfidf"].transform([clean_title(q)]).toarray()
    return _l2(v)[0].astype(np.float32)


def _top(scores, k=K):
    idx = np.argsort(-scores)[:k]
    return idx, scores[idx]


def search_image(img, k=K):
    return _top(load_all()["emb"]["dinov2_s"] @ embed_image(img), k)


def search_text(q, k=K):
    return _top(load_all()["emb"]["clip_b32"] @ embed_text_clip(q), k)


def search_combined(img, q, w=0.3, k=K):
    E = load_all()["emb"]
    s_img = E["dinov2_s"] @ embed_image(img)
    if not q or not q.strip():          # no text -> image only
        return _top(s_img, k)
    s_txt = E["tfidf_char"] @ tfidf_query(q)
    return _top((1 - w) * _z(s_img) + w * _z(s_txt), k)