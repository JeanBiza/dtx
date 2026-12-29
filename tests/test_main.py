import sys

import pytest

import dtx.cli as cli


def test_main_init(vault, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["dtx", "init"])
    cli.main()
    assert vault.is_dir()


def test_main_track_status_and_restore(initialized_vault, tmp_path, monkeypatch, capsys):
    source = tmp_path / "editor settings"
    source.write_text("tabsize=4")
    key = str(source.relative_to("/"))

    monkeypatch.setattr(sys, "argv", ["dtx", "add", str(source)])
    cli.main()
    assert source.is_symlink()
    assert source.resolve() == initialized_vault / key
    assert cli.load_registry() == {key: str(source)}
    capsys.readouterr()

    monkeypatch.setattr(sys, "argv", ["dtx", "status"])
    cli.main()
    status = capsys.readouterr().out
    assert "[TRACKED]" in status
    assert key in status

    monkeypatch.setattr(sys, "argv", ["dtx", "remove", source.name])
    cli.main()
    assert not source.is_symlink()
    assert source.read_text() == "tabsize=4"
    assert not (initialized_vault / key).exists()
    assert cli.load_registry() == {}


def test_main_add_needs_a_path(initialized_vault, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["dtx", "add"])
    with pytest.raises(SystemExit) as exc:
        cli.main()
    assert exc.value.code == 2
    assert "file" in capsys.readouterr().err
    assert not cli.REGISTRY_FILE.exists()
