import re

# List of keywords in your language - added 'use'
KEYWORDS = {
    "program", "function", "end", "print", "set", "input", 
    "if", "then", "while", "do", "call", "use"
}

# Token types
TOKEN_TYPES = {
    "KEYWORD", "IDENTIFIER", "NUMBER", "STRING", "OPERATOR", "LPAREN", "RPAREN", "EQUAL", "COMMA", "UNKNOWN"
}

def tokenize_line(line):
    # Remove comments starting with # or //
    line = re.sub(r"(#|//).*", "", line)
    line = line.strip()
    if not line:
        return []

    tokens = []

    # Match strings first
    string_matches = list(re.finditer(r'"[^"]*"', line))
    # We store spans to replace strings with spaces for tokenizing other parts
    replaced_spans = []
    for match in string_matches:
        start, end = match.span()
        tokens.append(("STRING", match.group()))
        replaced_spans.append((start, end))

    # Replace string spans with spaces to avoid tokenizing inside strings
    line_as_list = list(line)
    for start, end in replaced_spans:
        for i in range(start, end):
            line_as_list[i] = ' '
    line_without_strings = "".join(line_as_list)

    # Tokenize remaining parts
    # Added comma ',' and kept multi-char operators
    words = re.findall(r"==|!=|<=|>=|[A-Za-z_]\w*|[0-9]+|[<>=+\-*/(),=]", line_without_strings)

    for word in words:
        if word in KEYWORDS:
            tokens.append(("KEYWORD", word))
        elif re.match(r"^[0-9]+$", word):
            tokens.append(("NUMBER", word))
        elif re.match(r"^[A-Za-z_]\w*$", word):
            tokens.append(("IDENTIFIER", word))
        elif word in "+-*/><":
            tokens.append(("OPERATOR", word))
        elif word == "=":
            tokens.append(("EQUAL", word))
        elif word == "(":
            tokens.append(("LPAREN", word))
        elif word == ")":
            tokens.append(("RPAREN", word))
        elif word == ",":
            tokens.append(("COMMA", word))
        else:
            tokens.append(("UNKNOWN", word))

    return tokens

def tokenize(code):
    all_tokens = []
    lines = code.strip().split("\n")
    for line in lines:
        tokens = tokenize_line(line)
        if tokens:
            all_tokens.append(tokens)
    return all_tokens
