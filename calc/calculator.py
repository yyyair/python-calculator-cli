import ast
import operator

_BINARY_OPS: dict[type, callable] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
}

_UNARY_OPS: dict[type, callable] = {
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def evaluate(expression: str) -> float:
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError:
        raise ValueError(f"Invalid expression: {expression!r}")
    return _eval(tree.body)


def _eval(node: ast.expr) -> float:
    match node:
        case ast.Constant(value=v) if isinstance(v, (int, float)):
            return v
        case ast.BinOp(left=left, op=op, right=right):
            op_type = type(op)
            if op_type not in _BINARY_OPS:
                raise ValueError(f"Unsupported operator: {op_type.__name__}")
            lval = _eval(left)
            rval = _eval(right)
            if isinstance(op, ast.Div) and rval == 0:
                raise ZeroDivisionError("division by zero")
            if isinstance(op, ast.Mod) and rval == 0:
                raise ZeroDivisionError("division by zero")
            return _BINARY_OPS[op_type](lval, rval)
        case ast.UnaryOp(op=op, operand=operand):
            op_type = type(op)
            if op_type not in _UNARY_OPS:
                raise ValueError(f"Unsupported operator: {op_type.__name__}")
            return _UNARY_OPS[op_type](_eval(operand))
        case _:
            raise ValueError(f"Unsupported expression: {ast.dump(node)!r}")
