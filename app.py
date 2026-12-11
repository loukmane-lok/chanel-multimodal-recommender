import io
import base64
import html
import streamlit as st
import core
from utils import load_rgb

st.set_page_config(page_title="Chanel · Multimodal Recommender", page_icon="◼", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&family=Jost:wght@300;400;500&display=swap');
:root{--ink:#111;--paper:#fbfaf8;--beige:#efe9e1;--sand:#d9cfc2;--gray:#8a8680;--line:#e4ded5;}
html,body,.stApp{background:var(--paper);color:var(--ink);font-family:'Jost',sans-serif;font-weight:300;}
#MainMenu,footer{visibility:hidden;}
.block-container{max-width:1280px;padding-top:2.2rem;padding-bottom:4rem;}
h1,h2,h3{font-family:'Cormorant Garamond',serif;font-weight:500;color:var(--ink);letter-spacing:.01em;}

/* header */
.brand{text-align:center;margin:.5rem 0 2rem;}
.brand .mark{font-family:'Cormorant Garamond',serif;font-size:2.4rem;letter-spacing:.55em;font-weight:500;padding-left:.55em;}
.brand .sub{font-size:.72rem;letter-spacing:.38em;text-transform:uppercase;color:var(--gray);margin-top:.4rem;padding-left:.38em;}
.brand .rule{width:48px;height:1px;background:var(--ink);margin:1.1rem auto 0;}

/* tabs */
div[data-baseweb="tab-list"]{justify-content:center;gap:2.5rem;border-bottom:1px solid var(--line);}
button[data-baseweb="tab"]{background:transparent;padding:.9rem .2rem;}
button[data-baseweb="tab"] p{font-size:.78rem;letter-spacing:.28em;text-transform:uppercase;color:var(--gray);font-weight:400;}
button[data-baseweb="tab"][aria-selected="true"] p{color:var(--ink);}
div[data-baseweb="tab-highlight"]{background:var(--ink);height:1px;}
div[data-baseweb="tab-border"]{display:none;}

/* section labels */
.step{font-size:.7rem;letter-spacing:.3em;text-transform:uppercase;color:var(--gray);margin:1.6rem 0 .5rem;}
.step b{color:var(--ink);font-weight:500;margin-right:.6rem;}
.lead{font-family:'Cormorant Garamond',serif;font-size:1.5rem;margin:1.8rem 0 .2rem;}
.hint{font-size:.85rem;color:var(--gray);margin-bottom:.6rem;}

/* uploader */
[data-testid="stFileUploaderDropzone"]{background:var(--beige);border:1px dashed var(--sand);border-radius:2px;padding:2rem 1rem;transition:all .25s;}
[data-testid="stFileUploaderDropzone"]:hover{border-color:var(--ink);background:#e9e2d8;}
[data-testid="stFileUploaderDropzone"] button{background:var(--ink);color:#fff;border:0;border-radius:0;letter-spacing:.2em;text-transform:uppercase;font-size:.68rem;padding:.55rem 1.1rem;}
[data-testid="stFileUploaderDropzone"] button:hover{background:#333;color:#fff;}
[data-testid="stFileUploaderFile"]{display:none;}

/* text input */
[data-testid="stTextInput"] input{background:#fff;border:0;border-bottom:1px solid var(--ink);border-radius:0;padding:.8rem .2rem;font-size:1rem;font-family:'Jost',sans-serif;}
[data-testid="stTextInput"] input:focus{box-shadow:none;border-bottom:2px solid var(--ink);}
[data-testid="stTextInput"] div[data-baseweb="input"]{background:transparent;border:0;}

/* slider */
[data-testid="stSlider"] [role="slider"]{background:var(--ink);border-color:var(--ink);}

/* preview + empty states */
.preview{border:1px solid var(--line);background:#fff;padding:.6rem;}
.preview img{width:100%;max-height:260px;object-fit:contain;display:block;}
.preview .cap{font-size:.65rem;letter-spacing:.25em;text-transform:uppercase;color:var(--gray);text-align:center;padding:.6rem 0 .1rem;}
.empty{border:1px solid var(--line);background:#fff;text-align:center;padding:3.5rem 1rem;margin-top:1.5rem;}
.empty .t{font-family:'Cormorant Garamond',serif;font-size:1.6rem;}
.empty .s{font-size:.85rem;color:var(--gray);margin-top:.5rem;}
.slot{border:1px dashed var(--sand);color:var(--gray);font-size:.75rem;letter-spacing:.2em;text-transform:uppercase;text-align:center;padding:4rem 1rem;}

/* results */
.res-head{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid var(--ink);padding-bottom:.7rem;margin:2.2rem 0 1.4rem;}
.res-head .t{font-family:'Cormorant Garamond',serif;font-size:1.7rem;}
.res-head .m{font-size:.7rem;letter-spacing:.25em;text-transform:uppercase;color:var(--gray);}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:1.6rem 1.2rem;}
.card{background:transparent;transition:transform .3s;}
.card:hover{transform:translateY(-3px);}
.imgwrap{position:relative;aspect-ratio:4/5;background:var(--beige);overflow:hidden;}
.imgwrap img{width:100%;height:100%;object-fit:contain;mix-blend-mode:multiply;transition:transform .5s;}
.card:hover .imgwrap img{transform:scale(1.04);}
.rank{position:absolute;top:.6rem;left:.7rem;font-size:.65rem;letter-spacing:.2em;color:var(--gray);}
.meta{padding:.8rem .1rem 0;}
.cat{font-size:.62rem;letter-spacing:.28em;text-transform:uppercase;color:var(--gray);}
.ttl{font-size:.88rem;line-height:1.35;margin:.35rem 0 .6rem;min-height:2.4em;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-weight:400;}
.row{display:flex;justify-content:space-between;align-items:baseline;border-top:1px solid var(--line);padding-top:.5rem;}
.price{font-size:.95rem;font-weight:500;}
.score{font-size:.65rem;letter-spacing:.15em;color:var(--gray);text-transform:uppercase;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

st.markdown(
    '<div class="brand"><div class="mark">CHANEL</div>'
    '<div class="sub">Multimodal Recommender</div><div class="rule"></div></div>',
    unsafe_allow_html=True,
)

R = core.load_all()
meta = R["meta"]


@st.cache_data(show_spinner=False)
def thumb_uri(path):
    im = load_rgb(path)
    im.thumbnail((480, 480))
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def step(n, label):
    st.markdown(f'<div class="step"><b>{n}</b>{label}</div>', unsafe_allow_html=True)


def empty(title, sub):
    st.markdown(f'<div class="empty"><div class="t">{title}</div><div class="s">{sub}</div></div>',
                unsafe_allow_html=True)


def show(idx, sc, mode):
    cards = []
    for rank, (i, s) in enumerate(zip(idx, sc), 1):
        row = meta.iloc[i]
        title = html.escape(row.title.replace("<br>", "").strip())
        cards.append(
            f'<div class="card"><div class="imgwrap"><img src="{thumb_uri(str(row.img_path))}" alt="{title}">'
            f'<span class="rank">{rank:02d}</span></div>'
            f'<div class="meta"><div class="cat">{html.escape(str(row.category2_code))}</div>'
            f'<div class="ttl" title="{title}">{title}</div>'
            f'<div class="row"><span class="price">{row.price:.0f} €</span>'
            f'<span class="score">score {s:.3f}</span></div></div></div>'
        )
    st.markdown(
        f'<div class="res-head"><span class="t">Recommendations</span>'
        f'<span class="m">{mode} · top {len(idx)}</span></div>'
        f'<div class="grid">{"".join(cards)}</div>',
        unsafe_allow_html=True,
    )


from contextlib import nullcontext


def upload(key, side=False):
    up = st.file_uploader("Image", type=["jpg", "jpeg", "png", "webp"], key=key,
                          label_visibility="collapsed")
    data = up.getvalue() if up is not None else None
    box = st.columns([1, 1])[1] if side else nullcontext()
    if data is None:
        if side:
            with box:
                st.markdown('<div class="slot">Preview</div>', unsafe_allow_html=True)
        return None
    b64 = base64.b64encode(data).decode()
    with box:
        st.markdown(
            f'<div class="preview"><img src="data:image/*;base64,{b64}">'
            f'<div class="cap">{html.escape(up.name)}</div></div>',
            unsafe_allow_html=True,
        )
    return io.BytesIO(data)

def run(fn, *args):
    try:
        with st.spinner("Searching the collection…"):
            return fn(*args)
    except Exception as e:
        st.error(f"Search failed: {e}")
        return None


t1, t2, t3 = st.tabs(["By image", "By text", "Image + text"])

with t1:
    st.markdown('<div class="lead">Find pieces that look alike</div>'
                '<div class="hint">Drop a product photo to discover visually similar items.</div>',
                unsafe_allow_html=True)
    img = upload("u1", side=True)
    if img:
        res = run(core.search_image, img)
        if res:
            show(*res, "Visual similarity")
    else:
        empty("Upload an image to begin", "JPG, PNG or WEBP. Drag and drop or browse.")

with t2:
    st.markdown('<div class="lead">Describe what you are looking for</div>'
                '<div class="hint">Type a description and press Enter.</div>',
                unsafe_allow_html=True)
    q = st.text_input("Query", key="q2", label_visibility="collapsed",
                      placeholder='e.g. "schwarze Handtasche", "perfume"')
    if q.strip():
        res = run(core.search_text, q)
        if res:
            show(*res, "Text to image")
    else:
        empty("Start with a few words", "Try a product type, a colour or a material.")

with t3:
    st.markdown('<div class="lead">Combine a photo with words</div>'
                '<div class="hint">The image sets the look, the text refines it.</div>',
                unsafe_allow_html=True)
    left, right = st.columns([1, 1], gap="large")
    with left:
        step("1", "Image")
        img = upload("u3")
    with right:
        step("2", "Text (optional)")
        q = st.text_input("Text", key="q3", label_visibility="collapsed",
                          placeholder="e.g. Lippenstift (German works best)")
        step("3", "Text weight")
        w = st.slider("Text weight w", 0.0, 1.0, 0.3, 0.05, label_visibility="collapsed")
        st.caption(f"Image {1 - w:.0%} · Text {w:.0%}")
    if img:
        if not q.strip():
            st.caption("No text entered: results rely on the image only.")
        res = run(core.search_combined, img, q, w)
        if res:
            show(*res, f"Image + text · w={w:.2f}")
    else:
        empty("Add an image to begin", "Then optionally refine with a few words.")