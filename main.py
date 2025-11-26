import nest_asyncio
nest_asyncio.apply()

import streamlit as st
from llama_cloud_services import LlamaParse

# --- CONFIGURATION ---
API_KEY = ""

# Initialize parser with advanced options
parser = LlamaParse(
    api_key=API_KEY,
    max_pages=25,
    parse_mode="parse_page_with_agent",
    model="openai-gpt-4-1-mini",
    high_res_ocr=True,
    adaptive_long_table=True,
    outlined_table_extraction=True,
    output_tables_as_HTML=True,
    precise_bounding_box=True,
)

# --- STREAMLIT UI ---
st.title("📑 PDF Parser with Llama Cloud")

uploaded_file = st.file_uploader("Upload a PDF document", type=["pdf"])

if uploaded_file is not None:
    temp_path = "temp.pdf"
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.read())

    st.info("Parsing document... please wait ⏳")

    try:
        # Parse synchronously (nest_asyncio allows this inside Streamlit)
        result = parser.parse(temp_path)

        # --- Text output ---
        st.subheader("Extracted Text")
        text_docs = result.get_text_documents(split_by_page=False)
        for doc in text_docs:
            st.text(doc.text[:1000])  # show first 1000 chars

        # --- Markdown output ---
        st.subheader("Markdown Output")
        md_docs = result.get_markdown_documents(split_by_page=True)
        for i, doc in enumerate(md_docs, start=1):
            st.markdown(f"### Page {i}")
            st.markdown(doc.text)

        # --- Structured data ---
        st.subheader("Structured Data (JSON-like)")
        for page in result.pages:
            if hasattr(page, "structuredData") and page.structuredData:
                st.json(page.structuredData)

        # --- Images ---
        st.subheader("Extracted Images")
        image_docs = result.get_image_documents(
            include_screenshot_images=True,
            include_object_images=False,
            image_download_dir="./images"
        )
        if image_docs:
            for img in image_docs:
                st.image(img.image_bytes)

    except Exception as e:
        st.error(f"⚠️ Parsing failed: {e}")