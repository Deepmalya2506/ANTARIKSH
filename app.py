import streamlit as st
import requests
from PIL import Image
from io import BytesIO
from pathlib import Path

import streamlit.components.v1 as components

# =========================
# CONFIG
# =========================
BACKEND_URL = "http://127.0.0.1:8000"
RAW_DATA_DIR = Path("data/raw_data")  # where indexed images live locally

st.set_page_config(
    page_title="Antariksh — Galaxy Intelligence Observatory",
    page_icon="🌌",
    layout="wide"
)

# =========================
# STYLES
# =========================
st.markdown("""
<style>
body {
    background-color: #05070f;
}
.hero {
    padding: 3rem 2rem;
    border-radius: 18px;
    background: linear-gradient(135deg, #0a1020, #02030a);
    box-shadow: 0 0 40px rgba(0,0,0,0.6);
}
.hero h1 {
    font-size: 3.2rem;
}
.card {
    background: #0b1020;
    padding: 1rem;
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.05);
}
</style>
""", unsafe_allow_html=True)

# =========================
# HERO / LANDING
# =========================
st.markdown("""
<div class="hero">
    <h1>🌌 Antariksh — Galaxy Intelligence Observatory</h1>
    <h4>Upload a galaxy. Let the universe answer back.</h4>
    <p>AI-powered content-based retrieval, morphology intelligence, and celestial analytics.</p>
</div>
""", unsafe_allow_html=True)

st.write("")
st.write("")

def render_aladin_sky(points, center=None, height=520):
    if not points:
        return

    if center is None:
        ra_mean = sum(p["ra"] for p in points) / len(points)
        dec_mean = sum(p["dec"] for p in points) / len(points)
    else:
        ra_mean, dec_mean = center

    markers_js = "\n".join([
        f"""
        cat.addSources([A.source({p['ra']}, {p['dec']}, {{
            popupTitle: "{p['label']}",
            color: "#00d4ff"
        }})]);
        """ for p in points
    ])

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8"/>
        <script src="https://aladin.u-strasbg.fr/AladinLite/api/v2/latest/aladin.min.js"></script>
    </head>
    <body style="margin:0; background:black;">
        <div id="aladin-lite-div" style="width:100%; height:{height}px;"></div>

        <script>
            setTimeout(function() {{
                let aladin = A.aladin('#aladin-lite-div', {{
                    survey: "P/DSS2/color",
                    fov: 20,
                    target: "{ra_mean} {dec_mean}",
                    projection: "AIT",
                    showReticle: false,
                    showZoomControl: true,
                    showFullscreenControl: true
                }});

                let cat = A.catalog({{
                    name: 'Antariksh Galaxies',
                    shape: 'circle',
                    color: '#00d4ff',
                    sourceSize: 12
                }});

                aladin.addCatalog(cat);

                {markers_js}

            }}, 500);
        </script>
    </body>
    </html>
    """

    components.html(html_code, height=height + 30)


# =========================
# CONTROLS
# =========================
left, right = st.columns([1.3, 1])

with left:
    uploaded_file = st.file_uploader(
        "Upload a galaxy image",
        type=["jpg", "jpeg", "png", "webp"]
    )

with right:
    k = st.slider("Number of similar galaxies (k)", 3, 30, 10)

st.write("")

# =========================
# SEARCH PIPELINE
# =========================
if uploaded_file is not None:

    st.subheader("🔭 Query Galaxy")

    q1, q2 = st.columns([1, 1.3])

    with q1:
        query_img = Image.open(uploaded_file)
        st.image(query_img, use_container_width=True)

    with q2:
        st.markdown("""
        <div class="card">
            <h3>🧬 Observational Record</h3>
            <ul>
                <li>Source: User upload</li>
                <li>Instrument: Vision Transformer (ViT)</li>
                <li>Embedding: 768-D latent space</li>
                <li>Search: FAISS IVF Inner-Product</li>
            </ul>
            <p style="opacity:0.7">
            This galaxy is projected into a learned morphological manifold and compared against 14,000 archived systems.
            </p>
        </div>
        """, unsafe_allow_html=True)


    with st.spinner("Scanning the cosmos..."):
        response = requests.post(
            f"{BACKEND_URL}/search?k={k}",  
            files={"file": uploaded_file.getvalue()}
        )

    if response.status_code != 200:
        st.error("Backend error. Check FastAPI logs.")
        st.stop()

    data = response.json()
    results = data["results"]
    neighborhood = data["neighborhood"]
    
    # =========================
    # BUILD SKY POINTS FOR ALADIN
    # =========================
    sky_points = []

    for g in results:
        if g["profile"] and g["cataloged"]:
            sky_points.append({
                "ra": g["profile"]["ra"],
                "dec": g["profile"]["dec"],
                "label": f"{g['filename']} | {g['profile']['gz2_class']}"
            })


    # =========================
    # NEIGHBORHOOD INTELLIGENCE
    # =========================
    st.subheader("🌠 Neighborhood Intelligence")

    n1, n2, n3, n4 = st.columns(4)
    n1.metric("Mean spiral", f"{neighborhood.get('mean_spiral',0):.2f}")
    n2.metric("Mean bar", f"{neighborhood.get('mean_bar',0):.2f}")
    n3.metric("Bar fraction", f"{neighborhood.get('bar_fraction',0):.2f}")
    n4.metric("Smoothness", f"{neighborhood.get('mean_smooth',0):.2f}")

    st.write("")

    # =========================
    # RESULTS GRID
    # =========================
    st.subheader("🌀 Similar Galaxies")

    cols = st.columns(5)

    for idx, g in enumerate(results):
        with cols[idx % 5]:

            img_path = RAW_DATA_DIR / g["filename"]

            st.markdown('<div class="card">', unsafe_allow_html=True)

            if img_path.exists():
                st.image(str(img_path), use_container_width=True)
            else:
                st.warning("Image not found locally")

            st.markdown(f"### {g['filename']}")
            st.caption(f"Similarity score: {g['similarity']:.4f}")

            if g["profile"]:
                p = g["profile"]

                st.markdown(f"**Morphology:** `{p['gz2_class']}`")
                st.caption(f"📍 RA {p['ra']:.2f}°   |   DEC {p['dec']:.2f}°")

                if "p_spiral" in p:
                    st.progress(min(1.0, float(p["p_spiral"])))
                    st.caption("Spiral confidence")

                if "p_bar" in p:
                    st.progress(min(1.0, float(p["p_bar"])))
                    st.caption("Bar confidence")


            st.markdown('</div>', unsafe_allow_html=True)

    # =========================
    # 🌍 SKY OBSERVATORY (ALADIN)
    # =========================
    st.write("")
    st.markdown("""
            <div class="card">
            <h2>🌍 Sky Observatory — ICRS Projection</h2>
            <p>Physical sky positions of the retrieved galaxies</p>
            </div>
            """, unsafe_allow_html=True)

    if len(sky_points) > 0:
        # render_aladin_sky(sky_points, height=520)
        render_aladin_sky([{"ra": 180, "dec": 0, "label": "Test"}])
    else:
        st.info("No celestial coordinates available for these galaxies.")


    # =========================
    # RAW INSIGHT BLOCK (OPTIONAL)
    # =========================

    with st.expander("🔬 Raw scientific output"):
        st.json(data)


