"""Small safe arithmetic expression evaluator for user-editable formulas.

Supported: numeric constants, named variables, + - * / // % **, unary +/- and
abs(), min(), max(), round(). No attribute access, indexing, imports or Python eval.
"""
from __future__ import annotations

import ast
import math
import operator
from typing import Mapping

from .inputs import MAX_ABS_INPUT

_BINOPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
           ast.Mod: operator.mod, ast.Pow: operator.pow}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_FUNCS = {"abs": abs, "min": min, "max": max, "round": round}


class FormulaError(ValueError):
    """Formula syntax, safety or evaluation error."""


def _checked_number(value: object, description: str) -> float:
    """Coerce a result to a finite supported float, rejecting complex/huge values."""
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as err:
        raise FormulaError(f"{description} is not a supported real number") from err
    if not math.isfinite(result) or abs(result) > MAX_ABS_INPUT:
        raise FormulaError(f"{description} is outside the supported finite range")
    return result


def evaluate_formula(expression: str, variables: Mapping[str, float]) -> float:
    try:
        tree = ast.parse(expression, mode="eval")
    except (SyntaxError, ValueError) as err:
        raise FormulaError(f"Invalid formula: {err}") from err

    def visit(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return _checked_number(node.value, "Formula value")
        if isinstance(node, ast.Name):
            if node.id not in variables:
                raise FormulaError(f"Unknown variable: {node.id}")
            return _checked_number(variables[node.id], f"Variable {node.id}")
        if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 12:
                raise FormulaError("Exponent magnitude is limited to 12")
            try:
                result = _BINOPS[type(node.op)](left, right)
            except (ArithmeticError, OverflowError, TypeError) as err:
                raise FormulaError(str(err)) from err
            return _checked_number(result, "Formula result")
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
            try:
                result = _UNARY[type(node.op)](visit(node.operand))
            except (ArithmeticError, OverflowError, TypeError) as err:
                raise FormulaError(str(err)) from err
            return _checked_number(result, "Formula result")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCS and not node.keywords:
            args = [visit(arg) for arg in node.args]
            if node.func.id == "round" and len(args) == 2:
                try:
                    args[1] = int(args[1])
                except (TypeError, ValueError, OverflowError) as err:
                    raise FormulaError("round() precision must be a supported integer") from err
            try:
                result = _FUNCS[node.func.id](*args)
            except (TypeError, ValueError, ArithmeticError, OverflowError) as err:
                raise FormulaError(str(err)) from err
            return _checked_number(result, "Formula result")
        raise FormulaError(f"Unsupported formula element: {type(node).__name__}")

    return visit(tree)
