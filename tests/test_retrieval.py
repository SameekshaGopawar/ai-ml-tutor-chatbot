"""Unit tests for query validation, snippet formatting, and citations."""

import pytest
from rag_pipeline import is_relevant, make_snippet, get_citations, SOURCE_TITLES, RELEVANCE_THRESHOLD


class TestIsRelevant:
    @pytest.mark.parametrize("acronym", ["CNN", "RNN", "RAG", "LLM", "GAN", "NLP", "SVM", "ANN", "GPT"])
    def test_domain_acronyms_are_accepted_with_relevant_chunks(self, acronym):
        """Domain acronyms must not be rejected by length filtering when relevant chunks are found."""
        mock_retrieved = [({"source": "convolutional_neural_network", "text": "CNN details"}, 0.75)]
        assert is_relevant(acronym, mock_retrieved) is True
        assert is_relevant(f"What is {acronym}?", mock_retrieved) is True

    def test_low_similarity_score_rejected(self):
        """Queries whose best score is below RELEVANCE_THRESHOLD should be deemed irrelevant."""
        mock_retrieved = [({"source": "machine_learning", "text": "general text"}, 0.25)]
        assert is_relevant("What is the capital of France?", mock_retrieved) is False

    @pytest.mark.parametrize("gibberish", ["", "   ", "a", "A", "1", "12", "99"])
    def test_single_characters_and_empty_strings_rejected(self, gibberish):
        mock_retrieved = [({"source": "machine_learning", "text": "general text"}, 0.85)]
        assert is_relevant(gibberish, mock_retrieved) is False

    @pytest.mark.parametrize("conversational", ["hi", "hello", "hey", "thanks", "thank you", "bye", "yes", "continue"])
    def test_conversational_phrases_rejected(self, conversational):
        mock_retrieved = [({"source": "machine_learning", "text": "general text"}, 0.85)]
        assert is_relevant(conversational, mock_retrieved) is False


class TestMakeSnippet:
    def test_make_snippet_strips_contextual_header_tag(self):
        chunk_text = (
            "[Topic: Convolutional neural network | Section: Architecture]\n"
            "A convolutional neural network consists of an input layer, hidden layers and an output layer."
        )
        snippet = make_snippet(chunk_text, max_length=200)
        assert "[Topic:" not in snippet
        assert "[Section:" not in snippet
        assert "A convolutional neural network consists of" in snippet

    def test_make_snippet_truncates_long_text(self):
        long_text = "Word " * 100
        snippet = make_snippet(long_text, max_length=50)
        assert len(snippet) <= 60
        assert snippet.endswith("...")


class TestGetCitations:
    def test_get_citations_builds_unique_links_ordered_by_score(self):
        mock_retrieved = [
            ({"source": "convolutional_neural_network", "text": "CNN chunk 1"}, 0.82),
            ({"source": "convolutional_neural_network", "text": "CNN chunk 2"}, 0.88),
            ({"source": "recurrent_neural_network", "text": "RNN chunk 1"}, 0.75),
        ]
        citations = get_citations(mock_retrieved)
        assert len(citations) == 2

        # First citation should be CNN (best score 0.88), second RNN (0.75)
        title_1, url_1, snippet_1 = citations[0]
        title_2, url_2, snippet_2 = citations[1]

        assert title_1 == SOURCE_TITLES.get("convolutional_neural_network")
        assert "wikipedia.org/wiki" in url_1
        assert "CNN chunk 2" in snippet_1

        assert title_2 == SOURCE_TITLES.get("recurrent_neural_network")
        assert "wikipedia.org/wiki" in url_2
        assert "RNN chunk 1" in snippet_2
