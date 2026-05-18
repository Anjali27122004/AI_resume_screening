
import os
import pandas as pd
import streamlit as st

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from utils import extract_resume_text

# Streamlit UI
st.title("AI Resume Screening System")

# Upload resumes
uploaded_files = st.file_uploader(
    "Upload Resumes",
    type=["pdf", "docx"],
    accept_multiple_files=True
)

# Read Job Description
with open("job_description.txt", "r", encoding="utf-8") as f:
    job_description = f.read()

st.subheader("Job Description")
st.write(job_description)

if uploaded_files:

    resume_texts = []
    file_names = []

    # Save uploaded resumes
    # Create resumes folder automatically
    os.makedirs("resumes", exist_ok=True)

    for uploaded_file in uploaded_files:

        file_path = os.path.join("resumes", uploaded_file.name)

        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        text = extract_resume_text(file_path)

        resume_texts.append(text)
        file_names.append(uploaded_file.name)

    # TF-IDF Vectorization
    documents = [job_description] + resume_texts

    tfidf = TfidfVectorizer(stop_words="english")

    tfidf_matrix = tfidf.fit_transform(documents)

    # Similarity Calculation
    similarity_scores = cosine_similarity(
        tfidf_matrix[0:1],
        tfidf_matrix[1:]
    )

    scores = similarity_scores[0]

    # Create DataFrame
    results = pd.DataFrame({
        "Resume": file_names,
        "Score": scores
    })

    # Sort Scores
    results = results.sort_values(
        by="Score",
        ascending=False
    )

    # Percentage
    results["Score"] = (results["Score"] * 100).round(2)

    st.subheader("Resume Ranking")
    st.dataframe(results)

    # Shortlist Candidates
    shortlisted = results[results["Score"] > 20]

    st.subheader("Shortlisted Candidates")
    st.dataframe(shortlisted)

    # Save CSV
    shortlisted.to_csv("shortlisted.csv", index=False)

    st.success("Shortlisted candidates saved successfully!")