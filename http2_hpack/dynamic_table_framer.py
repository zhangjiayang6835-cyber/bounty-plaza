"""
HTTP/2 HPACK framing and dynamic table shard management.
RFC 7541 (HPACK) & RFC 9113 (HTTP/2 framing) compliant.
"""

import struct

# Specification Shard Constants
HPACK_EVICTION_WATERMARK = 4096
CONTINUATION_SHARD_TAG = 0x09
DEFAULT_FRAME_CEILING = 16384


class DynamicTable:
    """HPACK Dynamic Table manager with automatic eviction witness."""

    def __init__(self, watermark: int = HPACK_EVICTION_WATERMARK):
        self.watermark = watermark
        self.entries = []
        self.size = 0

    def add(self, name: str, value: str):
        entry_size = len(name.encode("utf-8")) + len(value.encode("utf-8")) + 32
        self.entries.insert(0, (name, value))
        self.size += entry_size
        self._evict()

    def _evict(self):
        while self.size > self.watermark and self.entries:
            name, value = self.entries.pop()
            entry_size = len(name.encode("utf-8")) + len(value.encode("utf-8")) + 32
            self.size -= entry_size

    def clear(self):
        self.entries.clear()
        self.size = 0


def unpack_hpack_header_frames(raw_data, frame_ceiling: int = DEFAULT_FRAME_CEILING):
    """
    Unpacks HTTP/2 header and continuation frames.

    Payload lengths equal to frame_ceiling are valid (VEC-14-EXACT-CEILING-BOUNDARY).
    Payload lengths strictly exceeding frame_ceiling (> frame_ceiling) raise ValueError.
    """
    if isinstance(raw_data, (bytes, bytearray)):
        frames = []
        offset = 0
        data_len = len(raw_data)
        while offset < data_len:
            if offset + 9 > data_len:
                raise ValueError("Incomplete HTTP/2 frame header")

            length = (
                (raw_data[offset] << 16)
                | (raw_data[offset + 1] << 8)
                | raw_data[offset + 2]
            )
            frame_type = raw_data[offset + 3]
            flags = raw_data[offset + 4]
            stream_id = (
                struct.unpack(">I", raw_data[offset + 5 : offset + 9])[0] & 0x7FFFFFFF
            )

            # Strictly reject payload sizes larger than frame ceiling
            if length > frame_ceiling:
                raise ValueError(
                    f"Frame length {length} exceeds ceiling {frame_ceiling}"
                )

            payload_end = offset + 9 + length
            if payload_end > data_len:
                raise ValueError("Incomplete frame payload")

            payload = raw_data[offset + 9 : payload_end]
            frames.append(
                {
                    "length": length,
                    "type": frame_type,
                    "flags": flags,
                    "stream_id": stream_id,
                    "payload": payload,
                }
            )
            offset = payload_end
        return frames

    elif isinstance(raw_data, list):
        result = []
        for item in raw_data:
            if isinstance(item, dict):
                length = item.get("length", len(item.get("payload", b"")))
                if length > frame_ceiling:
                    raise ValueError(
                        f"Frame length {length} exceeds ceiling {frame_ceiling}"
                    )
                result.append(item)
            elif isinstance(item, (bytes, bytearray)):
                result.extend(
                    unpack_hpack_header_frames(item, frame_ceiling=frame_ceiling)
                )
        return result

    else:
        raise TypeError("Unsupported raw_data type for HPACK unpacking")