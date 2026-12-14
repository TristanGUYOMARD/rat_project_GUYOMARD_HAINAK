import base64
import os

from rat.client.handlers import (
    handle_download,
    handle_help,
    handle_ipconfig,
    handle_search,
    handle_shell,
    handle_upload,
)


def test_help_returns_commands():
    result = handle_help()
    assert "commands" in result
    assert "help" in result["commands"]
    assert "shell" in result["commands"]
    assert len(result["commands"]) >= 12


def test_download_existing_file(tmp_path):
    target = tmp_path / "secret.txt"
    target.write_text("classified data")
    result = handle_download(path=str(target))
    assert "data" in result
    decoded = base64.b64decode(result["data"])
    assert decoded == b"classified data"


def test_download_missing_file():
    result = handle_download(path="/nonexistent/file.txt")
    assert "error" in result


def test_upload_writes_file(tmp_path):
    dest = tmp_path / "uploaded.bin"
    raw = b"binary content here"
    encoded = base64.b64encode(raw).decode()
    result = handle_upload(path=str(dest), data=encoded)
    assert result["written"] == len(raw)
    assert dest.read_bytes() == raw


def test_shell_echo():
    result = handle_shell(command="echo hello")
    assert result["returncode"] == 0
    assert "hello" in result["stdout"]


def test_shell_nonzero_returncode():
    result = handle_shell(command="false")
    assert result["returncode"] != 0


def test_ipconfig_returns_output():
    result = handle_ipconfig()
    assert "output" in result
    assert isinstance(result["output"], str)


def test_search_finds_file(tmp_path):
    (tmp_path / "target.conf").write_text("data")
    (tmp_path / "other.txt").write_text("data")
    result = handle_search(pattern="target", start_dir=str(tmp_path))
    assert len(result["matches"]) == 1
    assert "target.conf" in result["matches"][0]


def test_search_no_match(tmp_path):
    (tmp_path / "file.txt").write_text("data")
    result = handle_search(pattern="zzzzz", start_dir=str(tmp_path))
    assert len(result["matches"]) == 0


def test_search_truncation(tmp_path):
    for i in range(110):
        (tmp_path / f"match_{i}.log").write_text("data")
    result = handle_search(pattern="match_", start_dir=str(tmp_path))
    assert result["truncated"] is True
    assert len(result["matches"]) == 100
