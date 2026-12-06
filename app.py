import streamlit as st
import requests
from PIL import Image
import io
import ai_model

st.set_page_config(
    page_title="ПДД - Определение знака",
    page_icon="🚦",
    layout="centered"
)

# Custom styling matching Image 2
st.markdown("""
<style>
    .block-container {
        max-width: 650px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    [data-testid="stImageCaption"] {
        text-align: center;
        font-size: 15px;
        color: #d1d5db;
        margin-top: 6px;
    }
    div[data-testid="stNotification"] {
        background-color: #193b2d !important;
        border: 1px solid #23543d !important;
        color: #4ade80 !important;
        border-radius: 6px;
        padding: 0.75rem 1rem;
        font-weight: 500;
    }
    div[data-testid="stNotification"] svg {
        display: none !important;
    }
    .result-text {
        font-size: 16px;
        line-height: 1.8;
        color: #f3f4f6;
        margin-top: 14px;
    }
    .result-item {
        margin-bottom: 12px;
    }
</style>
""", unsafe_allow_html=True)

if "result" not in st.session_state:
    st.session_state.result = None
if "last_file_name" not in st.session_state:
    st.session_state.last_file_name = None

uploaded_file = st.file_uploader("", type=["jpg", "jpeg", "png"], label_visibility="collapsed")

if uploaded_file is not None:
    # Reset result if a new file is uploaded
    if st.session_state.last_file_name != uploaded_file.name:
        st.session_state.result = None
        st.session_state.last_file_name = uploaded_file.name

    # Display image
    img = Image.open(uploaded_file)
    st.image(img, caption="Загруженное фото", use_container_width=True)

    if st.button("Определить знак"):
        img_bytes = uploaded_file.getvalue()
        
        # Try calling FastAPI backend first
        backend_url = "http://127.0.0.1:8000/pdd/predict/"
        res_data = None
        try:
            files = {"file": (uploaded_file.name, img_bytes, uploaded_file.type or "image/jpeg")}
            response = requests.post(backend_url, files=files, timeout=5)
            if response.status_code == 200:
                res_data = response.json()
        except Exception:
            pass

        # Direct AI fallback if FastAPI server is not active
        if not res_data:
            res_data = ai_model.predict_sign_image(img_bytes, filename=uploaded_file.name)

        st.session_state.result = res_data

    if st.session_state.result:
        res = st.session_state.result
        st.success("Знак определён", icon=None)
        
        st.markdown(f"""
        <div class="result-text">
            <div class="result-item">Номер класса: {res.get('class_id')}</div>
            <div class="result-item">Название: {res.get('class_name')}</div>
            <div class="result-item">Категория: {res.get('category')}</div>
            <div class="result-item">Описание: {res.get('description')}</div>
        </div>
        """, unsafe_allow_html=True)
