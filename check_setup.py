import numpy as np, pandas as pd
from pathlib import Path

D = Path("data")
meta = pd.read_parquet(D / "platform_meta.parquet")
print("meta", meta.shape, meta.product_code.is_unique)

for n in ["dinov2_s", "clip_b32", "tfidf_char"]:
    a = np.load(D / "emb" / f"{n}.npy")
    print(n, a.shape, a.dtype, "norm range", np.linalg.norm(a, axis=1).min().round(4), np.linalg.norm(a, axis=1).max().round(4))

imgs = {p.stem: p for p in (D / "images").iterdir()}
missing = [c for c in meta.product_code if c not in imgs]
print("images", len(imgs), "missing:", missing[:5], len(missing))
print("joblib", (D / "emb" / "tfidf_char_vec.joblib").exists())