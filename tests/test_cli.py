"""Tests for command-line interfaces."""

from pathlib import Path

import pytest

from cline_gemini_dev.cli import (
    main,
    map_stats_cli,
    plot_scaling_cli,
    potts_stats_cli,
)


def test_cli_potts_stats(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out_file = tmp_path / "potts_out.json"
    potts_stats_cli(
        [
            "-q",
            "2",
            "-L",
            "8",
            "-n",
            "2",
            "--steps",
            "20",
            "--burnin",
            "5",
            "-o",
            str(out_file),
        ]
    )
    captured = capsys.readouterr()
    assert "Potts Statistics Simulation" in captured.out
    assert out_file.exists()


def test_cli_map_stats(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out_file = tmp_path / "map_out.json"
    map_stats_cli(
        [
            "--map",
            "ricker",
            "-L",
            "8",
            "-n",
            "2",
            "--steps",
            "20",
            "--burnin",
            "5",
            "-o",
            str(out_file),
        ]
    )
    captured = capsys.readouterr()
    assert "Coupled Map Statistics Simulation" in captured.out
    assert out_file.exists()


def test_cli_plot_scaling_demo(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out_png = tmp_path / "scaling.png"
    plot_scaling_cli(["--demo", "-o", str(out_png)])
    captured = capsys.readouterr()
    assert "Plot successfully saved" in captured.out
    assert out_png.exists()


def test_cli_main_subcommand_dispatch(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Test dispatching via cline-gemini-dev subcommands
    out_png = tmp_path / "dispatch_scaling.png"
    main(["plot-scaling", "--demo", "-o", str(out_png)])
    captured = capsys.readouterr()
    assert "Plot successfully saved" in captured.out
    assert out_png.exists()


def test_cli_plot_scaling_from_files(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    p_file = tmp_path / "potts.json"
    m_file = tmp_path / "map.json"
    out_png = tmp_path / "from_files.png"

    main(
        [
            "potts-stats",
            "-q",
            "2",
            "-L",
            "8",
            "-n",
            "2",
            "--steps",
            "10",
            "-o",
            str(p_file),
        ]
    )
    main(
        [
            "map-stats",
            "--map",
            "ricker",
            "-L",
            "8",
            "-n",
            "2",
            "--steps",
            "10",
            "-o",
            str(m_file),
        ]
    )
    plot_scaling_cli(
        ["--map-data", str(m_file), "--potts-data", str(p_file), "-o", str(out_png)]
    )

    captured = capsys.readouterr()
    assert "Plot successfully saved" in captured.out
    assert out_png.exists()
