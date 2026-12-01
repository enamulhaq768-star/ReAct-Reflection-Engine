import ast, operator

ALLOWED = {ast.Add: operator.add, ast.Sub: operator.sub,
           ast.Mult: operator.mul, ast.Div: operator.truediv,
           ast.Pow: operator.pow, ast.USub: operator.neg}

def safe_calculate(expr):
    try:
        expr = expr.replace("%", "/100*").replace("of", "*")
        if len(expr) > 100:
            return {"status": "error", "error_type": "limit", "message": "Too long"}
        tree = ast.parse(expr, mode='eval')
        result = eval_node(tree.body)
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return {"status": "success", "result": result}
    except ZeroDivisionError:
        return {"status": "error", "error_type": "division_by_zero", "message": "Division by zero"}
    except Exception as e:
        return {"status": "error", "error_type": "syntax", "message": str(e)}

def eval_node(node):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in ALLOWED:
        return ALLOWED[type(node.op)](eval_node(node.left), eval_node(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in ALLOWED:
        return ALLOWED[type(node.op)](eval_node(node.operand))
    raise ValueError("Unsupported")