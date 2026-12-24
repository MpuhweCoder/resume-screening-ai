from resume_screener.preprocess import preprocess


def test_preprocess_removes_stop_words_and_keeps_technical_tokens():
    assert preprocess("The candidate is using Node.js, C++, and libraries.") == (
        "candidate use node.js c++ library"
    )


def test_preprocess_preserves_words_ending_in_sis():
    assert preprocess("Analysis and thesis") == "analysis thesis"
