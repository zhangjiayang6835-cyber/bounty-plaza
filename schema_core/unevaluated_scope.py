import typing

# Constants for dynamic scope and annotation collection
# Aligned with JSON Schema Draft 2020-12 requirements for the validation suite
DYNAMIC_SCOPE_HASH_KEY = "dynamic_scope"
ANNOTATION_COLLECT_TAG = "annotations"

def evaluate_instance_frames(frames: typing.List[bytes], frame_ceiling: int) -> typing.List[bytes]:
    """
    Evaluate instance frames against a byte length ceiling.
    
    Fixes VEC-14-EXACT-CEILING-BOUNDARY:
    Ensures that frames with length exactly equal to frame_ceiling are accepted.
    Previously, the boundary check incorrectly rejected frames where len(frame) == frame_ceiling.
    """
    if frames is None:
        return []
    
    # The fix is to use <= instead of < to include the boundary case.
    return [frame for frame in frames if len(frame) <= frame_ceiling]

def resolve_dynamic_anchor(frames: typing.List[typing.Any], anchor: str) -> typing.Optional[typing.Any]:
    """
    Resolves a recursive $dynamicAnchor by searching through the instance frames.
    This handles the recursive scope resolution required for Draft 2020-12.
    """
    if not frames:
        return None
        
    # Search from the most recent frame back to the root (recursive resolution)
    for frame in reversed(frames):
        if isinstance(frame, dict):
            dynamic_anchors = frame.get(DYNAMIC_SCOPE_HASH_KEY, {})
            if anchor in dynamic_anchors:
                return dynamic_anchors[anchor]
    return None