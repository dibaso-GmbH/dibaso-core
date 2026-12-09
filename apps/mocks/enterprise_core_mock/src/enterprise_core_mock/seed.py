"""Deterministic seed data for the Enterprise Core mock."""

from dibaso_common.errors import AppError
from dibaso_enterprise_core_contracts import (
    DocumentIngestResponse,
    EvidenceItem,
    EvidenceResponse,
    SearchResponse,
    SearchResult,
)

SEED_DOCUMENTS: dict[str, dict] = {
    "doc-001": {
        "title": "Customer Onboarding Policy v3",
        "content": "Standard procedures for onboarding new enterprise customers including KYC verification, credit assessment, and master data record creation.",
        "content_type": "text/plain",
    },
    "doc-002": {
        "title": "Duplicate Detection Algorithm Specification",
        "content": "Technical specification for phonetic and trigram-based duplicate detection in customer master data systems.",
        "content_type": "text/plain",
    },
    "doc-003": {
        "title": "Address Normalization Standards",
        "content": "Guidelines for normalizing street addresses, postal codes, and city names across multiple jurisdictions.",
        "content_type": "text/plain",
    },
}

SEED_EVIDENCE: dict[str, list[EvidenceItem]] = {
    "doc-001": [
        EvidenceItem(
            evidence_id="ev-001",
            document_id="doc-001",
            content="KYC verification must be completed within 5 business days of initial contact.",
            relevance_score=0.95,
            metadata={"section": "2.1", "type": "policy_requirement"},
        ),
        EvidenceItem(
            evidence_id="ev-002",
            document_id="doc-001",
            content="Credit assessment thresholds are defined per customer tier.",
            relevance_score=0.82,
            metadata={"section": "3.4", "type": "policy_requirement"},
        ),
    ],
    "doc-002": [
        EvidenceItem(
            evidence_id="ev-003",
            document_id="doc-002",
            content="Cologne phonetic algorithm provides best recall for German surnames.",
            relevance_score=0.91,
            metadata={"section": "4.2", "type": "technical_finding"},
        ),
    ],
    "doc-003": [
        EvidenceItem(
            evidence_id="ev-004",
            document_id="doc-003",
            content="German postal codes must be zero-padded to 5 digits.",
            relevance_score=0.88,
            metadata={"section": "1.3", "type": "normalization_rule"},
        ),
    ],
}


def search_documents(query: str, max_results: int) -> SearchResponse:
    """Case-insensitive substring match; title hits score 0.9, content-only hits 0.6."""
    needle = query.lower()
    results = sorted(
        (
            SearchResult(
                document_id=doc_id,
                title=doc["title"],
                snippet=doc["content"][:200],
                score=0.9 if needle in doc["title"].lower() else 0.6,
                metadata={"content_type": doc["content_type"]},
            )
            for doc_id, doc in SEED_DOCUMENTS.items()
            if needle in doc["title"].lower() or needle in doc["content"].lower()
        ),
        key=lambda r: r.score,
        reverse=True,
    )
    return SearchResponse(results=results[:max_results], total_count=len(results), query=query)


def ingest_document(title: str, content: str, content_type: str) -> DocumentIngestResponse:
    doc_id = f"doc-{len(SEED_DOCUMENTS) + 1:03d}"
    SEED_DOCUMENTS[doc_id] = {"title": title, "content": content, "content_type": content_type}
    return DocumentIngestResponse(document_id=doc_id)


def get_evidence(document_id: str) -> EvidenceResponse:
    if document_id not in SEED_EVIDENCE and document_id not in SEED_DOCUMENTS:
        raise AppError("EC_DOCUMENT_NOT_FOUND", meta={"document_id": document_id})
    return EvidenceResponse(document_id=document_id, items=SEED_EVIDENCE.get(document_id, []))
