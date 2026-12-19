"""CO7095 Software Code Review Tool - entry point.

Launches the text menu. There is no GUI and no database by design: the
assignment brief asks for backend functionality only, with persistence in a
serialised text file.
"""

from cli.menu import run


def main() -> None:
    """Hand control to the menu loop.

    `run()` takes its console as arguments and defaults them to the real pair,
    so this is the one place in the program where `input` and `print` are
    actually bound - which is what keeps every other function in the project a
    function of its arguments.
    """
    run()


if __name__ == "__main__":
    main()
