"""Unit tests for knowledge graph integrity and topic relationship navigation."""

import pytest
from rag_pipeline import (
    TOPICS,
    TOPIC_RELATIONSHIPS,
    get_prerequisites,
    get_next_topics,
    get_related_topics,
    slugify,
)


def test_topics_list_is_non_empty():
    assert len(TOPICS) >= 30
    for topic in TOPICS:
        assert isinstance(topic, str)
        assert len(topic.strip()) > 0


def test_topic_slugs_are_unique():
    slugs = [slugify(t) for t in TOPICS]
    assert len(slugs) == len(set(slugs)), "Duplicate topic slugs found in TOPICS"


def test_topic_relationships_integrity():
    topic_set = set(TOPICS)
    for topic, rels in TOPIC_RELATIONSHIPS.items():
        assert topic in topic_set, f"Relationship key '{topic}' not found in TOPICS"
        for prereq in rels.get("prerequisites", []):
            assert prereq in topic_set, f"Prerequisite '{prereq}' for '{topic}' not in TOPICS"
        for nxt in rels.get("next_topics", []):
            assert nxt in topic_set, f"Next topic '{nxt}' for '{topic}' not in TOPICS"
        for rel in rels.get("related", []):
            assert rel in topic_set, f"Related topic '{rel}' for '{topic}' not in TOPICS"


def test_relationship_helper_functions():
    sample_topic = "Convolutional neural network"
    prereqs = get_prerequisites(sample_topic)
    next_tops = get_next_topics(sample_topic)
    related = get_related_topics(sample_topic)

    assert isinstance(prereqs, list)
    assert isinstance(next_tops, list)
    assert isinstance(related, list)
    assert len(prereqs) > 0, "CNN should have prerequisites defined"


def test_relationship_helpers_handle_unknown_topic():
    unknown_topic = "Quantum Entanglement Computing"
    assert get_prerequisites(unknown_topic) == []
    assert get_next_topics(unknown_topic) == []
    assert get_related_topics(unknown_topic) == []
