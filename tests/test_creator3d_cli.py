import sys
from astra.cli import main


def test_create_3d_command_writes_glb(tmp_path, monkeypatch, capsys):
    output = tmp_path / "robot.glb"
    monkeypatch.setattr(
        sys,
        "argv",
        ["astra", "create-3d", "--type", "robot", "--output", str(output)],
    )
    main()
    assert output.exists()
    assert output.read_bytes()[:4] == b"glTF"
    assert "Created robot" in capsys.readouterr().out
