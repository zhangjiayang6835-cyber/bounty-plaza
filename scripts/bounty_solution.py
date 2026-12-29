"""Optimal resistor combination calculator.

Given a target resistance, find the closest resistance that can be built
from standard E-series resistors wired in series, in parallel, or in a
mixture of both.

The search is exhaustive and therefore provably optimal for the given
limits. Every series/parallel network built from ``k`` resistors decomposes
into two smaller series/parallel networks using ``i`` and ``k - ip`
resistors, so enumerating level by level over all splits ``i + j = k``
covers every buildable circuit. Level ``k`` holds every resistance
reachable with exactly ``k`` resistors; levels are built only from levels
strictly below them.

To keep the enumeration finite, a resistance is only carried forward once
per level: if two different wirings reach the same resistance only the
first one (fewest resistors, then simplest wiring) is kept.

The module is dependency free and side-effect free: it performs no I/O,
spawns no processes and never evaluates dynamically generated code.
"""

from typing import Dict, List, NamedTuple, Sequence, Tuple

__all__ = [
    "E12",
    "E24",
    "E48",
    "Combination",
    "find_optimal_combination",
    "parallel_resistance",
    "series_resistance",
]


E12: Tuple[float, ...] = (
    10.0, 12.0, 15.0, 18.0, 22.0, 27.0,
    33.0, 39.0, 47.0, 56.0, 68.0, 82.0,
)

E24: Tuple[float, ...] = E12 + (
    11.0, 13.0, 16.0, 20.0, 24.0, 30.0,
    36.0, 43.0, 51.0, 62.0, 75.0, 91.0,
)

E48: Tuple[float, ...] = E24 + (
    10.2, 11.5, 12.1, 13.0, 13.7, 14.7,
    15.4, 16.2, 17.2, 18.2, 19.1, 20.0,
    20.5, 21.5, 22.6, 23.7, 24.9, 26.1,
    27.4, 28.7, 30.1, 31.6, 33.2, 34.8,
    36.5, 38.3, 40.2, 42.2, 44.2, 46.4,
    48.7, 51.1, 53.6, 56.2, 59.0, 61.9,
    64.9, 68.1, 71.5, 75.0, 78.7, 82.5,
)


class Combination(NamedTuple):
    """The best network found for a target resistance.

    Attributes:
        resistance: Equivalent resistance of the network, in ohms.
        error_percent: Absolute deviation from the target, in percent.
        network: Human readable wiring, e.g. ``"(82 + 18)"``.
        resistors: Number of physical resistors used by the network.
    """

    resistance: float
    error_percent: float
    network: str
    resistors: int


class _Node(NamedTuple):
    """Internal search node: a resistance and the wiring that produces it."""

    value: float
    label: str
    resistors: int


def series_resistance(first: float, second: float) -> float:
    """Return the equivalent resistance of two resistors wired in series.

    Args:
        first: Resistance of the first resistor, in ohms.
        second: Resistance of the second resistor, in ohms.
     Returns:
        The sum of both resistances, in ohms.
    """
    return first + second


def parallel_resistance(first: float, second: float) -> float:
    """Return the equivalent resistance of two resistors wired in parallel.

    Args:
        first: Resistance of the first resistor, in ohms.
        second: Resistance of the second resistor, in ohms.

    Returns:
        The parallel equivalent ``first * second / (first + second)``.
    """
    return (first * second) / (first + second)


def _format_value(value: float) -> str:
    """Render a resistance as a compact literal for wiring descriptions."""
    return f"{value:g}"


def _series_node(left: _Node, right: _Node) -> _Node:
    """Combine two nodes in series."""
    return _Node(
        value=series_resistance(left.value, right.value),
        label=f"({left.label} + {right.label})",
        resistors=left.resistors + right.resistors,
    )


def _parallel_node(left: _Node, right: _Node) -> _Node:
    """Combine two nodes in parallel."""
    return _Node(
        value=parallel_resistance(left.value, right.value),
        label=f"({left.label} || {right.label})",
        resistors=left.resistors + right.resistors,
    )


