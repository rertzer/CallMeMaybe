from enum import Enum


class Position(Enum):
    FIRST = "first"
    MIDDLE = "middle"
    LAST = "last"


def get_position(index: int, length: int) -> Position:
    if index == 0:
        position = Position.FIRST
    elif index == length - 1:
        position = Position.LAST
    else:
        position = Position.MIDDLE
    return position
