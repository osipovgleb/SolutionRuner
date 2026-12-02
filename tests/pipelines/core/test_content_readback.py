"""Verify content when adding a section reorders the catalog's section list."""

import pytest

from solution_runner.pipelines.core.content_readback import _check_readback_sections
from solution_runner.pipelines.core.errors import ContentPlanError


def context(*sections):
    return {"normalized_content": {"sections": list(sections)}}


def test_missing_answer_can_be_added_when_catalog_reorders_existing_sections():
    source = {"key": "source", "html": "<p>Источник</p>"}
    criteria = {"key": "criteria", "html": "<p>Критерии</p>"}
    answer = {"key": "answer", "html": "<p>2</p>"}
    before = context(source, criteria)
    after = context(answer, criteria, source)
    changes = [
        {
            "transformation_target_id": "section:answer",
            "operation": "add",
            "value": {"html": answer["html"]},
        }
    ]

    _check_readback_sections(before, after, changes)

    with pytest.raises(ContentPlanError, match="unrelated sections"):
        _check_readback_sections(before, context(answer, criteria), changes)

    with pytest.raises(ContentPlanError, match="unrelated sections"):
        _check_readback_sections(
            before, context(answer, criteria, {**source, "html": "changed"}), changes
        )
