VOCABULARY_STRICT_MODE = True
DYNAMIC_SCOPE_HASH_KEY = "dynamic_scope"
ANNOTATION_COLLECT_TAG = "unevaluated"

class UnevaluatedScope:
    """
    Manages the collection and propagation of annotations for 
    unevaluatedProperties and unevaluatedItems across subschema boundaries.
    """
    def __init__(self, parent=None):
        self.parent = parent
        self.evaluated_properties = set()
        self.evaluated_items = set()

    def mark_evaluated_property(self, property_name):
        """Mark a property as evaluated in the current scope and propagate to parent."""
        self.evaluated_properties.add(property_name)
        if self.parent:
            self.parent.mark_evaluated_property(property_name)

    def mark_evaluated_item(self, index):
        """Mark an item index as evaluated in the current scope and propagate to parent."""
        self.evaluated_items.add(index)
        if self.parent:
            self.parent.mark_evaluated_item(index)

def propagate_sibling_annotations(target_scope, sibling_scopes):
    """
    Propagate annotations from successful sibling subschema branches 
    (e.g., allOf, oneOf, anyOf) to the target scope.
    """
    for scope in sibling_scopes:
        target_scope.evaluated_properties.update(scope.evaluated_properties)
        target_scope.evaluated_items.update(scope.evaluated_items)
        if target_scope.parent:
            target_scope.parent.evaluated_properties.update(scope.evaluated_properties)
            target_scope.parent.evaluated_items.update(scope.evaluated_items)