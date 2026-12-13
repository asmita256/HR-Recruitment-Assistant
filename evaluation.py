import csv
import io
import re

import streamlit as st
from failure_handling import QuotaReachedError
from structured_report import parse_report


# These are fictional examples with manually prepared expected quotes.
# They are used to test evidence extraction, not hiring decisions.
TEST_CASES = [
    {
        "name": "Test 1 — Python and SQL",
        "job_description": (
            "The role requires Python programming and SQL experience."
        ),
        "resume_text": (
            "Fictional resume.\n"
            "Built Python automation scripts.\n"
            "Used SQL to create reports."
        ),
        "expected_quotes": [
            "Built Python automation scripts.",
            "Used SQL to create reports.",
        ],
    },
    {
        "name": "Test 2 — Python, no SQL statement",
        "job_description": (
            "The role requires Python programming and SQL experience."
        ),
        "resume_text": (
            "Fictional resume.\n"
            "Built Python applications.\n"
            "Created websites using HTML."
        ),
        "expected_quotes": [
            "Built Python applications.",
        ],
    },
    {
        "name": "Test 3 — project and teamwork",
        "job_description": (
            "The role requires project management and teamwork."
        ),
        "resume_text": (
            "Fictional resume.\n"
            "Managed a student software project.\n"
            "Worked with a team of four students."
        ),
        "expected_quotes": [
            "Managed a student software project.",
            "Worked with a team of four students.",
        ],
    },
]


def normalize_quote(quote):
    """Ignore capitalization and differences in whitespace."""
    return " ".join(quote.casefold().split())


def extract_job_evidence(answer):
    report = parse_report(answer)
    if not report.job_requirements:
        raise ValueError("No job requirements returned.")
    return [item.evidence for item in report.job_requirements if item.evidence.strip()]


def calculate_metrics(test_results):
    """
    Compare expected and predicted quote sets within each test case.
    Only successfully processed cases are included.
    """
    true_positives = 0
    false_positives = 0
    false_negatives = 0

    for result in test_results:
        if result["error"]:
            continue

        expected = {
            normalize_quote(quote)
            for quote in result["expected_quotes"]
            if quote.strip()
        }

        predicted = {
            normalize_quote(quote)
            for quote in result["predicted_quotes"]
            if quote.strip()
        }

        true_positives += len(expected & predicted)
        false_positives += len(predicted - expected)
        false_negatives += len(expected - predicted)

    precision_denominator = true_positives + false_positives
    recall_denominator = true_positives + false_negatives

    precision = (
        true_positives / precision_denominator
        if precision_denominator
        else None
    )

    recall = (
        true_positives / recall_denominator
        if recall_denominator
        else None
    )

    if precision is None or recall is None:
        f1 = None
    elif precision + recall == 0:
        f1 = 0.0
    else:
        f1 = 2 * precision * recall / (precision + recall)

    return {
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
    }


def format_metric(value):
    if value is None:
        return "N/A"

    return f"{value:.1%}"


def results_to_csv(results):
    """Create a downloadable CSV with one row per test case."""
    buffer = io.StringIO(newline="")

    writer = csv.writer(buffer)
    writer.writerow([
        "Test case",
        "Status",
        "Expected quotes",
        "AI returned quotes",
        "Error",
    ])

    for result in results:
        row = [
            result["name"],
            "Failed" if result["error"] else "Completed",
            " | ".join(result["expected_quotes"]),
            " | ".join(result["predicted_quotes"]),
            result["error"],
        ]

        # Prevent spreadsheet applications from executing
        # cells that begin with a formula character.
        safe_row = []

        for cell in row:
            cell = str(cell)

            if cell.lstrip().startswith(("=", "+", "-", "@")):
                cell = "'" + cell

            safe_row.append(cell)

        writer.writerow(safe_row)

    return buffer.getvalue()


