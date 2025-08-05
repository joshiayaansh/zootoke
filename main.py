from zootoke.tokenizer import tokenize
import os

# Cache for loaded libraries so we don't reload repeatedly
_loaded_libs = set()

def load_library(libname, functions):
    if libname in _loaded_libs:
        return  # Already loaded

    lib_path = os.path.join("packages", libname)
    if not os.path.isdir(lib_path):
        print(f"Warning: Library '{libname}' not found in packages/")
        return

    for filename in os.listdir(lib_path):
        if filename.endswith(".ztk"):
            filepath = os.path.join(lib_path, filename)
            with open(filepath, "r") as f:
                lib_code = f.read()
            lib_functions = parse_functions(lib_code)
            functions.update(lib_functions)

    _loaded_libs.add(libname)

def parse_functions(code):
    token_lines = tokenize(code)
    functions = {}
    current_func = None
    body = []

    for line_tokens in token_lines:
        if not line_tokens:
            continue

        first_token = line_tokens[0]

        if first_token[1] == "function":
            current_func = line_tokens[1][1]
            body = []
        elif first_token[1] == "end" and line_tokens[1][1] == "function":
            functions[current_func] = body
            current_func = None
        elif current_func:
            body.append(line_tokens)

    return functions


def run_code(code):
    token_lines = tokenize(code)
    functions = {}
    used_libs = set()
    current_func = None
    body = []

    # First pass: separate functions and find 'use' libs
    for line_tokens in token_lines:
        if not line_tokens:
            continue

        first_token = line_tokens[0]

        if first_token[1] == "use":
            libname = line_tokens[1][1]
            used_libs.add(libname)
        elif first_token[1] == "function":
            current_func = line_tokens[1][1]
            body = []
        elif first_token[1] == "end" and line_tokens[1][1] == "function":
            functions[current_func] = body
            current_func = None
        elif current_func:
            body.append(line_tokens)

    # Load all used libs (and their functions)
    for lib in used_libs:
        load_library(lib, functions)

    if "main" in functions:
        execute_function("main", functions, {})
    else:
        print("error: no main() function found")


def evaluate_expression(tokens, variables):
    expr = ""
    for t_type, value in tokens:
        if t_type == "IDENTIFIER" and value in variables:
            expr += str(variables[value])
        elif t_type in {"NUMBER", "OPERATOR", "STRING"}:
            expr += str(value)
        else:
            expr += value
    try:
        return eval(expr)
    except Exception as e:
        print(f"error evaluating expression: {expr} -> {e}")
        return None


def execute_function(name, functions, parent_scope):
    variables = parent_scope.copy()
    i = 0
    body = functions[name]

    while i < len(body):
        tokens = body[i]
        if not tokens:
            i += 1
            continue

        keyword = tokens[0][1]

        if keyword == "print":
            to_print = tokens[1:]
            result = evaluate_expression(to_print, variables)
            if result is not None:
                print(result)

        elif keyword == "set":
            var_name = tokens[1][1]
            expr_tokens = tokens[3:]  # skip set var = ...
            value = evaluate_expression(expr_tokens, variables)
            variables[var_name] = value

        elif keyword == "input":
            var_name = tokens[1][1]
            user_input = input(f"{var_name}: ")
            variables[var_name] = user_input

        elif keyword == "if":
            condition_tokens = []
            for t in tokens[1:]:
                if t[1] == "then":
                    break
                condition_tokens.append(t)
            condition = evaluate_expression(condition_tokens, variables)
            if not condition:
                i += 1  # skip next line if condition is false

        elif keyword == "while":
            condition_tokens = []
            for t in tokens[1:]:
                if t[1] == "do":
                    break
                condition_tokens.append(t)
            loop_start = i + 1
            loop_body = []
            while i + 1 < len(body) and not (body[i + 1][0][1] == "end" and body[i + 1][1][1] == "while"):
                loop_body.append(body[i + 1])
                i += 1

            while evaluate_expression(condition_tokens, variables):
                for loop_line in loop_body:
                    execute_line(loop_line, variables, functions)

        elif keyword == "call":
            func_name = tokens[1][1]
            if func_name in functions:
                execute_function(func_name, functions, variables)
            else:
                print(f"error: function '{func_name}' not found")

        i += 1


def execute_line(tokens, variables, functions):
    if not tokens:
        return

    keyword = tokens[0][1]

    if keyword == "print":
        result = evaluate_expression(tokens[1:], variables)
        if result is not None:
            print(result)

    elif keyword == "set":
        var_name = tokens[1][1]
        expr_tokens = tokens[3:]  # skip set var = ...
        value = evaluate_expression(expr_tokens, variables)
        variables[var_name] = value

    elif keyword == "call":
        func_name = tokens[1][1]
        if func_name in functions:
            execute_function(func_name, functions, variables)
        else:
            print(f"error: function '{func_name}' not found")
