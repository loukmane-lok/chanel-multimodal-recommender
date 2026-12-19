# Chanel multimodal product recommender
Helps customers find the Chanel products they want from a photo, a description, or both. Faster discovery, similar-item suggestions when a product is out of stock, no manual tagging. Prototype web app on 900 products.

M2 Big Data (Paris 8). Content-based recommender on the HF dataset `DBQ/Chanel.Product.prices.Germany`. `category2_code` is displayed only, never used in retrieval.

## Overview

### Input

- **Image**: a product photo uploaded by the user (jpg, png, webp).
- **Text**: a free-text query (German works best).
- **Both**: image + text, with an adjustable text weight w (default 0.3).
- **Catalogue**: 900 products (image, German title, category, price): the items of the full dataset (1,300+ rows) whose image could still be downloaded; the other image URLs were broken.

### Method

Three retrieval modes, brute-force cosine similarity over the 900-item gallery, top 10 returned.

| Mode     | Query encoder                      | Index                          | Score                           |
| -------- | ---------------------------------- | ------------------------------ | ------------------------------- |
| Image    | DINOv2-small (CLS token)           | dinov2_s image vectors         | cosine                          |
| Text     | CLIP multilingual text encoder     | clip_b32 image vectors         | cosine                          |
| Combined | DINOv2 image + TF-IDF char n-grams | dinov2_s + tfidf_char (titles) | (1-w)·z(img) + w·z(text), w=0.3 |

z = z-score of the similarity vector over the gallery, per query and per modality. Uploaded images go through the same preprocessing as the index (white padding, 224x224). `sanity.py` checks that the app reproduces the stored vectors (cosine = 1.00000).

### Output

Top 10 products, each with image, title, `category2_code`, price and score. Combined scores are z-score fusions, not cosines.

### Added value

- **"Find similar" without manual tagging**: a customer or advisor uploads a photo and gets matching catalogue items, with no reliance on hand-written metadata.
- **Free-text catalogue search** with a multilingual encoder, useful for international storefronts (text mode only).
- **Refinement by combining image and text**, with a slider so the business controls the balance.
- **Low cost**: small models, CPU only, no training, runs on a laptop; re-indexing = recomputing the embeddings.
- **Cross-selling and substitution**: similar items to suggest, or to offer when a product is out of stock.
- **Honest scope**: prototype on 900 items, offline metrics only (no measured business impact); text quality is limited by short German titles.

## Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

The first run downloads `facebook/dinov2-small` and `clip-ViT-B-32-multilingual-v1`. `scikit-learn` must stay at 1.6.1 (pickled TF-IDF vectorizer).

## Run

```bash
streamlit run app.py
python sanity.py data/images/<some_image>   # optional pipeline check
```

## Structure

```
app.py          Streamlit UI (3 tabs)
core.py         model loading (cached) + search_image / search_text / search_combined
utils.py        load_rgb, preprocess, clean_title (shared with the notebooks)
sanity.py       checks that the app pipeline reproduces the stored vectors
check_setup.py  data folder check
data/           platform_meta.parquet, images/, emb/ (row-aligned, L2-normalised)
notebooks/      Parts 1-3 (EDA, visual descriptors, text descriptors)
```

## Notebooks

| Notebook                       | Content                                                                                      |
| ------------------------------ | -------------------------------------------------------------------------------------------- |
| `01_EDA.ipynb`                 | Part 1: EDA of the dataset (900 products)                                                    |
| `02_visual_descriptors.ipynb`  | Part 2: visual descriptors (DINOv2, CLIP, ResNet50, HOG, LBP, HSV) and image-only evaluation |
| `03_textual_descriptors.ipynb` | Part 3: text descriptors (TF-IDF, e5, MiniLM, CLIP text), text-only and fusion evaluation    |

Each notebook ends with a final verdict / summary cell documenting its results and the choices carried into the next part.

## Results (offline evaluation, relevance = same `cat_main`, macro mAP)

| Setting                            | Result                                                                                      |
| ---------------------------------- | ------------------------------------------------------------------------------------------- |
| Image, leave-one-out               | dinov2_s 0.747, clip_b32 0.717, resnet50 0.715 (classical: hog 0.517, lbp 0.511, hsv 0.307) |
| Text-only, 592 deduplicated titles | tfidf_char 0.552, e5_small 0.537, tfidf_word 0.497, minilm_ml 0.468, clip_text 0.440        |
| Mode 2, text to image              | clip_ml_text 0.392 (clip_text en 0.372); fails on SKINCARE and WATCHES                      |
| Mode 3, fusion (protocol B)        | 0.774 at w=0.3 vs 0.740 image-only                                                          |

## Limits

- Titles are weak (about 5 words, German materials/colours, 50% shared with another item): text modes are noisy.
- Combined mode: TF-IDF only sees German titles, so queries must be German; a French query matched "rouge" (blush) instead of lipstick. Z-scores on sparse TF-IDF similarities are heavy-tailed.
- w=0.3 was tuned on the same queries it was evaluated on (one run, small gain: +0.034).
- Catalogue = images still downloadable (900 of 1,300+); items with broken URLs are excluded, which may bias the subset.
- WATCHES (25 items) gives noisy metrics.
- 900 items, brute-force search, no ANN index; CPU only.
- Combined scores are z-score fusions, not cosines.
