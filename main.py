from game.game import SurvivalGame
from game.settings import VERSION


if __name__ == "__main__":
    print(f"Living in the Wild v{VERSION}")
    SurvivalGame().run()
