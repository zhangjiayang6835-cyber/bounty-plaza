"""
Ten-Pin Bowling Scorer Implementation.
This module provides a class to calculate the total score of a bowling game
based on standard ten-pin rules.
"""

from typing import List


class BowlingGame:
    """
    Represents a ten-pin bowling game.
    """

    def __init__(self) -> None:
        self._rolls: List[int] = []

    def roll(self, pins: int) -> None:
        """
        Records a roll.
        :param pins: Number of pins knocked down (0-10).
        """
        if not (0 <= pins <= 10):
            raise ValueError("Pins must be between 0 and 10.")
        self._rolls.append(pins)

    def score(self) -> int:
        """
        Calculates the total score of the game.
        :return: Total score.
        """
        total_score = 0
        roll_index = 0

        # A standard game consists of 10 frames
        for _ in range(10):
            if self._is_strike(roll_index):
                total_score += 10 + self._strike_bonus(roll_index)
                roll_index += 1
            elif self._is_spare(roll_index):
                total_score += 10 + self._spare_bonus(roll_index)
                roll_index += 2
            else:
                total_score += self._sum_of_balls_in_frame(roll_index)
                roll_index += 2
        
        return total_score

    def _is_strike(self, roll_index: int) -> bool:
        return self._rolls[roll_index] == 10

    def _is_spare(self, roll_index: int) -> bool:
        # Ensure we don't index out of bounds if the game is incomplete
        if roll_index + 1 < len(self._rolls):
            return self._rolls[roll_index] + self._rolls[roll_index + 1] == 10
        return False

    def _strike_bonus(self, roll_index: int) -> int:
        # Bonus for strike: next two rolls
        bonus = 0
        if roll_index + 1 < len(self._rolls):
            bonus += self._rolls[roll_index + 1]
        if roll_index + 2 < len(self._rolls):
            bonus += self._rolls[roll_index + 2]
        return bonus

    def _spare_bonus(self, roll_index: int) -> int:
        # Bonus for spare: next one roll
        if roll_index + 2 < len(self._rolls):
            return self._rolls[roll_index + 2]
        return 0

    def _sum_of_balls_in_frame(self, roll_index: int) -> int:
        frame_score = 0
        if roll_index < len(self._rolls):
            frame_score += self._rolls[roll_index]
        if roll_index + 1 < len(self._rolls):
            frame_score += self._rolls[roll_index + 1]
        return frame_score
