from math import ceil, log2


def next_power_of_two(n: int) -> int:
    if n <= 1:
        return 1
    return 1 << ceil(log2(n))


def build_single_elimination_pairs(participant_ids: list[int]) -> list[tuple[int | None, int | None]]:
    size = next_power_of_two(len(participant_ids))
    padded = participant_ids + [None] * (size - len(participant_ids))
    pairs: list[tuple[int | None, int | None]] = []
    for i in range(0, len(padded), 2):
        pairs.append((padded[i], padded[i + 1]))
    return pairs
