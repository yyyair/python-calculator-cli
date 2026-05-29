import json
import pytest
from unittest.mock import patch
from click.testing import CliRunner

import calc.history as history_module
import calc.cli as cli_module
from calc.cli import main


@pytest.fixture(autouse=True)
def temp_history(tmp_path, monkeypatch):
    fake_file = tmp_path / ".calc_history"
    monkeypatch.setattr(history_module, "HISTORY_FILE", fake_file)
    yield fake_file


def run(*args):
    """Run main() via subprocess-style invocation using sys.argv patching."""
    import sys
    from io import StringIO
    from contextlib import redirect_stdout, redirect_stderr

    out = StringIO()
    err = StringIO()
    exit_code = 0

    with patch("sys.argv", ["calc", *args]):
        with redirect_stdout(out), redirect_stderr(err):
            try:
                main()
            except SystemExit as e:
                exit_code = e.code if isinstance(e.code, int) else 1

    return out.getvalue(), err.getvalue(), exit_code


class TestExpressionEvaluation:
    def test_simple_addition(self):
        out, err, code = run("2 + 2")
        assert out.strip() == "4"
        assert code == 0

    def test_order_of_operations(self):
        out, err, code = run("2 + 2 * 3")
        assert out.strip() == "8"

    def test_power_operator(self):
        out, err, code = run("2 ** 8")
        assert out.strip() == "256"

    def test_modulo_operator(self):
        out, err, code = run("10 % 3")
        assert out.strip() == "1"

    def test_parentheses(self):
        out, err, code = run("(2 + 3) * 4")
        assert out.strip() == "20"

    def test_float_result(self):
        out, err, code = run("1 / 3")
        assert "0.333" in out

    def test_whole_division_shown_as_int(self):
        out, err, code = run("10 / 2")
        assert out.strip() == "5"


class TestErrorHandling:
    def test_division_by_zero(self):
        out, err, code = run("1 / 0")
        assert code == 1
        assert "Error" in err

    def test_invalid_expression(self):
        out, err, code = run("abc + 1")
        assert code == 1
        assert "Error" in err

    def test_unsafe_expression_rejected(self):
        out, err, code = run("__import__('os')")
        assert code == 1


class TestHistory:
    def test_history_empty_initially(self):
        out, err, code = run("--history")
        assert "No history found" in out
        assert code == 0

    def test_expression_saved_to_history(self, temp_history):
        run("5 + 5")
        out, err, code = run("--history")
        assert "5 + 5" in out
        assert "10" in out

    def test_history_shows_last_10(self, temp_history):
        for i in range(12):
            run(f"{i} + 0")
        out, err, code = run("--history")
        lines = [l for l in out.strip().splitlines() if l]
        assert len(lines) == 10
        # first two entries (0+0, 1+0) should have been trimmed; 2+0 is oldest kept
        assert "1. 2 + 0" in out

    def test_clear_history(self, temp_history):
        run("1 + 1")
        out, err, code = run("--clear-history")
        assert "cleared" in out.lower()
        assert not temp_history.exists()

    def test_clear_history_then_empty(self, temp_history):
        run("1 + 1")
        run("--clear-history")
        out, err, code = run("--history")
        assert "No history found" in out


class TestREPL:
    def test_repl_evaluates_expression(self, temp_history):
        with patch("builtins.input", side_effect=["2 + 2", "exit"]):
            out, err, code = run()
        assert "4" in out

    def test_repl_handles_division_by_zero(self, temp_history):
        with patch("builtins.input", side_effect=["1 / 0", "exit"]):
            out, err, code = run()
        assert "Error" in out

    def test_repl_shows_history(self, temp_history):
        run("3 * 3")
        with patch("builtins.input", side_effect=["history", "exit"]):
            out, err, code = run()
        assert "3 * 3" in out

    def test_repl_exits_on_eof(self, temp_history):
        with patch("builtins.input", side_effect=EOFError):
            out, err, code = run()
        assert code == 0

    def test_repl_exits_on_keyboard_interrupt(self, temp_history):
        with patch("builtins.input", side_effect=KeyboardInterrupt):
            out, err, code = run()
        assert code == 0

    def test_repl_ignores_blank_lines(self, temp_history):
        with patch("builtins.input", side_effect=["", "1+1", "quit"]):
            out, err, code = run()
        assert "2" in out

    def test_repl_clear_history(self, temp_history):
        run("5+5")
        with patch("builtins.input", side_effect=["clear-history", "history", "exit"]):
            out, err, code = run()
        assert "cleared" in out.lower()
        assert "No history found" in out
