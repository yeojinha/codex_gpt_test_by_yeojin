from app.services.bracket import build_single_elimination_pairs, next_power_of_two


def test_next_power_of_two():
    assert next_power_of_two(1) == 1
    assert next_power_of_two(3) == 4
    assert next_power_of_two(9) == 16


def test_build_pairs_with_bye():
    pairs = build_single_elimination_pairs([1, 2, 3])
    assert pairs == [(1, 2), (3, None)]
