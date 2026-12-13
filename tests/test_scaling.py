"""Tests for scaling collapse analysis and plotting."""

from pathlib import Path

import matplotlib.pyplot as plt
import pytest

from cline_gemini_dev.scaling import (
    generate_benchmark_fig2_data,
    load_dataset,
    plot_fig2,
    save_dataset,
    scale_point,
)


def test_scale_point() -> None:
    # Size 16, tau = 0.05, nu=1, beta=0.125, gamma=1.75
    point = {
        "size": 16,
        "tau_lambda": 0.05,
        "m_L": 0.4,
        "chi_L": 10.0,
        "xi_L": 5.0,
    }
    scaled = scale_point(
        point, nu=1.0, beta=0.125, gamma=1.75, a_model=2.0, b_model=1.5
    )
    # x = a * L^(1/nu) * tau = 2.0 * 16 * 0.05 = 1.6
    assert pytest.approx(scaled["x"]) == 1.6
    # m = b * L^(beta/nu) * m_L = 1.5 * (16^0.125) * 0.4 = 1.5 * sqrt(2) * 0.4
    assert scaled["m"] > 0.0
    assert scaled["chi"] > 0.0
    # xi = L^(-1) * xi_L = 5.0 / 16.0
    assert pytest.approx(scaled["xi"]) == 5.0 / 16.0


def test_save_and_load_dataset(tmp_path: Path) -> None:
    file_path = tmp_path / "test_data.json"
    data = [{"size": 16, "tau": 0.01, "m_L": 0.5}]
    save_dataset(data, file_path)
    loaded = load_dataset(file_path)
    assert len(loaded) == 1
    assert loaded[0]["size"] == 16
    assert loaded[0]["tau"] == 0.01


def test_benchmark_data_and_plot_fig2(tmp_path: Path) -> None:
    maps_data, potts_data = generate_benchmark_fig2_data()
    assert 16 in maps_data and 32 in maps_data and 64 in maps_data
    assert len(potts_data) > 0

    out_file = tmp_path / "fig2.png"
    fig = plot_fig2(maps_data, potts_data, output_path=out_file)
    assert isinstance(fig, plt.Figure)
    assert out_file.exists()
    assert out_file.stat().st_size > 1000