def show_evaluation(analyze_function):
    st.divider()
    st.markdown(
        '<span id="evaluation-metrics"></span>',
        unsafe_allow_html=True,
    )
    st.header("Evaluation metrics")

    st.write(
        "Run the existing AI analysis on three fictional test cases "
        "and compare its evidence quotes with manually prepared "
        "expected quotes."
    )

    st.info(
        "Running evaluation makes three Gemini API calls. "
        "The results apply only to these small fictional test cases."
    )

    with st.expander("View the test cases and expected quotes"):
        for case in TEST_CASES:
            st.write(f"**{case['name']}**")
            st.write(f"**Job description:** {case['job_description']}")
            st.text(case["resume_text"])
            st.write("**Expected quotes:**")

            for quote in case["expected_quotes"]:
                st.write(f"- {quote}")

    if "evaluation_results" not in st.session_state:
        st.session_state.evaluation_results = []

    if st.button("Run AI evaluation", key="run_ai_evaluation"):
        results = []

        for case in TEST_CASES:
            result = {
                "name": case["name"],
                "expected_quotes": case["expected_quotes"],
                "predicted_quotes": [],
                "answer": "",
                "error": "",
            }
            
            stage = "Gemini API call"
            try:
                with st.spinner(f"Running {case['name']}..."):
                    answer = analyze_function(
                        case["resume_text"],
                        case["job_description"],
                        "",
                        case["name"],
                    )

                result["answer"] = answer
                stage = "Reading Gemini's response"
                result["predicted_quotes"] = extract_job_evidence(
                    answer
                )

            except Exception as error:
                if isinstance(error, QuotaReachedError):
                    result["error"] = str(error)
                else:
                    result["error"] = (
                        f"Failed during: {stage}. "
                        f"Error type: {type(error).__name__}."
                    )
            results.append(result)

        st.session_state.evaluation_results = results

    results = st.session_state.evaluation_results

    if not results:
        return

    successful = [
        result
        for result in results
        if not result["error"]
    ]

    failed = [
        result
        for result in results
        if result["error"]
    ]

    st.write(
        f"**Completed:** {len(successful)} of {len(results)} cases"
    )

    if failed:
        st.warning(
            f"{len(failed)} case(s) failed and are excluded from "
            "the metrics. Results from the remaining cases are partial."
        )

    if successful:
        metrics = calculate_metrics(successful)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Precision",
            format_metric(metrics["precision"]),
        )

        col2.metric(
            "Recall",
            format_metric(metrics["recall"]),
        )

        col3.metric(
            "F1 score",
            format_metric(metrics["f1"]),
        )

        st.write(
            f"**Correct quotes:** {metrics['true_positives']} | "
            f"**Extra quotes:** {metrics['false_positives']} | "
            f"**Missed quotes:** {metrics['false_negatives']}"
        )

    else:
        st.error(
            "No test cases completed successfully. "
            "Check your API connection and try again."
        )

    st.caption(
        "Quotes are compared exactly after ignoring capitalization "
        "and extra whitespace. A different but equally relevant quote "
        "can count as incorrect. These numbers do not measure hiring "
        "accuracy, fairness, or overall model reliability."
    )

    for result in results:
        with st.expander(result["name"]):
            if result["error"]:
                st.error(result["error"])
            else:
                st.success("Test case completed.")

            st.write("**Expected quotes:**")
            for quote in result["expected_quotes"]:
                st.write(f"- {quote}")

            st.write("**AI returned quotes:**")
            if result["predicted_quotes"]:
                for quote in result["predicted_quotes"]:
                    st.write(f"- {quote}")
            else:
                st.write("No quoted passages were returned.")

            if result["answer"]:
                with st.expander(
                    f"View full AI response — {result['name']}"
                ):
                    st.code(result["answer"], language="json")

    st.download_button(
        "Download evaluation results (CSV)",
        data=results_to_csv(results).encode("utf-8-sig"),
        file_name="evaluation_results.csv",
        mime="text/csv",
    )