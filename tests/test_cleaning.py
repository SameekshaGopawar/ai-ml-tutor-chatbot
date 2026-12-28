"""Unit tests for text preprocessing, section extraction, and slugification."""

import pytest
from preprocess_data import clean_text, extract_sections, slugify, MIN_CHUNK_LENGTH


def test_clean_text_strips_junk_sections():
    raw_text = (
        "Neural networks are computational systems.\n\n"
        "== Applications ==\n"
        "They are used in speech and vision.\n\n"
        "== See also ==\n"
        "* Deep learning\n"
        "* Artificial intelligence\n\n"
        "== References ==\n"
        "1. Smith et al."
    )
    cleaned = clean_text(raw_text)
    assert "Neural networks are computational systems." in cleaned
    assert "Applications" in cleaned
    assert "See also" not in cleaned
    assert "References" not in cleaned


def test_clean_text_collapses_whitespace():
    raw_text = "== Overview ==\n\n\n\nNeural networks process data.\n\n\n\nDone."
    cleaned = clean_text(raw_text)
    assert "\n\n\n" not in cleaned
    assert "Overview" in cleaned
    assert "Neural networks process data." in cleaned


def test_extract_sections_single_section_fallback():
    raw_text = "This is an overview section with more than one hundred characters of explanatory text so that it satisfies the minimum length requirement."
    sections = extract_sections(raw_text)
    assert len(sections) == 1
    assert sections[0][0] == "Overview"
    assert "minimum length" in sections[0][1]


def test_extract_sections_parses_headings():
    section_body = "This is a detailed explanation of the architecture with enough characters to pass the minimum chunk threshold of one hundred characters."
    raw_text = (
        f"{section_body}\n\n"
        f"== Architecture ==\n"
        f"{section_body}\n\n"
        f"== Applications ==\n"
        f"{section_body}"
    )
    sections = extract_sections(raw_text)
    section_titles = [title for title, _ in sections]
    assert "Overview" in section_titles
    assert "Architecture" in section_titles
    assert "Applications" in section_titles


def test_slugify_topic_names():
    assert slugify("Machine learning") == "machine_learning"
    assert slugify("Convolutional Neural Network") == "convolutional_neural_network"
    assert slugify("K-Means Clustering") == "k_means_clustering"
    assert slugify("Regularization (mathematics)") == "regularization_mathematics"
