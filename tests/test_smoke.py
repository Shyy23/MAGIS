from magis.app import jalankan


def test_jalankan(capsys, monkeypatch, tmp_path):
    monkeypatch.setattr("builtins.input", lambda _="": "0")
    jalankan(db_path=tmp_path / "test.db")
    assert "MAGIS" in capsys.readouterr().out
