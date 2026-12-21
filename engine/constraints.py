"""Optional Python source requirements. Never execute submitted code here."""
import ast


SYNTAX = {
    'if': ((ast.If, ast.IfExp), 'Use an if statement or conditional expression.'),
    'for': ((ast.For, ast.AsyncFor, ast.comprehension), 'Use a for loop or a comprehension.'),
    'while': (ast.While, 'Use a while loop.'),
    'try': (ast.Try, 'Handle errors with a try statement.'),
    'with': ((ast.With, ast.AsyncWith), 'Use a with statement to manage the resource.'),
    'yield': ((ast.Yield, ast.YieldFrom), 'Use yield in a generator.'),
}
FUNCTION = (ast.FunctionDef, ast.AsyncFunctionDef)


def recursive(function):
    pending = list(function.body)
    while pending:
        node = pending.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            continue
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == function.name:
            return True
        pending.extend(ast.iter_child_nodes(node))
    return False


def requirements(rules):
    """Build the same instructions for the mission and grading feedback."""
    if rules.keys() - {'require', 'function', 'method', 'forbid_builtins'}:
        raise ValueError('Unknown Python constraint')
    for keyword in rules.get('require', []):
        if keyword == 'recursion':
            yield 'Define a function that calls itself directly.', lambda nodes: any(
                recursive(n) for n in nodes if isinstance(n, FUNCTION))
        else:
            kind, message = SYNTAX[keyword]
            yield message, lambda nodes, kind=kind: any(isinstance(n, kind) for n in nodes)
    if 'function' in rules:
        name = rules['function']
        yield f'Define the function {name}.', lambda nodes: any(
            isinstance(n, FUNCTION) and n.name == name for n in nodes)
    if 'method' in rules:
        cls, method = rules['method'].split('.')
        yield f'Define {method} in class {cls}.', lambda nodes: any(
            isinstance(n, ast.ClassDef) and n.name == cls and any(
                isinstance(m, FUNCTION) and m.name == method for m in n.body) for n in nodes)
    for builtin in rules.get('forbid_builtins', []):
        yield f'Avoid calling {builtin}().', lambda nodes, name=builtin: not any(
            isinstance(n, ast.Call) and (isinstance(n.func, ast.Name) and n.func.id == name or
                isinstance(n.func, ast.Attribute) and n.func.attr == name and
                isinstance(n.func.value, ast.Name) and n.func.value.id == 'builtins')
            for n in nodes)


def check_python(code, rules):
    try:
        nodes = list(ast.walk(ast.parse(code)))
    except (SyntaxError, ValueError, RecursionError):
        return ['Check the Python syntax and nesting before submitting.']
    return [message for message, check in requirements(rules) if not check(nodes)]
