"""Calculator MCP server.

Safely evaluates mathematical expressions using AST parsing.
Never uses eval() or exec().
"""

import ast
import operator
from typing import Any
from utils.logger import get_logger

logger = get_logger(__name__)

_SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _eval_node(node: ast.AST) -> float | int:
    """Recursively evaluate an AST node.

    Only allows numbers and safe math operators.

    Args:
        node: An AST node from ast.parse().

    Returns:
        Computed numeric result.

    Raises:
        ValueError: If the expression contains unsupported operations.
    """
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)

    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value

    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in _SAFE_OPERATORS:
            raise ValueError(f"Unsupported operator: {op_type.__name__}")
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        op_func = _SAFE_OPERATORS[op_type]
        if op_type is ast.Div and right == 0:
            raise ValueError("Division by zero")
        if op_type is ast.Pow and right > 100:
            raise ValueError("Exponent too large (max 100)")
        return op_func(left, right)

    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in _SAFE_OPERATORS:
            raise ValueError(f"Unsupported unary operator: {op_type.__name__}")
        operand = _eval_node(node.operand)
        return _SAFE_OPERATORS[op_type](operand)

    raise ValueError(
        f"Unsupported expression element: {type(node).__name__}"
    )


def evaluate(expression: str) -> dict[str, Any]:
    """Safely evaluate a mathematical expression.

    Args:
        expression: A math expression string (e.g., '2 + 3 * 4').

    Returns:
        Dict with 'expression' and 'result' keys.

    Raises:
        ValueError: If expression is invalid or unsafe.
    """
    expression = expression.strip()
    if not expression:
        raise ValueError("Empty expression")

    logger.info("Evaluating expression: %s", expression)

    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as e:
        raise ValueError(f"Invalid expression: {e}") from e

    result = _eval_node(tree)

    return {
        "expression": expression,
        "result": result,
    }
