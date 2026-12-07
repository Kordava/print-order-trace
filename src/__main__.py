"""Run the print-order trace demonstration and display a selected order."""

import argparse

from pipeline import report, simulate


def main() -> None:
    """Parse the selected order and print its trace."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("order", help="demo order number (42 or 84)")
    parser.add_argument("--drop-context", action="store_true", help="omit context during printing handoffs")
    args = parser.parse_args()
    try:
        print(report(args.order, simulate(args.drop_context)))
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
