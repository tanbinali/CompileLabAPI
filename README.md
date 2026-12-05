# Multi-Language Lexical Analyzer — Backend

A stateless Django REST Framework (DRF) API that tokenizes **C**, **C++**, and **Python** source code into structured JSON token streams with exact line and column coordinates. Built as **Stage 01** of a modular compiler construction pipeline, designed for straightforward expansion into a **Syntax Analyzer (Parser)** and downstream compilation stages.

---

## Features

- **Multi-Language Tokenization:** Dedicated lexical rules for **C**, **C++**, and **Python** (keywords, booleans, null literals, comments, preprocessor directives, and string/character formats).
- **Rich Literal & Operator Support:**
  - Single-line (`//`, `#`) and multi-line (`/* ... */`, `""" ... """`) comments/docstrings.
  - C/C++ raw string literals (`R"(...)"`), character literals (`'a'`), and numeric type suffixes (`3.14f`, `100ULL`, `0x1F`).
  - Python f-strings, underscores in numeric literals (`1_000`), and operators (`:=`, `**`, `//`, `@`).
  - C/C++ compound assignments, pointer/scope operators (`->`, `::`, `<=>`), and variadic ellipsis (`...`).
- **Exact Position Tracking:** Calculates 1-based `line` and `column` indices for every token (including accurate line increments across multi-line blocks and CRLF normalization).
- **Token Summary Analytics:** Automatically returns total token count and per-category frequency counts alongside the token array.
- **Interactive DRF Browsable API:** Uses `GenericAPIView` with a configured serializer to provide an HTML test form (`language` dropdown + multi-line `code` textarea) directly in the browser.

---

## Tech Stack

- **Language:** Python 3.10+
- **Framework:** Django & Django REST Framework (DRF)
- **CORS:** `django-cors-headers`

---

## Project Structure

```text
Lexical Analyzer/
├── manage.py
├── config/
│   ├── settings.py        # Installed apps (rest_framework, corsheaders, lexer_api) & CORS config
│   └── urls.py            # Root URL routing (/admin/, /api/)
└── lexer_api/
    ├── engine.py          # Core LexicalAnalyzer class & language-specific regex rules
    ├── serializers.py     # Request validation & DRF HTML form field configuration
    ├── views.py           # TokenizeView (POST /api/tokenize/)
    ├── urls.py            # App URL routing
    └── models.py          # Reserved for optional persistence/history

```

---

## Getting Started

### Prerequisites

* **Python** 3.10 or higher
* `pip` and `venv`

### Installation & Setup

1. Create and activate a virtual environment:
```powershell
python -m venv .venv
.\.venv\Scripts\activate

```


2. Install required packages:
```powershell
pip install django djangorestframework django-cors-headers

```


3. Start the development server:
```powershell
python manage.py runserver

```


4. Access the API or DRF Browsable Form at:
```text
[http://127.0.0.1:8000/api/tokenize/](http://127.0.0.1:8000/api/tokenize/)

```



---

## API Reference

### `POST /api/tokenize/`

Tokenizes submitted source code for the selected programming language.

#### Request Body (`application/json`)

| Field | Type | Required | Allowed Values | Description |
| --- | --- | --- | --- | --- |
| `language` | `string` | Yes | `"c"`, `"cpp"`, `"python"` | Target programming language |
| `code` | `string` | Yes | Non-empty source text | Source code to analyze |

**Example Request:**

```json
{
  "language": "cpp",
  "code": "#include <iostream>\nint main() {\n    auto msg = R\"(Hello)\";\n    return 0;\n}"
}

```

#### Response (`200 OK`)

```json
{
  "language": "cpp",
  "total_tokens": 14,
  "summary": {
    "PREPROCESSOR": 1,
    "KEYWORD": 3,
    "IDENTIFIER": 2,
    "DELIMITER": 6,
    "ASSIGNMENT_OP": 1,
    "STRING": 1,
    "INTEGER": 1
  },
  "tokens": [
    {
      "type": "PREPROCESSOR",
      "value": "#include <iostream>",
      "line": 1,
      "column": 1
    },
    {
      "type": "KEYWORD",
      "value": "int",
      "line": 2,
      "column": 1
    }
  ]
}

```

#### Error Response (`400 Bad Request`)

Returned when `language` is unsupported or `code` is empty:

```json
{
  "code": [
    "This field may not be blank."
  ]
}

```

---

## Roadmap

* [x] **Stage 01 — Lexical Analyzer:** Regex-based multi-language tokenizer (`lexer_api/engine.py`).
* [ ] **Stage 02 — Syntax Analyzer:** Recursive-descent parser (`parser.py`) consuming `Token(type, value, line, column)` streams to build an Abstract Syntax Tree (AST) and emit Python `INDENT`/`DEDENT` tokens.
* [ ] **Stages 03–06:** Semantic analyzer, Intermediate Representation (IR), optimization passes, and machine code generation.

---

## Author

Developed by **MD. Tanbin Ali** — [Portfolio](https://mdtanbinali-portfolio.vercel.app)

```

```