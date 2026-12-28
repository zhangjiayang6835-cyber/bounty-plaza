import pytest
from bowling import BowlingGame

def test_gutter_game():
    """Tests a game where all rolls are 0."""
    game = BowlingGame()
    for _ in range(20):
        game.roll(0)
    assert game.score() == 0

def test_all_ones():
    """Tests a game where all rolls are 1."""
    game = BowlingGame()
    for _ in range(20):
        game.roll(1)
    assert game.score() == 20

def test_one_spare():
    """Tests a game with one spare and then a 3, followed by zeros."""
    game = BowlingGame()
    game.roll(5)
    game.roll(5) # Spare
    game.roll(3)
    for _ in range(17):
        game.roll(0)
    # 10 (spare) + 3 (bonus) + 3 (actual roll) = 16
    assert game.score() == 16

def test_one_strike():
    """Tests a game with one strike and then a 3 and 4, followed by zeros."""
    game = BowlingGame()
    game.roll(10) # Strike
    game.roll(3)
    game.roll(4)
    for _ in range(16):
        game.roll(0)
    # 10 (strike) + 3 + 4 (bonus) + 3 + 4 (actual rolls) = 24
    assert game.score() == 24

def test_perfect_game():
    """Tests a perfect game (12 strikes)."""
    game = BowlingGame()
    for _ in range(12):
        game.roll(10)
    assert game.score() == 300

def test_tenth_frame_spare():
    """Tests a spare in the 10th frame."""
    game = BowlingGame()
    for _ in range(18):
        game.roll(0)
    game.roll(5)
    game.roll(5) # Spare in 10th
    game.roll(5) # Extra roll
    assert game.score() == 15

def test_tenth_frame_strike():
    """Tests strikes in the 10th frame."""
    game = BowlingGame()
    for _ in range(18):
        game.roll(0)
    game.roll(10) # Strike in 10th
    game.roll(10) # Extra roll 1
    game.roll(10) # Extra roll 2
    assert game.score() == 30

def test_invalid_rolls():
    """Tests that invalid pin counts raise ValueError."""
    game = BowlingGame()
    with pytest.raises(ValueError):
        game.roll(11)
    with pytest.raises(ValueError):
        game.roll(-1)
