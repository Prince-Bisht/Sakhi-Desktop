
import ast
import math
import operator
import re


MAX_EXPRESSION_LENGTH = 200
MAX_NODES = 64
MAX_VALUE = 10 ** 15


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow
}


UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg
}


def validate_number(value):

    if type(value) not in (int, float):
        raise ValueError("Unsupported value")

    if not math.isfinite(value):
        raise ValueError("Non-finite result")

    if abs(value) > MAX_VALUE:
        raise ValueError("Value exceeds safe limit")

    return value


def evaluate_node(node):

    if isinstance(node, ast.Constant):

        return validate_number(node.value)

    if isinstance(node, ast.BinOp):

        operation = OPERATORS.get(
            type(node.op)
        )

        if operation is None:
            raise ValueError("Unsupported operator")

        left = evaluate_node(node.left)
        right = evaluate_node(node.right)

        if isinstance(node.op, ast.Pow):

            if abs(right) > 12:
                raise ValueError("Exponent too large")

        result = operation(left, right)

        return validate_number(result)

    if isinstance(node, ast.UnaryOp):

        operation = UNARY_OPERATORS.get(
            type(node.op)
        )

        if operation is None:
            raise ValueError("Unsupported operator")

        result = operation(
            evaluate_node(node.operand)
        )

        return validate_number(result)

    raise ValueError("Unsupported expression")


def try_local_calculation(message: str):

    expression = message.strip().lower()

    expression = re.sub(
        r"^(what is|calculate|solve)\s+",
        "",
        expression
    )

    expression = expression.rstrip("?").strip()

    expression = expression.replace("×", "*")
    expression = expression.replace("÷", "/")
    expression = expression.replace("−", "-")

    if not expression:
        return None

    if len(expression) > MAX_EXPRESSION_LENGTH:
        return None

    if not re.fullmatch(
        r"[0-9+\-*/%.()\s]+",
        expression
    ):
        return None

    try:

        tree = ast.parse(
            expression,
            mode="eval"
        )

        if len(list(ast.walk(tree))) > MAX_NODES:
            return None

        result = evaluate_node(tree.body)

        if isinstance(result, float):

            if result.is_integer():
                result = int(result)

        return {
            "success": True,
            "provider": "Sakhi Local",
            "model": "deterministic-calculator",
            "answer": str(result),
            "category": "mathematics",
            "local_execution": True,
            "verified": True,
            "verification_method": "local_arithmetic",
            "usage": {
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0
            }
        }

    except (
        SyntaxError,
        ValueError,
        TypeError,
        ArithmeticError,
        RecursionError
    ):

        return None
