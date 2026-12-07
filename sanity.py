import sys, numpy as np, torch, open_clip
import core
from utils import preprocess

R = core.load_all()
meta, E = R["meta"], R["emb"]
rows = [0, 200, 450, 700, 899]

# CLIP image pipeline (same as the index)
clip, _, pre = open_clip.create_model_and_transforms("ViT-B-32-quickgelu", pretrained="openai")
clip.eval()

for i in rows:
    p = meta.img_path[i]
    d = core.embed_image(p) @ E["dinov2_s"][i]
    with torch.no_grad():
        v = clip.encode_image(pre(preprocess(p)).unsqueeze(0)).numpy()
    c = core._l2(v)[0] @ E["clip_b32"][i]
    print(i, meta.product_code[i], "dino cos %.5f | clip cos %.5f" % (d, c))

def show(tag, idx, sc):
    print("\n==", tag)
    print(meta.iloc[idx][["title", "category2_code", "price"]].assign(score=sc.round(3)).to_string())

show("text: schwarze Handtasche", *core.search_text("schwarze Handtasche"))
show("text: perfume", *core.search_text("perfume"))

# optional: python sanity.py path/to/lipstick.jpg
if len(sys.argv) > 1:
    img = sys.argv[1]
    show("image: query image", *core.search_image(img))
    show("combined: image + 'rouge à lèvres', w=0.3", *core.search_combined(img, "rouge à lèvres"))