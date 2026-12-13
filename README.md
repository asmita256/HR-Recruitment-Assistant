# HR Recruitment Assistant

An AI-assisted recruitment prototype built with Python, Streamlit
and the Gemini API.

The application reads a job description and resume PDFs, retrieves
relevant passages from an optional company policy, and presents
resume evidence for a human reviewer.

## Features

- Upload and analyze multiple text-based resume PDFs.
- Retrieve company policy passages using keyword matching.
- Generate structured assessments using the Gemini API.
- Check whether evidence quotes appear in the extracted resume text.
- Allow a human reviewer to assess evidence and save review notes.
- Export a batch report as CSV.
- Evaluate evidence extraction using fictional test cases.
- Handle selected API errors and temporary failures.

## Human oversight and limitations

This is an educational prototype. AI-generated responses can be
incorrect or incomplete. A quote appearing in a resume does not
prove that it is relevant or factually true. A human must review
the original documents and make decisions.

The evaluation uses a small fictional dataset and does not establish
real-world hiring accuracy or fairness. Policy retrieval uses keyword
matching and may miss relevant passages.

The application follows a fixed multi-step workflow. It is not
configured as a production service and should not be used with real
candidate data without appropriate security and privacy controls.

## Run locally

1. Install Python.
2. Install the required packages:

   ```bash
   pip install -r requirements.txt