def _error_percent(achieved: float, target: float) -> float:
    """Return the absolute deviation of ``achieved`` from ``target``, in percent."""
    return abs(achieved - target) / target * 100.0


def _combine_levels(
    left_nodes: Dict[float, _Node],
    right_nodes: Dict[float, _Node],
    seen: Dict[float, _Node],
) -> Dict[float, _Node]:
    """Combine two levels into the next one, skipping already-seen resistances."""
    produced: Dict[float, _Node] = {}
    for left_node in left_nodes.values():
        for right_node in right_nodes.values():
            for candidate in (
                _series_node(left_node, right_node),
                _parallel_node(left_node, right_node),
            ):
                if candidate.value in seen:
                    continue
                seen[candidate.value] = candidate
                produced[candidate.value] = candidate
    return produced


def _reachable(values: Sequence[float], max_depth: int) -> List[_Node]:
    """Enumerate every distinct resistance reachable with at most ``max_depth`` resistors.

    Level ``k`` is built from every split ``i + j = k`` with ``i, j < k``:
    each node of level ``i`` is combined with each node of level ``j`` in
    series and in parallel. Because a series/parallel network always
    decomposes into two smaller such networks, this covers every buildable
    circuit with ``k`` resistors.

    Args:
        values: Standard resistor values to pick from, in ohms.
        max_depth: Maximum number of resistors a network may use.

    Returns:
        One node per distinct achievable resistance. A resistance that can
        be built in several ways is represented by the wiring that uses the
        fewest resistors.
    """
    ordered = sorted(values)
    levels: Dict[int, Dict[float, _Node]] = {
        1: {
            value: _Node(value=value, label=_format_value(value), resistors=1)
            for value in ordered
        }
    }
    seen: Dict[float, _Node] = dict(levels[1])
    result: List[_Node] = list(levels[1].values())

    for depth in range(2, max_depth + 1):
        next_level: Dict[float, _Node] = {}
        for left_count in range(1, depth):
            right_count = depth - left_count
            if left_count > right_count:
                # symmetric: swapping the two operands yields the same set
                continue
            left_nodes = levels.get(left_count)
            right_nodes = levels.get(right_count)
            if not left_nodes or not right_nodes:
                continue
            next_level.update(_combine_levels(left_nodes, right_nodes, seen))
        if not next_level:
            break
        result.extend(next_level.values())
        levels[depth] = next_level

    return result


def find_optimal_combination(
    target: float,
    values: Sequence[float] = E24,
    max_depth: int = 3,
) -> Combination:
    """Find the closest achievable resistance to ``target``.

    The search is exhaustive: every series/parallel network built from
    ``values`` using at most ``max_depth`` resistors is considered, so the
    returned combination is optimal for those limits.

    Args:
        target: Desired resistance, in ohms. Must be strictly positive.
        values: Standard resistor values to pick from, in ohms.
        max_depth: Maximum number of resistors a network max use.

    Returns:
        The best =class:`Combination` found. Ties are broken in favour of
        the network that uses fewer resistors.

    Raises:
        ValueError: If ``target`` is not positive, ``values`` is empty or
            holds a non-positive entry, or ``max_depth`` is below one.
    """
    if target <= 0:
        raise ValueError("target resistance must be strictly positive")
    if max_depth < 1:
        raise ValueError("max_depth must be at least 1")
    if not values:
        raise ValueError("at least one standard resistor value is required")
    if any(value <= 0 for value in values):
        raise ValueError("standard resistor values must be strictly positive")

    candidates = _reachable(values, max_depth)
    best = min(candidates, key=lambda node: (_error_percent(node.value, target), node.resistors))

    return Combination(
        resistance=best.value,
        error_percent=_error_percent(best.value, target),
        network=best.label,
        resistors=best.resistors,
    )


def main() -> None:
    """Print the closest combination for a handful of targets."""
    for target in (100.0, 47.0, 220.0, 8.0):
        result = find_optimal_combination(target)
        print(
            f"target {target:g} ohm -> {result.resistance:g} ohm "
            f"({result.network}, {result.error_percent:.4f}% error, "
            f"{result.resistors} resistor(s))"
        )


if __name__ == "__main__":
    main()
