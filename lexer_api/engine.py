import re
from dataclasses import dataclass, asdict

@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int

LANGUAGE_RULES = {
    "c": {
        "keywords": {
            "auto", "break", "case", "char", "const", "continue", "default", "do",
            "double", "else", "enum", "extern", "float", "for", "goto", "if",
            "inline", "int", "long", "register", "restrict", "return", "short",
            "signed", "sizeof", "static", "struct", "switch", "typedef", "union",
            "unsigned", "void", "volatile", "while", "_Bool", "_Complex", "_Imaginary"
        },
        "booleans": {"true", "false"},
        "null_literals": {"NULL"},
        "comment": r"//[^\r\n]*|/\*[\s\S]*?\*/",
        "preprocessor": r"#\s*(?:include|define|undef|ifdef|ifndef|if|else|elif|endif|pragma|error|line)[^\r\n]*",
        "string": r'(?:u8|u|U|L)?"(?:\\.|[^"\\])*"',
        "char": r"(?:u8|u|U|L)?'(?:\\.|[^'\\])+'",
    },
    "cpp": {
        "keywords": {
            "alignas", "alignof", "and", "and_eq", "asm", "auto", "bitand", "bitor",
            "bool", "break", "case", "catch", "char", "char8_t", "char16_t", "char32_t",
            "class", "compl", "concept", "const", "consteval", "constexpr", "constinit",
            "const_cast", "continue", "co_await", "co_return", "co_yield", "decltype",
            "default", "delete", "do", "double", "dynamic_cast", "else", "enum",
            "explicit", "export", "extern", "float", "for", "friend", "goto", "if",
            "inline", "int", "long", "mutable", "namespace", "new", "noexcept", "not",
            "not_eq", "operator", "or", "or_eq", "private", "protected", "public",
            "register", "reinterpret_cast", "requires", "return", "short", "signed",
            "sizeof", "static", "static_assert", "static_cast", "struct", "switch",
            "template", "this", "thread_local", "throw", "try", "typedef", "typeid",
            "typename", "union", "unsigned", "using", "virtual", "void", "volatile",
            "wchar_t", "while", "xor", "xor_eq"
        },
        "booleans": {"true", "false"},
        "null_literals": {"nullptr", "NULL"},
        "comment": r"//[^\r\n]*|/\*[\s\S]*?\*/",
        "preprocessor": r"#\s*(?:include|define|undef|ifdef|ifndef|if|else|elif|endif|pragma|error|line)[^\r\n]*",
        "string": r'(?:u8|u|U|L)?R"(?P<raw_delim>[^(]*)\([\s\S]*?\)(?P=raw_delim)"|(?:u8|u|U|L)?"(?:\\.|[^"\\])*"',
        "char": r"(?:u8|u|U|L)?'(?:\\.|[^'\\])+'",
    },
    "python": {
        "keywords": {
            "and", "as", "assert", "async", "await", "break", "class", "continue",
            "def", "del", "elif", "else", "except", "finally", "for", "from",
            "global", "if", "import", "in", "is", "lambda", "nonlocal", "not",
            "or", "pass", "raise", "return", "try", "while", "with", "yield",
            "match", "case"
        },
        "booleans": {"True", "False"},
        "null_literals": {"None"},
        "comment": r"#[^\r\n]*",
        "preprocessor": r"(?!x)x",
        "string": r'(?:[rRfFbBuU]{1,2})?(?:"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')',
        "char": r"(?!x)x",
    },
}


class LexicalAnalyzer:
    def __init__(self, language: str):
        lang = language.lower().strip()
        if lang not in LANGUAGE_RULES:
            raise ValueError(f"Unsupported language '{language}'. Choose from: c, cpp, python.")
        self.language = lang
        self.rules = LANGUAGE_RULES[lang]

        reserved = "|".join(
            sorted(
                self.rules["keywords"] | self.rules["booleans"] | self.rules["null_literals"],
                key=len,
                reverse=True,
            )
        )

        patterns = [
            ("COMMENT", self.rules["comment"]),
            ("PREPROCESSOR", self.rules["preprocessor"]),
            ("STRING", self.rules["string"]),
            ("CHAR_LITERAL", self.rules["char"]),
            ("HEX_NUMBER", r"0[xX][0-9a-fA-F_]+(?:[uU][lL]{0,2}|[lL]{1,2}[uU]?)?"),
            ("BINARY_NUMBER", r"0[bB][01_]+(?:[uU][lL]{0,2}|[lL]{1,2}[uU]?)?"),
            ("OCTAL_NUMBER", r"0[oO]?[0-7_]+(?:[uU][lL]{0,2}|[lL]{1,2}[uU]?)?"),
            ("FLOAT", r"(?:\d[\d_]*\.\d[\d_]*|\.\d[\d_]*|\d[\d_]*\.)(?:[eE][+-]?\d+)?[fFlL]?|\d[\d_]*[eE][+-]?\d+[fFlL]?"),
            ("INTEGER", r"\d[\d_]*(?:[uU][lL]{0,2}|[lL]{1,2}[uU]?)?"),
            ("COMPOUND_ASSIGN", r"<<=|>>=|\*\*=|//=|\+=|-=|\*=|/=|%=|&=|\|=|\^=|:="),
            ("LOGICAL_REL_OP", r"<=>|\+\+|--|==|!=|<=|>=|&&|\|\||<<|>>|->\*|->|\.\*|::|\*\*|//|[<>!~&|^@]"),
            ("ASSIGNMENT_OP", r"="),
            ("ARITHMETIC_OP", r"[+\-*/%]"),
            ("ELLIPSIS", r"\.\.\."),
            ("DELIMITER", r"[(){}\[\],;:.\\]"),
            ("FUNCTION", rf"(?!(?:{reserved})\b)[a-zA-Z_][a-zA-Z0-9_]*[ \t]*\([^()]*\)"),
            ("IDENTIFIER", r"[a-zA-Z_][a-zA-Z0-9_]*"),
            ("NEWLINE", r"\n"),
            ("WHITESPACE", r"[ \t\r]+"),
            ("UNKNOWN", r"."),
        ]
        self.regex = re.compile("|".join(f"(?P<{name}>{pat})" for name, pat in patterns))

    def tokenize(self, code: str) -> list[dict]:
        tokens = []
        line = 1
        line_start = 0

        for match in self.regex.finditer(code):
            kind = match.lastgroup
            value = match.group()
            column = match.start() - line_start + 1

            if kind == "NEWLINE":
                line += 1
                line_start = match.end()
                continue

            if kind == "WHITESPACE":
                continue

            if kind == "IDENTIFIER":
                if value in self.rules["keywords"]:
                    kind = "KEYWORD"
                elif value in self.rules["booleans"]:
                    kind = "BOOLEAN"
                elif value in self.rules["null_literals"]:
                    kind = "NULL_LITERAL"

            tokens.append(asdict(Token(type=kind, value=value, line=line, column=column)))

            newline_count = value.count("\n")
            if newline_count > 0:
                line += newline_count
                line_start = match.start() + value.rfind("\n") + 1

        return tokens