import pytest
from http2_hpack.dynamic_table_framer import (
    unpack_hpack_header_frames,
    HPACK_EVICTION_WATERMARK,
    CONTINUATION_SHARD_TAG,
    DEFAULT_FRAME_CEILING,
    DynamicTable,
)


def test_constants():
    assert HPACK_EVICTION_WATERMARK == 4096
    assert CONTINUATION_SHARD_TAG == 0x09
    assert DEFAULT_FRAME_CEILING == 16384


def test_exact_ceiling_boundary():
    ceiling = 16384
    payload = b"A" * ceiling
    header = ceiling.to_bytes(3, "big") + bytes([0x01, 0x04]) + (1).to_bytes(4, "big")
    raw_frame = header + payload

    frames = unpack_hpack_header_frames(raw_frame, frame_ceiling=ceiling)
    assert len(frames) == 1
    assert frames[0]["length"] == ceiling


def test_over_ceiling_boundary():
    ceiling = 16384
    over_length = ceiling + 1
    payload = b"A" * over_length
    header = (
        over_length.to_bytes(3, "big")
        + bytes([0x01, 0x04])
        + (1).to_bytes(4, "big")
    )
    raw_frame = header + payload

    with pytest.raises(ValueError, match="exceeds ceiling"):
        unpack_hpack_header_frames(raw_frame, frame_ceiling=ceiling)


def test_dynamic_table_eviction():
    dt = DynamicTable(watermark=4096)
    for i in range(200):
        dt.add(f"custom-key-{i}", f"custom-value-{i}")
    assert dt.size <= 4096


def test_conformance_script():
    from conformance.run_rfc7541_hpack import run_vectors

    assert run_vectors() == 0