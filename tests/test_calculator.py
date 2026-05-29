import pytest
from calc.calculator import evaluate


class TestBasicOperations:
    def test_addition(self):
        assert evaluate("2 + 2") == 4

    def test_subtraction(self):
        assert evaluate("10 - 3") == 7

    def test_multiplication(self):
        assert evaluate("3 * 4") == 12

    def test_division(self):
        assert evaluate("10 / 2") == 5.0

    def test_power(self):
        assert evaluate("2 ** 3") == 8

    def test_modulo(self):
        assert evaluate("10 % 3") == 1

    def test_integer_constant(self):
        assert evaluate("42") == 42

    def test_float_constant(self):
        assert evaluate("3.14") == pytest.approx(3.14)


class TestOrderOfOperations:
    def test_mul_before_add(self):
        assert evaluate("2 + 2 * 3") == 8

    def test_parentheses_override(self):
        assert evaluate("(2 + 2) * 3") == 12

    def test_nested_parentheses(self):
        assert evaluate("((2 + 3) * 4) / 5") == 4.0

    def test_complex_expression(self):
        assert evaluate("(2 + 3) * (4 - 1) ** 2") == 45

    def test_power_then_mul(self):
        assert evaluate("2 * 3 ** 2") == 18


class TestUnaryOperators:
    def test_unary_minus(self):
        assert evaluate("-5") == -5

    def test_unary_minus_in_expression(self):
        assert evaluate("-5 + 3") == -2

    def test_unary_minus_multiplication(self):
        assert evaluate("-2 * 3") == -6

    def test_unary_plus(self):
        assert evaluate("+5") == 5


class TestEdgeCases:
    def test_division_produces_float(self):
        assert evaluate("1 / 3") == pytest.approx(1 / 3)

    def test_large_power(self):
        assert evaluate("2 ** 10") == 1024

    def test_zero_modulo(self):
        assert evaluate("0 % 5") == 0

    def test_whitespace_handling(self):
        assert evaluate("  2  +  2  ") == 4

    def test_chained_operations(self):
        assert evaluate("1 + 2 + 3 + 4") == 10


class TestErrorHandling:
    def test_division_by_zero(self):
        with pytest.raises(ZeroDivisionError):
            evaluate("1 / 0")

    def test_modulo_by_zero(self):
        with pytest.raises(ZeroDivisionError):
            evaluate("5 % 0")

    def test_invalid_identifier(self):
        with pytest.raises(ValueError):
            evaluate("abc + 1")

    def test_empty_string(self):
        with pytest.raises((ValueError, SyntaxError)):
            evaluate("")

    def test_invalid_syntax(self):
        with pytest.raises(ValueError):
            evaluate("2 +* 2")

    def test_string_literal_rejected(self):
        with pytest.raises(ValueError):
            evaluate("'hello'")

    def test_function_call_rejected(self):
        with pytest.raises(ValueError):
            evaluate("__import__('os')")

    def test_unsupported_bitwise_op(self):
        with pytest.raises(ValueError):
            evaluate("2 & 3")
