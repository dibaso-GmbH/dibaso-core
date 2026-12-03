"""Deterministic seed data for the Enterprise Core mock."""

from __future__ import annotations

from dibaso_enterprise_core_contracts import (
    DocumentIngestResponse,
    EvidenceItem,
    EvidenceResponse,
    SearchResponse,
    SearchResult,
)

# Sample documents aligned with Customer Master Data Stewardship flow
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

_next_doc_id = len(SEED_DOCUMENTS) + 1


def search_documents(query: str, max_results: int = 10) -> SearchResponse:
    """Search seed documents by simple substring match."""
    query_lower = query.lower()
    results = []
    for doc_id, doc in SEED_DOCUMENTS.items():
        title_match = query_lower in doc["title"].lower()
        content_match = query_lower in doc["content"].lower()
        if title_match or content_match:
            score = 0.9 if title_match else 0.6
            results.append(
                SearchResult(
                    document_id=doc_id,
                    title=doc["title"],
                    snippet=doc["content"][:200],
                    score=score,
                    metadata={"content_type": doc["content_type"]},
                )
            )
    results.sort(key=lambda r: r.score, reverse=True)
    return SearchResponse(
        results=results[:max_results],
        total_count=len(results),
        query=query,
    )


def ingest_document(
    title: str, content: str, content_type: str, metadata: dict
) -> DocumentIngestResponse:
    """Accept a document for ingestion (seed store, no persistence)."""
    global _next_doc_id
    doc_id = f"doc-{_next_doc_id:03d}"
    _next_doc_id += 1
    SEED_DOCUMENTS[doc_id] = {
        "title": title,
        "content": content,
        "content_type": content_type,
    }
    return DocumentIngestResponse(document_id=doc_id, status="accepted")


def get_evidence(document_id: str) -> EvidenceResponse | None:
    """Retrieve evidence items for a document."""
    items = SEED_EVIDENCE.get(document_id)
    if items is None and document_id not in SEED_DOCUMENTS:
        return None
    return EvidenceResponse(
        document_id=document_id,
        items=items or [],
    )
