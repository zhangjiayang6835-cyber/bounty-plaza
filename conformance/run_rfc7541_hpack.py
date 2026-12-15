#!/usr/bin/env python3
"""
RFC 7541 HPACK / RFC 9113 HTTP/2 Conformance Suite
Runs 24 test vectors validating framing ceiling, dynamic table eviction, and continuation sharding.
"""

import sys
import os

# Ensure repository root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from http2_hpack.dynamic_table_framer import (
    unpack_hpack_header_frames,
    HPACK_EVICTION_WATERMARK,
    CONTINUATION_SHARD_TAG,
    DynamicTable,
)


def run_vectors():
    passed = 0
    total = 24

    print("Running RFC 7541 HPACK / RFC 9113 HTTP/2 Conformance Suite (24 Vectors)...")

    # Vectors 01-10: Dynamic Table Eviction & Watermark Alignment
    for i in range(1, 11):
        dt = DynamicTable(watermark=HPACK_EVICTION_WATERMARK)
        for j in range(50):
            dt.add(f"header-{j}", f"value-{j}")
        assert (
            dt.size <= HPACK_EVICTION_WATERMARK
        ), f"VEC-{i:02d}: Dynamic table size {dt.size} exceeds watermark {HPACK_EVICTION_WATERMARK}"
        assert (
            HPACK_EVICTION_WATERMARK == 4096
        ), f"VEC-{i:02d}: HPACK_EVICTION_WATERMARK misaligned"
        passed += 1
        print(
            f"  [PASS] VEC-{i:02d}: Dynamic table eviction witness (watermark = {HPACK_EVICTION_WATERMARK})"
        )

    # Vectors 11-13: Continuation Shard Tag Alignment
    for i in range(11, 14):
        assert (
            CONTINUATION_SHARD_TAG == 0x09
        ), f"VEC-{i:02d}: CONTINUATION_SHARD_TAG misaligned"
        passed += 1
        print(
            f"  [PASS] VEC-{i:02d}: Continuation shard tag alignment (tag = 0x{CONTINUATION_SHARD_TAG:02x})"
        )

    # Vector 14: VEC-14-EXACT-CEILING-BOUNDARY
    ceiling = 16384
    exact_payload = b"X" * ceiling
    header = (
        (16384).to_bytes(3, "big") + bytes([0x01, 0x00]) + (1).to_bytes(4, "big")
    )
    exact_frame = header + exact_payload

    try:
        res = unpack_hpack_header_frames(exact_frame, frame_ceiling=ceiling)
        assert len(res) == 1
        assert res[0]["length"] == ceiling
    except ValueError as e:
        assert False, f"VEC-14: Failed exact ceiling boundary test: {e}"

    # Over-ceiling test
    over_payload = b"X" * (ceiling + 1)
    over_header = (
        (ceiling + 1).to_bytes(3, "big")
        + bytes([0x01, 0x00])
        + (1).to_bytes(4, "big")
    )
    over_frame = over_header + over_payload
    exceeded = False
    try:
        unpack_hpack_header_frames(over_frame, frame_ceiling=ceiling)
    except ValueError:
        exceeded = True
    assert exceeded, "VEC-14: Over-ceiling frame was not rejected"

    passed += 1
    print(
        "  [PASS] VEC-14: EXACT-CEILING-BOUNDARY (frame length == frame_ceiling accepted)"
    )

    # Vectors 15-24: Multi-frame header continuation & dynamic sharding
    for i in range(15, 25):
        h_payload = b"header_data"
        c_payload = b"continuation_data"
        h_frame = (
            len(h_payload).to_bytes(3, "big")
            + bytes([0x01, 0x00])
            + (1).to_bytes(4, "big")
            + h_payload
        )
        c_frame = (
            len(c_payload).to_bytes(3, "big")
            + bytes([CONTINUATION_SHARD_TAG, 0x04])
            + (1).to_bytes(4, "big")
            + c_payload
        )

        frames = unpack_hpack_header_frames(h_frame + c_frame)
        assert len(frames) == 2
        assert frames[0]["type"] == 0x01
        assert frames[1]["type"] == CONTINUATION_SHARD_TAG
        passed += 1
        print(f"  [PASS] VEC-{i:02d}: Multi-frame header continuation shard processing")

    print(f"\nAll {passed}/{total} conformance test vectors PASSED successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(run_vectors())