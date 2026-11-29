
import sys
import pytest

sys.path.insert(0, "src")

from osdag_core.utils.common.is800_2025 import IS800_2025

def test_slenderness_ratio():
    assert IS800_2025.calculate_slenderness_ratio(3000, 30) == 100

def test_epsilon():
    assert IS800_2025.calculate_epsilon(250) == 1

def test_radius_of_gyration():
    assert IS800_2025.calculate_radius_of_gyration(90000, 100) == 30

def test_net_area():
    assert IS800_2025.calculate_net_area(1000, 100) == 900

def test_invalid_epsilon():
    with pytest.raises(ValueError):
        IS800_2025.calculate_epsilon(0)

def test_invalid_net_area():
    with pytest.raises(ValueError):
        IS800_2025.calculate_net_area(100, 100)

def test_angle_bending_plastic():
    result = IS800_2025.Table2_angle_compression_due_to_bending(
        80, 80, 10, 250
    )
    assert result[0] == "Plastic"


def test_angle_bending_slender():
    result = IS800_2025.Table2_angle_compression_due_to_bending(
        160, 160, 10, 250
    )
    assert result[0] == "Slender"


def test_angle_bending_invalid_input():
    with pytest.raises(ValueError):
        IS800_2025.Table2_angle_compression_due_to_bending(
            80, 80, 0, 250
        )

def test_single_angle_axial_compact():
    result = IS800_2025.Table2_iv_single_angle_axial_compression(
        100, 100, 10, 250
    )
    assert result[0] == "Semi-Compact"


def test_single_angle_axial_slender():
    result = IS800_2025.Table2_iv_single_angle_axial_compression(
        200, 200, 10, 250
    )
    assert result[0] == "Slender"


def test_single_angle_axial_invalid():
    with pytest.raises(ValueError):
        IS800_2025.Table2_iv_single_angle_axial_compression(
            100, 100, 0, 250
        )

def test_outstanding_leg_plastic():
    result = IS800_2025.Table2_v_outstanding_leg_angle(
        80, 10, 250
    )
    assert result[0] == "Plastic"


def test_outstanding_leg_slender():
    result = IS800_2025.Table2_v_outstanding_leg_angle(
        160, 10, 250
    )
    assert result[0] == "Slender"


def test_outstanding_leg_invalid():
    with pytest.raises(ValueError):
        IS800_2025.Table2_v_outstanding_leg_angle(
            80, 0, 250
        )

def test_uniform_compression_plastic():
    result = IS800_2025.Table2_i_outstanding_uniform_compression(
        80, 10, 250
    )
    assert result[0] == "Plastic"


def test_uniform_compression_slender():
    result = IS800_2025.Table2_i_outstanding_uniform_compression(
        150, 10, 250
    )
    assert result[0] == "Slender"


def test_uniform_compression_invalid():
    with pytest.raises(ValueError):
        IS800_2025.Table2_i_outstanding_uniform_compression(
            80, 0, 250
        )

def test_hollow_tube_moment_plastic():
    result = IS800_2025.Table2_vi_circular_hollow_tube(
        400, 10, 250, 'Moment'
    )
    assert result[0] == "Plastic"


def test_hollow_tube_moment_semi_compact():
    result = IS800_2025.Table2_vi_circular_hollow_tube(
        800, 10, 250, 'Moment'
    )
    assert result[0] == "Semi-Compact"


def test_hollow_tube_axial_compact():
    result = IS800_2025.Table2_vi_circular_hollow_tube(
        800, 10, 250, 'Axial Compression'
    )
    assert result[0] == "Compact"


def test_hollow_tube_invalid():
    with pytest.raises(ValueError):
        IS800_2025.Table2_vi_circular_hollow_tube(
            400, 0, 250, 'Moment'
        )
def test_elliptical_effective_diameter():
    assert IS800_2025.calculate_effective_diameter_elliptical(
        200, 100, 5, "Weak Axis Bending"
    ) == 400

def test_k_sigma_free_edge():
    assert IS800_2025.calculate_k_sigma_free_edge(1) == 0.43
    assert IS800_2025.calculate_k_sigma_free_edge(0) == 0.57
    assert IS800_2025.calculate_k_sigma_free_edge(-1) == 0.85


def test_k_sigma_invalid_r2():
    with pytest.raises(ValueError):
        IS800_2025.calculate_k_sigma_free_edge(2)
def test_k_sigma_supported_edge():
    assert IS800_2025.calculate_k_sigma_supported_edge(1) == 0.43
    assert IS800_2025.calculate_k_sigma_supported_edge(0) == 1.70
    assert IS800_2025.calculate_k_sigma_supported_edge(0.5) == pytest.approx(0.6880952381)
    assert IS800_2025.calculate_k_sigma_supported_edge(-0.5) == pytest.approx(8.475)


def test_k_sigma_supported_edge_boundaries():
    assert IS800_2025.calculate_k_sigma_supported_edge(0.01) == pytest.approx(0.578 / 0.35)
    assert IS800_2025.calculate_k_sigma_supported_edge(-0.01) == pytest.approx(1.7 + 0.05 + 0.00171)


def test_k_sigma_supported_edge_invalid():
    with pytest.raises(ValueError):
        IS800_2025.calculate_k_sigma_supported_edge(2)
def test_elliptical_compression():
    result = IS800_2025.calculate_effective_diameter_elliptical(
        200, 100, 5, "Compression"
    )
    assert result == pytest.approx(
        200 * (1 + (1 - 2.3 * (5 / 200) ** 0.6) * (2 - 1))
    )


def test_elliptical_strong_axis_bending():
    assert IS800_2025.calculate_effective_diameter_elliptical(
        120, 100, 5, "Strong Axis Bending"
    ) == pytest.approx(100 ** 2 / 120)

    assert IS800_2025.calculate_effective_diameter_elliptical(
        200, 100, 5, "Strong Axis Bending"
    ) == pytest.approx(0.4 * 200 ** 2 / 100)


def test_elliptical_weak_axis_bending():
    assert IS800_2025.calculate_effective_diameter_elliptical(
        200, 100, 5, "Weak Axis Bending"
    ) == 400


def test_elliptical_invalid_input():
    with pytest.raises(ValueError):
        IS800_2025.calculate_effective_diameter_elliptical(
            200, 100, 0, "Compression"
        )
def test_block_shear_strength():
    result = IS800_2025.cl_13_4_1_block_shear_strength(
        1000, 800, 500, 400, 410, 250
    )

    expected_1 = (1000 * 250 / (3 * 1.10)) + (0.9 * 400 * 410 / 1.25)
    expected_2 = (0.9 * 800 * 410 / (3 * 1.25)) + (500 * 250 / 1.10)

    assert result == min(expected_1, expected_2)
