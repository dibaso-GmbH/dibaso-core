"""Unit tests for dibaso_collaboration.contracts (Pydantic DTOs)."""

import uuid

import pytest
from dibaso_collaboration.contracts import (
    AnnotationCreateRequest,
    CommentCreateRequest,
    ThreadCreateRequest,
)
from pydantic import ValidationError

_URN = "urn:dibaso:customer:12345"


def test_create_request_defaults():
    thread = ThreadCreateRequest(resource_urn=_URN)
    comment = CommentCreateRequest(thread_id=uuid.uuid4(), body_markdown="Hello")
    annotation = AnnotationCreateRequest(
        resource_urn=_URN, selector_type="WHOLE_RESOURCE", target_selector_json={}
    )
    assert (thread.thread_kind, thread.visibility_scope) == ("discussion", "TENANT_INTERNAL")
    assert (comment.parent_comment_id, comment.mentions) == (None, [])
    assert (annotation.visibility_scope, annotation.body_markdown) == ("TENANT_INTERNAL", None)


@pytest.mark.parametrize(
    ("model", "data"),
    [
        (ThreadCreateRequest, {}),
        (ThreadCreateRequest, {"resource_urn": _URN, "thread_kind": "workflow_run"}),
        (CommentCreateRequest, {"thread_id": str(uuid.uuid4())}),
        (
            AnnotationCreateRequest,
            {"resource_urn": _URN, "selector_type": "NOPE", "target_selector_json": {}},
        ),
    ],
)
def test_invalid_create_request(model, data):
    with pytest.raises(ValidationError):
        model(**data)
