import argparse
import sys

from .calculator import evaluate
from .history import add_entry, clear_history, load_history


def _format_result(value: float) -> str:
    if isinstance(value, float) and value.is_integer() and abs(value) < 1e15:
        return str(int(value))
    return str(value)


def _print_history() -> None:
    history = load_history()
    if not history:
        print("No history found.")
        return
    for i, entry in enumerate(history, 1):
        print(f"{i}. {entry['expression']} = {entry['result']}")


def _run_expression(expression: str) -> int:
    try:
        result = evaluate(expression)
        add_entry(expression, result)
        print(_format_result(result))
        return 0
    except ZeroDivisionError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def _repl() -> None:
    print("Calculator REPL — type 'quit' or 'exit' to quit, 'history' to show history")
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not line:
            continue
        if line in ("quit", "exit"):
            break
        if line == "history":
            _print_history()
            continue
        if line == "clear-history":
            clear_history()
            print("History cleared.")
            continue

        try:
            result = evaluate(line)
            add_entry(line, result)
            print(_format_result(result))
        except ZeroDivisionError as e:
            print(f"Error: {e}")
        except ValueError as e:
            print(f"Error: {e}")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="calc",
        description="Command-line calculator with history",
    )
    parser.add_argument("expression", nargs="?", help="Expression to evaluate")
    parser.add_argument("--history", action="store_true", help="Show last 10 calculations")
    parser.add_argument("--clear-history", action="store_true", help="Clear calculation history")

    args = parser.parse_args()

    if args.clear_history:
        clear_history()
        print("History cleared.")
        return

    if args.history:
        _print_history()
        return

    if args.expression is not None:
        sys.exit(_run_expression(args.expression))
    else:
        _repl()
