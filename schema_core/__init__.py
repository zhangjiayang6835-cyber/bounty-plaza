<<<END_FILE>>>

<<<FILE: tests/test_unevaluated_propagation.py>>>
import pytest
from schema_core.unevaluated_scope import UnevaluatedScope, propagate_sibling_annotations

def test_annotation_propagation_to_parent():
    parent = UnevaluatedScope()
    child = UnevaluatedScope(parent=parent)
    
    child.mark_evaluated_property("foo")
    child.mark_evaluated_item(0)
    
    assert "foo" in child.evaluated_properties
    assert 0 in child.evaluated_items
    assert "foo" in parent.evaluated_properties
    assert 0 in parent.evaluated_items

def test_sibling_annotation_merge():
    parent = UnevaluatedScope()
    # Simulate two branches of an allOf
    branch1 = UnevaluatedScope()
    branch1.mark_evaluated_property("prop1")
    
    branch2 = UnevaluatedScope()
    branch2.mark_evaluated_property("prop2")
    
    propagate_sibling_annotations(parent, [branch1, branch2])
    
    assert "prop1" in parent.evaluated_properties
    assert "prop2" in parent.evaluated_properties

def test_nested_propagation():
    grandparent = UnevaluatedScope()
    parent = UnevaluatedScope(parent=grandparent)
    sibling = UnevaluatedScope()
    sibling.mark_evaluated_property("nested_prop")
    
    propagate_sibling_annotations(parent, [sibling])
    
    assert "nested_prop" in parent.evaluated_properties
    assert "nested_prop" in grandparent.evaluated_properties