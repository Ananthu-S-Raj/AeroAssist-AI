from app.ai.retrievers.reranker import SimilarityReranker


def test_reranker_deduplicates_and_sorts():
    reranker = SimilarityReranker()
    results = [
        (0.95, "chunk_1", [0.1, 0.2], {"id": "1"}),
        (0.8, "chunk_2", [0.3, 0.4], {"id": "2"}),
        (0.9, "chunk_1", [0.1, 0.2], {"id": "1"}),  # duplicate (keeps first occurrence)
        (0.7, "chunk_3", [0.5, 0.6], {"id": "3"}),
    ]

    reranked = reranker.rerank(results, top_k=2)

    assert len(reranked) == 2
    assert reranked[0][0] == 0.95  # highest score
    assert reranked[1][0] == 0.8
    assert reranked[0][1] == "chunk_1"
    assert reranked[1][1] == "chunk_2"


def test_reranker_respects_top_k():
    reranker = SimilarityReranker()
    results = [
        (0.9, f"chunk_{i}", [0.1], {"id": str(i)})
        for i in range(10)
    ]

    reranked = reranker.rerank(results, top_k=3)

    assert len(reranked) == 3


def test_reranker_empty_input():
    reranker = SimilarityReranker()
    result = reranker.rerank([], top_k=5)
    assert result == []
