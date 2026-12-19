"""AgriVision AI Streamlit application."""

from pathlib import Path

import pandas as pd
import streamlit as st

from agrivision.disease import predict_image, validate_image
from agrivision.explorer import cluster_rows, missing_summary, resampled_series
from agrivision.knowledge import extract_passages, retrieve
from agrivision.yield_model import evaluate_regressors, read_csv_bytes


st.set_page_config(page_title="AgriVision AI", page_icon="🌱", layout="wide")

stylesheet = Path(__file__).resolve().parent / "assets" / "styles.css"
if stylesheet.is_file():
    st.html(f"<style>{stylesheet.read_text(encoding='utf-8')}</style>")


def _csv_upload(key: str) -> pd.DataFrame | None:
    uploaded = st.file_uploader("Upload an agricultural CSV", type=["csv"], key=key)
    if not uploaded:
        return None
    try:
        frame = read_csv_bytes(uploaded.getvalue())
    except ValueError as exc:
        st.error(str(exc))
        return None
    st.caption(f"{uploaded.name} · {len(frame):,} rows × {len(frame.columns):,} columns")
    return frame


def _request_navigation(page: str) -> None:
    st.session_state["pending_navigation"] = page


def show_overview() -> None:
    st.markdown('<div class="dashboard-kicker">AGRICULTURE INTELLIGENCE · WORKSPACE</div>', unsafe_allow_html=True)
    st.title("Your farm, in sharper focus")
    st.markdown('<p class="dashboard-subtitle">Practical tools for crop data, plant health, and trusted agricultural knowledge.</p>', unsafe_allow_html=True)
    st.markdown(
        """
        <section class="app-hero">
          <div class="hero-copy">
            <p class="hero-eyebrow">Intelligent Crop Guardian</p>
            <p class="hero-title">Make every field observation count.</p>
            <p class="hero-description">Bring your own crop data and reference material. AgriVision helps you explore patterns and compare experimental models—without pretending a prediction is a diagnosis.</p>
            <div class="hero-pills"><span>CSV analysis</span><span>Image tools</span><span>Source-linked guidance</span></div>
          </div>
          <div class="hero-photo">
            <img src="https://images.unsplash.com/photo-1736825389145-d462246f0bb4?auto=format&fit=crop&w=1500&q=82" alt="Aerial view of a cultivated field" />
            <span class="hero-photo-tag">Built for real-world agriculture</span>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    stats = [
        ("🌱", "4 practical modules", "One connected workspace"),
        ("📊", "Bring your CSV", "Analyze your own records"),
        ("🧠", "Models are optional", "No trained weights bundled"),
        ("📚", "Sources stay visible", "Retrieve from your documents"),
    ]
    st.markdown('<div class="dashboard-stats">' + "".join(
        f'<div class="dashboard-stat"><div class="stat-icon">{icon}</div><div><p class="stat-value">{value}</p><p class="stat-label">{label}</p></div></div>'
        for icon, value, label in stats
    ) + '</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading"><div><div class="dashboard-kicker">EXPLORE</div><h2>Tools for your next decision</h2></div><p>Choose a tool to get started</p></div>', unsafe_allow_html=True)
    modules = [
        ("01", "CROP PERFORMANCE", "Crop Yield Prediction", "Benchmark a numeric yield target against a clear baseline.", "https://images.unsplash.com/photo-1759663379553-308fd9fab82b?auto=format&fit=crop&w=850&q=78", "Crop rows seen from above", "Crop Yield Prediction"),
        ("02", "FIELD DATA", "Agricultural Data Explorer", "Spot gaps, relationships, clusters, and seasonal patterns.", "https://images.unsplash.com/photo-1683038644090-ecdc935c27d6?auto=format&fit=crop&w=850&q=78", "Aerial crop field pattern", "Agricultural Data Explorer"),
        ("03", "PLANT HEALTH", "Leaf Disease Detection", "Validate a leaf photo and use a model you trained locally.", "https://images.unsplash.com/photo-1626606487572-bf117b3e5838?auto=format&fit=crop&w=850&q=78", "Sunlit green maize leaves", "Leaf Disease Detection"),
        ("04", "AGRICULTURAL KNOWLEDGE", "Knowledge Assistant", "Search trusted guides and see the exact source passage.", "https://images.unsplash.com/photo-1770892123242-c876a0a343f5?auto=format&fit=crop&w=850&q=78", "Farmer tending crops in a field", "Knowledge Assistant"),
    ]
    columns = st.columns(4, gap="medium")
    for column, (number, category, title, description, image_url, image_alt, page) in zip(columns, modules):
        with column:
            st.markdown(
                f'<article class="module-card"><div class="module-photo"><img src="{image_url}" alt="{image_alt}" loading="lazy"/><span class="module-number">TOOL {number}</span></div><div class="module-body"><p class="module-category">{category}</p><p class="module-title">{title}</p><p class="module-description">{description}</p></div></article>',
                unsafe_allow_html=True,
            )
            st.button("Open tool  →", key=f"open-{number}", use_container_width=True, on_click=_request_navigation, args=(page,))
    st.markdown('<p class="photo-credit">Field photography: <a href="https://unsplash.com/photos/an-aerial-view-of-a-field-of-crops-under-a-cloudy-sky-f6mUr1kkQPo" target="_blank">Unsplash</a> · <a href="https://unsplash.com/photos/aerial-view-of-agricultural-fields-with-harvested-crops-lhKMILOsHtQ" target="_blank">crop rows</a> · <a href="https://unsplash.com/photos/green-leaf-plant-during-daytime-_hFRdu4m04o" target="_blank">maize leaves</a> · <a href="https://unsplash.com/photos/farmer-tending-crops-under-an-umbrella-in-a-field-CNmwdjO06oo" target="_blank">farmer at work</a></p>', unsafe_allow_html=True)
    st.warning("Agricultural model outputs are experimental decision support. They are not guaranteed diagnoses or treatment recommendations.")
    st.info("No datasets or trained model weights are bundled. The crop and image tools explain what they need when files are missing.")

def show_yield() -> None:
    st.title("🌾 Crop Yield Prediction")
    st.write("Compare regression models on your uploaded table. The selected target is removed from the feature matrix; choose additional columns to exclude if they leak outcome information or act as identifiers.")
    frame = _csv_upload("yield_csv")
    if frame is None:
        st.info("Upload a CSV to begin. Use one observation per row and include a numeric yield target, such as `yield_tonnes_per_hectare`.")
        return
    st.dataframe(frame.head(20), use_container_width=True)
    numeric_targets = [c for c in frame.columns if pd.api.types.is_numeric_dtype(frame[c])]
    if not numeric_targets:
        st.error("No numeric columns are available as a regression target.")
        return
    target = st.selectbox("Yield target", numeric_targets)
    excluded = st.multiselect("Exclude feature columns (IDs, post-harvest values, or leakage risks)", [c for c in frame.columns if c != target])
    test_percent = st.slider("Held-out test fraction", 10, 50, 20, 5)
    usable_rows = int(pd.to_numeric(frame[target], errors="coerce").notna().sum())
    feature_count = sum(column != target and column not in excluded for column in frame.columns)
    st.caption(f"Ready to train with {usable_rows:,} rows with numeric target values and {feature_count:,} feature columns.")
    if usable_rows >= 100_000:
        st.info("This is a large dataset. Model training can take a few minutes; keep this page open. Progress will appear here.")
    if st.button("Train and compare", type="primary"):
        with st.status("Preparing the train/test split…", expanded=True) as training_status:
            def report_progress(model_name: str, phase: str) -> None:
                if phase == "starting":
                    training_status.update(label=f"Training {model_name}…", state="running")
                else:
                    training_status.update(label=f"Finished {model_name}; preparing the next model…", state="running")

            try:
                metrics, predictions = evaluate_regressors(
                    frame,
                    target,
                    excluded,
                    test_percent / 100,
                    progress_callback=report_progress,
                )
            except Exception as exc:
                training_status.update(label="Model training stopped", state="error", expanded=True)
                st.error(f"The models could not be compared: {exc}")
                with st.expander("Technical details"):
                    st.exception(exc)
                return
            training_status.update(label="Model comparison complete", state="complete", expanded=False)
        st.success(f"Compared {len(metrics)} models on the same held-out test split. No metrics are stored between runs.")
        st.dataframe(metrics.style.format({"MAE": "{:.4f}", "RMSE": "{:.4f}", "R²": "{:.4f}"}), use_container_width=True)
        st.caption("Metrics describe only this uploaded dataset and split; they are not evidence of field performance. XGBoost appears only when its optional dependency is installed.")
        chart = predictions.set_index("actual")
        st.line_chart(chart, y=[column for column in chart.columns if column != "actual"])
        st.dataframe(predictions.head(30), use_container_width=True)


def show_explorer() -> None:
    st.title("🔎 Agricultural Data Explorer")
    st.write("Inspect the uploaded table before modeling. Clusters and aggregated trends are exploratory summaries.")
    frame = _csv_upload("explorer_csv")
    if frame is None:
        st.info("Upload a CSV to inspect its schema, missingness, numeric distributions, correlations, clusters, or time series.")
        return
    st.subheader("Schema and missing values")
    st.write(frame.dtypes.astype(str).rename("dtype").to_frame().join(missing_summary(frame)))
    st.dataframe(frame.describe(include="all").transpose(), use_container_width=True)
    st.bar_chart(missing_summary(frame)["missing"])
    numeric = frame.select_dtypes(include="number").columns.tolist()
    if numeric:
        st.subheader("Numeric patterns")
        selected = st.multiselect("Columns to chart", numeric, default=numeric[: min(4, len(numeric))], key="explorer_charts")
        if selected:
            st.line_chart(frame[selected].reset_index(drop=True))
        if len(numeric) >= 2:
            st.markdown("**Correlation matrix**")
            correlation = frame[numeric].corr(numeric_only=True)
            st.dataframe(correlation.style.format("{:.2f}").background_gradient(cmap="RdYlBu_r", vmin=-1, vmax=1), use_container_width=True)
        cluster_columns = st.multiselect("Numeric columns for exploratory K-Means", numeric, key="cluster_columns")
        if len(cluster_columns) >= 2:
            cluster_count = st.slider("Number of clusters", 2, min(10, max(2, len(frame))), min(3, max(2, len(frame))), key="cluster_count")
            if st.button("Cluster rows"):
                try:
                    clustered = frame.copy()
                    clustered["cluster"] = cluster_rows(frame, cluster_columns, cluster_count)
                    st.dataframe(clustered.head(100), use_container_width=True)
                    st.bar_chart(clustered["cluster"].value_counts().sort_index())
                    st.caption("K-Means labels are unsupervised groupings, not agronomic categories or recommendations.")
                except ValueError as exc:
                    st.error(str(exc))
    else:
        st.info("No numeric columns found; numeric charts and clustering are unavailable.")

    st.subheader("Time-series aggregation (optional)")
    date_column = st.selectbox("Date column", ["(skip)"] + list(frame.columns))
    if date_column != "(skip)" and numeric:
        value_column = st.selectbox("Numeric value", numeric)
        frequency = st.selectbox("Frequency", ["ME", "QE", "YE"], format_func={"ME": "Monthly", "QE": "Quarterly", "YE": "Yearly"}.get)
        try:
            series = resampled_series(frame, date_column, value_column, frequency)
            st.line_chart(series)
        except ValueError as exc:
            st.info(str(exc))


def show_disease() -> None:
    st.title("🍃 Leaf Disease Detection")
    st.warning("A model output is an experimental image-classification result, not a confirmed diagnosis. Confirm concerns with a qualified local agricultural expert.")
    checkpoint = st.text_input("Local model checkpoint", value="models/disease_resnet18.pt", help="Checkpoint created by scripts/train_disease.py; model weights are not bundled.")
    image_file = st.file_uploader("Upload a leaf image", type=["jpg", "jpeg", "png", "webp"], key="leaf_image")
    if image_file is None:
        st.info("No image uploaded. Train a model before using inference. The documented training layout is `data/leaf_disease/{train,val,test}/<class-name>/image.jpg`.")
        return
    try:
        image = validate_image(image_file.getvalue())
    except ValueError as exc:
        st.error(str(exc))
        return
    st.image(image, caption=image_file.name, width=380)
    if not Path(checkpoint).is_file():
        st.info(f"No trained model exists at `{checkpoint}`. Obtain and license a labeled dataset, split it into train/validation/test folders, install the optional vision dependencies, then run the documented training command. No prediction has been made.")
        return
    if st.button("Run experimental classification", type="primary"):
        try:
            scores = predict_image(image_file.getvalue(), checkpoint)
        except (ImportError, FileNotFoundError, ValueError, RuntimeError, OSError) as exc:
            st.error(f"Could not run inference: {exc}")
            return
        st.subheader("Model scores (not a diagnosis)")
        st.dataframe(pd.DataFrame(scores, columns=["class", "model_score"]).style.format({"model_score": "{:.1%}"}), use_container_width=True)
        st.caption("Scores are model outputs for this image and may be unreliable on other crops, field conditions, or cameras.")


def show_knowledge() -> None:
    st.title("📚 Agricultural Knowledge Assistant")
    st.write("Upload reference documents, ask a question, and inspect matching passages with file and page references. This assistant retrieves and quotes source text; it does not generate unsupported advice.")
    docs = st.file_uploader("Agricultural reference files", type=["txt", "md", "pdf"], accept_multiple_files=True, key="knowledge_docs")
    question = st.text_input("Question", placeholder="What does the uploaded guide say about soil sampling?")
    if not docs:
        st.info("No reference documents loaded. Add trusted extension-service, government, or research publications. Source suggestions are listed in docs/DATASETS_AND_SOURCES.md.")
        return
    if not question.strip():
        st.info(f"{len(docs)} document(s) ready. Enter a question to retrieve relevant passages.")
        return
    try:
        passages = extract_passages([(doc.name, doc.getvalue()) for doc in docs])
        matches = retrieve(question, passages)
    except (ValueError, OSError) as exc:
        st.error(str(exc))
        return
    if not matches:
        st.info("I could not find a relevant passage in the uploaded documents. Try a different question or add a suitable source. No answer was inferred.")
        return
    st.markdown("### Retrieved evidence")
    st.caption("Relevance is a TF-IDF similarity score, not factual confidence. Review each passage in its original publication.")
    for passage, score in matches:
        page = f" · p. {passage.page}" if passage.page else ""
        with st.expander(f"{passage.source}{page} · similarity {score:.2f}", expanded=True):
            st.write(passage.text)


PAGES = {
    "Overview": show_overview,
    "Crop Yield Prediction": show_yield,
    "Agricultural Data Explorer": show_explorer,
    "Leaf Disease Detection": show_disease,
    "Knowledge Assistant": show_knowledge,
}

if "pending_navigation" in st.session_state:
    st.session_state["selected_page"] = st.session_state.pop("pending_navigation")

with st.sidebar:
    st.markdown('<div class="brand-mark">🌱</div>', unsafe_allow_html=True)
    st.title("AgriVision AI")
    st.caption("INTELLIGENT CROP GUARDIAN")
    st.divider()
    st.markdown('<div class="sidebar-label">YOUR WORKSPACE</div>', unsafe_allow_html=True)
    selected_page = st.radio("Module", list(PAGES), label_visibility="collapsed", key="selected_page")
    st.divider()
    st.markdown('<div class="sidebar-status"><span class="status-dot"></span><span>Ready for your data</span></div>', unsafe_allow_html=True)
    st.caption("Experimental tools for learning and exploration. Confirm important decisions with trusted local expertise.")

PAGES[selected_page]()








