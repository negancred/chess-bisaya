import random


class Character:

    def __init__(
        self,
        name,
        description,
        elo_min,
        elo_max,
        depth,
        randomness,
        aggression
    ):

        self.name = name
        self.description = description
        self.elo_min = elo_min
        self.elo_max = elo_max

        # ENGINE SETTINGS
        self.depth = depth
        self.randomness = randomness
        self.aggression = aggression


CHARACTERS = {

    "Paul": Character(
        "Paul",
        "The positional guy",
        1000,
        1500,
        depth=2,
        randomness=20,
        aggression=0.3
    ),

    "CJ": Character(
        "CJ",
        "The aggressive guy",
        2400,
        2800,
        depth=4,
        randomness=5,
        aggression=1.0
    ),

    "Miss S": Character(
        "Miss S",
        "A prodigy",
        1800,
        2200,
        depth=3,
        randomness=10,
        aggression=2.5
    ),

    "Kimmy": Character(
        "Kimmy",
        "The newbie",
        500,
        800,
        depth=1,
        randomness=60,
        aggression=0.1
    ),

    "Angelo": Character(
        "Angelo",
        "THE CHESS GOD",
        9999999,
        9999999,
        depth=4,
        randomness=2,
        aggression=2.0
    )
}