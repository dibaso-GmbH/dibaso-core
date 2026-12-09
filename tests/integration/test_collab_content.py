"""Comments and annotations survive the round trip through their jsonb columns."""

import json
import uuid

import pytest
from dibaso_collaboration.contracts import (
    AnnotationCreateRequest,
    CommentCreateRequest,
    ThreadCreateRequest,
)
from dibaso_collaboration.repository import get_annotations, get_comments
from dibaso_collaboration.services import (
    add_comment_with_event,
    create_annotation_with_event,
    create_thread_with_event,
)
from dibaso_common.security.security_context import SecurityContext

pytestmark = pytest.mark.integration

URN = "urn:dibaso:test:record:1"


async def test_comment_mentions_and_annotation_selector_round_trip(migrated_pool):
    ctx = SecurityContext(
        subject="s",
        tenant_id=uuid.uuid4(),
        principal_id=uuid.uuid4(),
        principal_type="HUMAN",
        roles=frozenset(),
        claims={},
    )
    mention = str(uuid.uuid4())
    thread = await create_thread_with_event(
        migrated_pool, ctx, ThreadCreateRequest(resource_urn=URN)
    )
    comment = await add_comment_with_event(
        migrated_pool,
        ctx,
        CommentCreateRequest(thread_id=thread.thread_id, body_markdown="hi", mentions=[mention]),
    )
    await create_annotation_with_event(
        migrated_pool,
        ctx,
        AnnotationCreateRequest(
            resource_urn=URN,
            selector_type="TEXT_QUOTE",
            target_selector_json={"exact": "hi", "x": 1},
        ),
    )

    assert comment.mentions_json == [mention]
    assert [c.mentions_json for c in await get_comments(migrated_pool, ctx, thread.thread_id)] == [
        [mention]
    ]
    assert [a.target_selector_json for a in await get_annotations(migrated_pool, ctx, URN)] == [
        {"exact": "hi"}
    ]

    async with migrated_pool.acquire() as conn:
        events = await conn.fetch(
            "SELECT type, subject, resource_urn, actor_principal_id, data_json"
            " FROM collab.notification_event ORDER BY time"
        )
    assert [tuple(e)[:4] for e in events] == [
        (f"collab.{kind}.created", f"notification.collab.{kind}_created", URN, ctx.principal_id)
        for kind in ("thread", "comment", "annotation")
    ]
    assert json.loads(events[1]["data_json"]) == {
        "thread_id": str(thread.thread_id),
        "comment_id": str(comment.comment_id),
        "mentions": [mention],
    }
