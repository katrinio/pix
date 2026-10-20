import shutil
from pathlib import Path

import pytest
from PIL import Image

from pix import cli
from pix.presets import PHOTO_PRESETS


def _jpg(path: Path, color: str = "white") -> None:
    Image.new("RGB", (2, 2), color).save(path)


def test_cli_processes_single_file_without_changing_source(tmp_path: Path) -> None:
    source = tmp_path / "photo.JPG"
    output = tmp_path / "results" / "result.jpg"
    _jpg(source)
    original = source.read_bytes()

    result = cli.main(
        [str(source), "--preset", "member_card", "--output", str(output)]
    )

    assert result == 0
    assert output.is_file()
    assert source.read_bytes() == original


def test_cli_refuses_to_overwrite_source(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = tmp_path / "photo.jpg"
    _jpg(source)
    original = source.read_bytes()

    with pytest.raises(SystemExit) as error:
        cli.main([str(source), "--preset", "member_card", "--output", str(source)])

    assert error.value.code == 2
    assert source.read_bytes() == original
    assert "input and output files must be different" in capsys.readouterr().err


def test_cli_skips_existing_batch_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "source"
    output = tmp_path / "output"
    source.mkdir()
    output.mkdir()
    _jpg(source / "b.JPG", "black")
    _jpg(source / "a.jpg")
    (output / "a.jpg").write_text("existing")
    processed: list[str] = []
    monkeypatch.setattr(
        cli,
        "process_photo_file",
        lambda input_path, output_path, **_: processed.append(Path(input_path).name),
    )

    result = cli.main(
        [str(source), "--preset", "member_card", "--output", str(output), "--skip-existing"]
    )

    assert result == 0
    assert processed == ["b.JPG"]
    assert (output / "a.jpg").read_text() == "existing"
    assert capsys.readouterr().out == (
        "\rОбработано: 1/2 (50%)\rОбработано: 2/2 (100%)\n"
        "Готово!\nОбработано: 1\nПропущено: 1\nОшибок: 0\n"
    )


def test_cli_continues_after_batch_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "source"
    output = tmp_path / "output"
    source.mkdir()
    _jpg(source / "a.jpg")
    _jpg(source / "b.jpg")
    processed: list[str] = []

    def process(input_path: Path, output_path: Path, **_: object) -> None:
        processed.append(input_path.name)
        if input_path.name == "a.jpg":
            raise OSError("broken image")

    monkeypatch.setattr(cli, "process_photo_file", process)

    result = cli.main([str(source), "--preset", "member_card", "--output", str(output)])

    captured = capsys.readouterr()
    assert result == 1
    assert processed == ["a.jpg", "b.jpg"]
    assert "Failed to process" in captured.err
    assert captured.out == (
        "\rОбработано: 1/2 (50%)\rОбработано: 2/2 (100%)\n"
        "Готово!\nОбработано: 1\nПропущено: 0\nОшибок: 1\n"
    )


def test_cli_refuses_same_input_and_output_directory(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as error:
        cli.main([str(tmp_path), "--preset", "member_card", "--output", str(tmp_path)])

    assert error.value.code == 2
    assert "input and output directories must be different" in capsys.readouterr().err


def test_compare_creates_all_presets_and_contact_sheet(tmp_path: Path) -> None:
    source = tmp_path / "original.jpg"
    output = tmp_path / "comparison"
    _jpg(source)
    original = source.read_bytes()

    result = cli.main(["compare", str(source), "--output", str(output)])

    expected = {"00_original.jpg", "comparison.jpg"} | {
        f"{index:02d}_{name}.jpg" for index, name in enumerate(PHOTO_PRESETS, start=1)
    }
    assert result == 0
    assert {path.name for path in output.iterdir()} == expected
    assert (output / "00_original.jpg").read_bytes() == original
    assert source.read_bytes() == original
    with Image.open(output / "comparison.jpg") as sheet:
        assert sheet.width > 0
        assert sheet.height > 0


def test_compare_continues_after_preset_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "original.jpg"
    output = tmp_path / "comparison"
    _jpg(source)
    presets = {"first": object(), "broken": object(), "last": object()}
    processed: list[str] = []

    def process(input_path: Path, output_path: Path, **_: object) -> None:
        processed.append(output_path.name)
        if "broken" in output_path.name:
            raise OSError("broken preset")
        shutil.copy2(input_path, output_path)

    monkeypatch.setattr(cli, "PHOTO_PRESETS", presets)
    monkeypatch.setattr(cli, "process_photo_file", process)

    result = cli.main(["compare", str(source), "--output", str(output)])

    captured = capsys.readouterr()
    assert result == 1
    assert processed == ["01_first.jpg", "02_broken.jpg", "03_last.jpg"]
    assert (output / "01_first.jpg").is_file()
    assert (output / "03_last.jpg").is_file()
    assert (output / "comparison.jpg").is_file()
    assert "Failed to process preset broken" in captured.err


def test_compare_refuses_to_overwrite_source(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "00_original.jpg"
    _jpg(source)
    original = source.read_bytes()

    with pytest.raises(SystemExit) as error:
        cli.main(["compare", str(source), "--output", str(tmp_path)])

    assert error.value.code == 2
    assert source.read_bytes() == original
    assert "output would overwrite the source file" in capsys.readouterr().err
