<<<END_FILE>>>

<<<FILE: tests/test_unevaluated_scope.py>>>
import pytest
from schema_core.unevaluated_scope import evaluate_instance_frames, resolve_dynamic_anchor, DYNAMIC_SCOPE_HASH_KEY, ANNOTATION_COLLECT_TAG

def test_evaluate_instance_frames_ceiling_boundary():
    """
    Test that frames with length exactly equal to the ceiling are accepted.
    This covers VEC-14-EXACT-CEILING-BOUNDARY.
    """
    ceiling = 10
    frames = [
        b"short",      # 5 bytes
        b"exact_10__", # 10 bytes
        b"too_long_11" # 11 bytes
    ]
    
    result = evaluate_instance_frames(frames, ceiling)
    
    assert len(result) == 2
    assert b"short" in result
    assert b"exact_10__" in result
    assert b"too_long_11" not in result

def test_constants_alignment():
    """
    Verify that the constants are correctly defined and aligned with the suite.
    """
    assert DYNAMIC_SCOPE_HASH_KEY == "dynamic_scope"
    assert ANNOTATION_COLLECT_TAG == "annotations"

def test_resolve_dynamic_anchor():
    """
    Test recursive resolution of dynamic anchors through validation frames.
    """
    frames = [
        {DYNAMIC_SCOPE_HASH_KEY: {"my_anchor": {"id": "schema_base"}}},
        {DYNAMIC_SCOPE_HASH_KEY: {"other_anchor": {"id": "schema_mid"}}},
        {DYNAMIC_SCOPE_HASH_KEY: {"my_anchor": {"id": "schema_top"}}}
    ]
    
    # Should find the most recent (top-most) anchor in the stack
    assert resolve_dynamic_anchor(frames, "my_anchor") == {"id": "schema_top"}
    assert resolve_dynamic_anchor(frames, "other_anchor") == {"id": "schema_mid"}
    assert resolve_dynamic_anchor(frames, "non_existent") is None