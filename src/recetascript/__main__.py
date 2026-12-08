"""Permite ejecutar la CLI con `python -m recetascript`."""
import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
