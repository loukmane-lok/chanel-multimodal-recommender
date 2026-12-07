import io
import streamlit as st
import core

st.set_page_config(page_title="Chanel multimodal recommender", layout="wide")
st.title("Chanel multimodal recommender")
R = core.load_all()
meta = R["meta"]


def show(idx, sc):
    for r in range(0, len(idx), 5):
        cols = st.columns(5)
        for c, i, s in zip(cols, idx[r:r + 5], sc[r:r + 5]):
            row = meta.iloc[i]
            with c:
                st.image(str(row.img_path), use_container_width=True)
                st.markdown(f"**{row.title.replace('<br>', '')}**")
                st.caption(f"{row.category2_code} · {row.price:.0f} € · score {s:.3f}")


def upload(key):
    up = st.file_uploader("Image", type=["jpg", "jpeg", "png", "webp"], key=key)
    if up is None:
        return None
    data = up.getvalue()
    st.image(data, width=200)
    return io.BytesIO(data)


t1, t2, t3 = st.tabs(["Image", "Text", "Combined"])

with t1:
    img = upload("u1")
    if img:
        show(*core.search_image(img))

with t2:
    q = st.text_input("Query", key="q2")
    if q.strip():
        show(*core.search_text(q))

with t3:
    img = upload("u3")
    q = st.text_input("Text (German works best)", key="q3")
    w = st.slider("Text weight w", 0.0, 1.0, 0.3, 0.05)
    if img:
        show(*core.search_combined(img, q, w))