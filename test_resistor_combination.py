"""Tests for the optimal resistor combination calculator."""

import math

import pytest

from resistor_combination import (
    E12,
    E24,
    E48,
    Combination,
    find_optimal_combination,
    parallel_resistance,
    series_resistance,
)


def test_series_and_parallel_formulas():
    assert series_resistance(82.0, 18.0) == 100.0
    assert parallel_resistance(10.0, 10.0) == 5.0
    assert math.isclose(parallel_resistance(12.0, 6.0), 4.0)


def test_invalid_inputs_are_rejected():
    with pytest.raises(ValueError):
        find_optimal_combination(0.0)
    with pytest.raises(ValueError):
        find_optimal_combination(-5.0)
    with pytest.raises(ValueError):
        find_optimal_combination(100.0, values=[])
    with pytest.raises(ValueError):
        find_optimal_combination(100.0, values=[10.0, 0.0])
    with pytest.raises(ValueError):
        find_optimal_combination(100.0, max_depth=0)


def test_exact_matches():
    single = find_optimal_combination(47.0)
    assert (single.resistance, single.resistors) == (47.0, 1)

    series = find_optimal_combination(100.0)
    assert series.resistance == 100.0
    assert series.resistors == 2

    parallel = find_optimal_combination(5.0)
    assert parallel.resistance == 5.0
    assert parallel.resistors == 2


def test_search_is_optimal_for_three_resistors():
    # 91 + 91 + 91 is the largest reachable value with three E24 resistors.
    high = find_optimal_combination(1000.0)
    assert high.resistance == pytest.approx(273.0)
    assert high.resistors == 3

    # 10 || 10 || 10 is the smallest reachable value with three E24 resistors.
    low = find_optimal_combination(1.0)
    assert low.resistance == pytest.approx(10.0 / 3.0)
    assert low.resistors == 3


def test_error_percent_matches_its_definition():
    for target in (12.5, 33.0, 100.0, 470.0, 999.0):
        result = find_optimal_combination(target)
        expected = abs(result.resistance - target) / target * 100.0
        assert result.error_percent == pytest.approx(expected)


def test_max_depth_limits_the_resistor_count():
    for target in (7.0, 33.0, 91.0, 1234.0):
        result = find_optimal_combination(target, max_depth=2)
        assert result.resistors <= 2


def test_more_depth_never_worsens_the_result():
    shallow = find_optimal_combination(180.0, max_depth=2)
    deep = find_optimal_combination(180.0, max_depth=3)
    assert deep.error_percent <= shallow.error_percent


def test_result_is_a_named_tuple_with_a_wiring_description():
    result = find_optimal_combination(100.0)
    assert isinstance(result, Combination)
    assert result.network.startswith("(")
    assert "+" in result.network or "||" in result.network


def test_custom_value_sets_and_standard_series():
    assert find_optimal_combination(300.0, values=[100.0, 200.0], max_depth=2).resistance == 300.0
    assert find_optimal_combination(48.7, values=E48).resistance == 48.7
    assert find_optimal_combination(68.0, values=E12).resistance == 68.0
    assert set(E12).issubset(set(E24))
