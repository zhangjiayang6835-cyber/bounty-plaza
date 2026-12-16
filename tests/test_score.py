"""
评分系统路径遍历防护测试

覆盖 scripts/score.py evaluate() 中 SUBMISSION_DIR 沙箱校验的边界情况：
字符串前缀匹配曾允许同级同前缀目录（如 submissions_evil）绕过沙箱限制。
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import score  # noqa: E402


def write_file(path, content="print('hello')\n"):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path


def test_sibling_directory_with_shared_prefix_is_rejected(tmp_path, monkeypatch):
    allowed_dir = tmp_path / "submissions"
    evil_dir = tmp_path / "submissions_evil"
    allowed_dir.mkdir()
    evil_dir.mkdir()

    evil_file = write_file(evil_dir / "exploit.py")

    monkeypatch.setenv("SUBMISSION_DIR", str(allowed_dir))

    with pytest.raises(ValueError, match="不在允许的目录中"):
        score.evaluate(str(evil_file))


def test_file_inside_allowed_directory_is_accepted(tmp_path, monkeypatch):
    allowed_dir = tmp_path / "submissions"
    allowed_dir.mkdir()
    good_file = write_file(allowed_dir / "fix.py")

    monkeypatch.setenv("SUBMISSION_DIR", str(allowed_dir))

    result = score.evaluate(str(good_file))
    assert isinstance(result, dict)
    assert "score" in result


def test_file_outside_allowed_directory_entirely_is_rejected(tmp_path, monkeypatch):
    allowed_dir = tmp_path / "submissions"
    other_dir = tmp_path / "other"
    allowed_dir.mkdir()
    other_dir.mkdir()
    outside_file = write_file(other_dir / "fix.py")

    monkeypatch.setenv("SUBMISSION_DIR", str(allowed_dir))

    with pytest.raises(ValueError, match="不在允许的目录中"):
        score.evaluate(str(outside_file))
