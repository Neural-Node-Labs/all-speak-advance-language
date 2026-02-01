# ∀Speak Quick Start Guide

## 5-Minute Introduction

### Example 1: Hello World (AllSpeak Style)

```allspeak
let greeting be "Hello, AllSpeak!" now.
say greeting.
```

**Output:**
```
Hello, AllSpeak!
```

---

### Example 2: Basic Arithmetic

```allspeak
let x be 10 now.
let y be 32 now.
let answer be x plus y now.
print answer.
```

**Output:**
```
42.0
```

---

### Example 3: Approximate Values

```allspeak
let room_temp be ≈ 72 now.
let celsius be (room_temp minus 32) times 5 divided by 9 now.
say celsius.
```

**Output:**
```
22.22...
```

**Note:** The `≈` symbol marks the value as approximate, generating warnings.

---

### Example 4: Complex Expression

```allspeak
let a be 5 now.
let b be 3 now.
let c be 2 now.
let result be a times (b plus c) now.
print result.
```

**Output:**
```
25.0
```

---

### Example 5: File + LLM Pipeline

```allspeak
read file "document.txt" ask llm to summarize put the summary to file "summary.md"
```

**What happens:**
1. Reads content from `document.txt`
2. Sends to LLM with "Please summarize: [content]"
3. Writes LLM response to `summary.md`

**Note:** In v0.1, LLM is stubbed and returns echo/preview responses.

---

## Running Your First Program

### Method 1: Python Script

Create `my_program.py`:

```python
from allspeak_runner import run_allspeak

program = """
let x be 10 now.
let y be 20 now.
let sum be x plus y now.
say sum.
"""

result = run_allspeak(program, enable_trace=True)

if result['success']:
    print("✓ Success!")
    print(f"Output: {result['output']}")
    print(f"Time: {result['execution_time_ms']:.2f}ms")
else:
    print("✗ Error!")
    print(f"Stage: {result['error']['stage']}")
    print(f"Details: {result['error']['details']}")
```

Run:
```bash
python my_program.py
```

---

### Method 2: Interactive Python

```python
>>> from allspeak_runner import run_allspeak
>>> 
>>> result = run_allspeak("let x be 42 now.\nprint x.")
>>> print(result['output'])
42.0
```

---

## Understanding the Output

### Success Response
```python
{
    "success": True,
    "output": "42.0\n",
    "generated_code": "...",  # (if enable_trace=True)
    "execution_time_ms": 0.15,
    "warnings": [],
    "error": None
}
```

### Error Response
```python
{
    "success": False,
    "output": "",
    "error": {
        "stage": "name_resolution",
        "component": "NameResolver",
        "details": {
            "errors": [
                {
                    "variable": "y",
                    "line": 2,
                    "message": "Undefined variable: 'y'"
                }
            ]
        }
    }
}
```

---

## Grammar Reference

### Variable Declaration
```allspeak
let <identifier> be <expression> now.
```

Examples:
```allspeak
let x be 42 now.
let name be "Alice" now.
let pi be ≈ 3.14 now.
```

---

### Expressions

**Literals:**
- Numbers: `42`, `3.14`
- Strings: `"hello"`
- Approximate: `≈ 25`

**Binary Operators:**
- Addition: `x plus y` or `x + y`
- Subtraction: `x minus y` or `x - y`
- Multiplication: `x times y` or `x * y`
- Division: `x divided by y` or `x / y`

**Parentheses:**
```allspeak
let result be (x plus 5) times 2 now.
```

---

### Print Statements
```allspeak
say <expression>.
print <expression>.
```

Both forms are equivalent. Examples:
```allspeak
say x.
print x plus 7.
say (a times b).
```

---

### LLM Operations

**Initialize:**
```allspeak
initiate llm with key <api_key_var> and memory <memory_key>
```

**File Pipeline:**
```allspeak
read file "<input>" ask llm to summarize put the summary to file "<output>"
```

---

## Common Pitfalls

### ❌ Missing "now"
```allspeak
let x be 42.  // ERROR!
```

✅ **Correct:**
```allspeak
let x be 42 now.
```

---

### ❌ Using Undefined Variables
```allspeak
let x be 42 now.
print y.  // ERROR: y is undefined
```

✅ **Correct:**
```allspeak
let x be 42 now.
let y be x plus 10 now.
print y.
```

---

### ❌ Invalid Operator Spacing
```allspeak
let x be 10dividedby2 now.  // ERROR!
```

✅ **Correct:**
```allspeak
let x be 10 divided by 2 now.
```

---

## Debugging Tips

### Enable Trace Logging
```python
result = run_allspeak(program, enable_trace=True)

# View generated Python code
if result.get('generated_code'):
    print(result['generated_code'])

# View trace log
if result.get('trace_log'):
    for event in result['trace_log']:
        print(f"{event['event']}: {event['data']}")
```

### Check Warnings
```python
if result.get('warnings'):
    for warning in result['warnings']:
        print(f"⚠ {warning}")
```

---

## Performance Tips

- **Simple programs**: < 1ms execution
- **File I/O**: ~10-100ms depending on file size
- **LLM calls** (stubbed): 50-200ms simulated delay
- **Timeout**: Default 5 seconds (configurable)

Set custom timeout:
```python
result = run_allspeak(program, timeout_seconds=10)
```

---

## Next Examples to Try

### Calculator
```allspeak
let fahrenheit be 98.6 now.
let celsius be (fahrenheit minus 32) times 5 divided by 9 now.
print celsius.
```

### Multiple Calculations
```allspeak
let radius be 5 now.
let pi be ≈ 3.14159 now.
let area be pi times radius times radius now.
let circumference be 2 times pi times radius now.
say area.
say circumference.
```

---

## Getting Help

### Error Messages
AllSpeak provides detailed error messages with:
- **Stage**: Which pipeline stage failed
- **Component**: Which component encountered the error
- **Line number**: Where the error occurred
- **Description**: What went wrong

### Test Suite
Run the comprehensive test suite to see all features:
```bash
python test_allspeak.py
```

This runs 10+ tests demonstrating all supported features.

---

## What's NOT Supported (v0.1)

- ❌ Loops (for, while, repeat)
- ❌ Conditionals (if-then-else)
- ❌ Functions
- ❌ Lists/Arrays
- ❌ Real LLM API calls
- ❌ Network requests
- ❌ Database access
- ❌ User input (console)

These features are planned for future versions.

---

## Ready to Build?

Start with simple programs and gradually add complexity:

1. **Week 1**: Variables and arithmetic
2. **Week 2**: File operations
3. **Week 3**: LLM integration (once implemented)
4. **Week 4**: Complex pipelines

Happy coding in ∀Speak! 🚀
