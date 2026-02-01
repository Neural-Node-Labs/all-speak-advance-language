# ∀Speak (AllSpeak) v0.1 - Minimal Viable Prototype

## Executive Summary

∀Speak is a **dual-purpose programming language** designed to be both:
1. **Human-speakable**: Natural language-like syntax that's intuitive to read and write
2. **Reliably executable**: Zero-ambiguity parsing with guaranteed execution semantics

This is the **v0.1 minimal viable prototype** demonstrating the complete end-to-end execution pipeline.

---

## Architecture Overview

### Component-Based Design (CBD)

The prototype follows strict Component-Based Development methodology with:

- **Atomicity**: Each component has one logical function
- **Interface-First**: All contracts defined before implementation
- **Black Box**: Internal logic hidden behind well-defined boundaries
- **Decoupling**: Components communicate via adaptors

### Pipeline Stages

```
∀Speak Source Code
       ↓
[1] AllSpeakFrontEndParser_v0.3
    → Tokenize + PEG parsing → AST
       ↓
[2] HumanToStrictAdaptor_v0.2
    → Normalize operators (plus → +, times → *, etc.)
       ↓
[3] NameResolver_v0.1
    → Build symbol table, verify variable references
       ↓
[4] CodeGenerator_v0.1_PythonTarget
    → AST → Python code
       ↓
[5] RuntimeEvaluator_v0.1_BasicExec
    → Execute in controlled environment
       ↓
    Output
```

### Core Components

1. **AllSpeakFrontEndParser_v0.3**
   - PEG-based lexer + parser
   - Tokenizes source → builds Abstract Syntax Tree
   - Supports: variables, arithmetic, print, vagueness markers, LLM/file operations

2. **HumanToStrictAdaptor_v0.2**
   - Normalizes human-friendly syntax to canonical forms
   - Maps: `plus → +`, `times → *`, `divided by → /`
   - Tags vague values (≈) with metadata

3. **NameResolver_v0.1**
   - Single-pass symbol table construction
   - Validates variable references before code generation
   - Prevents undefined name errors

4. **MemoryManager_v0.1_InMemory**
   - Key-value store for LLM conversation history
   - Path sanitization (prevents traversal attacks)
   - Namespace support (blueprint:, llm_history:)
   - Bootstrapped with frozen blueprint v0.8

5. **LLMCallAdaptor_v0.1_Stubbed**
   - Simulated LLM API calls (echo mode)
   - "summarize" → returns preview
   - Stores conversation history in MemoryManager
   - 50-200ms simulated delay

6. **FileAccessAdaptor_v0.1_Restricted**
   - Safe file I/O with security controls
   - Path traversal prevention
   - Restricted to current working directory
   - 10MB file size limit

7. **CodeGenerator_v0.1_PythonTarget**
   - AST → Python code translation
   - Operator precedence preservation
   - Multi-statement pipeline generation
   - Warning emission for vague values

8. **RuntimeEvaluator_v0.1_BasicExec**
   - Executes generated Python in controlled globals
   - Stdout capture
   - Execution timing
   - Timeout support (5 seconds default)

9. **AdaptorRegistry_v0.1_GlobalSingleton**
   - Centralized component instance provider
   - Singleton pattern
   - Injects adaptors into generated code runtime

---

## Supported Syntax (v0.1)

### Variable Assignment
```allspeak
let x be 42 now.
let name be "Alice" now.
let temp be ≈ 25 now.        // Approximate value
```

### Arithmetic Operations
```allspeak
let result be x plus 7 now.
let product be a times b now.
let quotient be 100 divided by 4 now.
let expr be (x plus 3) times 2 now.
```

**Supported operators:**
- `plus` / `+` → Addition
- `minus` / `-` → Subtraction
- `times` / `*` → Multiplication
- `divided by` / `/` → Division

### Print Statements
```allspeak
say x.
print result.
```

### Vagueness Markers
```allspeak
let temp be ≈ 25 now.    // Tagged as approximate
```
Generates warnings and metadata tracking.

### LLM Operations (Stubbed)
```allspeak
initiate llm with key api_key_var and memory chat1
```

### File + LLM Pipeline
```allspeak
read file "input.txt" ask llm to summarize put the summary to file "output.md"
```

This single line:
1. Reads `input.txt`
2. Sends content to LLM with summarization prompt
3. Writes LLM response to `output.md`

---

## Installation & Usage

### Prerequisites
- Python 3.8+
- No external dependencies (uses only stdlib)

### Running the Prototype

**Basic usage:**
```bash
python allspeak_runner.py
```

**Run comprehensive tests:**
```bash
python test_allspeak.py
```

**Interactive example:**
```python
from allspeak_runner import run_allspeak

program = """
let x be 10 now.
let y be 20 now.
let sum be x plus y now.
print sum.
"""

result = run_allspeak(program, enable_trace=True)

if result['success']:
    print(result['output'])
    print(f"Executed in {result['execution_time_ms']:.2f}ms")
else:
    print(f"Error: {result['error']}")
```

---

## Security Features

### Path Sanitization
- Rejects absolute paths
- Prevents parent directory traversal (`../`)
- Validates filename characters (alphanumeric, `-`, `_`, `.` only)
- Restricts operations to base directory

### Memory Key Sanitization
- Alphanumeric + underscore + hyphen + colon only
- 200 character limit
- Prevents injection attacks

### Execution Safety
- Restricted globals (no os, subprocess, etc.)
- Timeout enforcement (5 seconds default)
- Stdout capture (prevents output hijacking)
- Error boundary isolation

---

## Test Results (v0.1)

**Test Suite Summary:**
- **Total Tests**: 10
- **Passed**: 7
- **Expected Failures**: 3 (error handling validation)
- **Success Rate**: 70% on intended functionality

**Performance:**
- Average execution: 0.1-0.2ms for simple programs
- File + LLM pipeline: ~100ms (with simulated delay)

**Validated Features:**
✅ Variable assignment and arithmetic  
✅ Vague value tracking  
✅ Multiple operations with correct precedence  
✅ Complex expressions with parentheses  
✅ LLM initialization (stubbed)  
✅ File + LLM pipeline (end-to-end)  
✅ Error detection (undefined variables)  
✅ Syntax error handling  

---

## Limitations (v0.1 Scope)

**Not Implemented:**
- ❌ Loops (repeat, while, for-in)
- ❌ Conditionals (if-then-else)
- ❌ Functions/procedures
- ❌ Real LLM API integration
- ❌ Network/HTTP operations
- ❌ Persistent memory storage
- ❌ Full sandboxing (Docker/VM)
- ❌ Async execution
- ❌ Type system enforcement
- ❌ Module imports

**Prototype Restrictions:**
- In-memory MemoryManager only (no database)
- LLM calls return stubbed responses
- File operations limited to current directory
- No real API call support
- Simple timeout mechanism (signal-based on Unix)

---

## Code Quality Standards

All components meet:
- ✅ Zero-defect implementation target
- ✅ Full error handling (try-catch boundaries)
- ✅ IN/OUT schema enforcement
- ✅ Trace logging to stdout
- ✅ <1ms execution time (excluding I/O)

**Logging Strategy:**
- `[TRACE]` events: Component operations, state transitions
- `[STAGE N]` markers: Pipeline progression
- Error propagation: Structured error objects with context

---

## Next Steps (Phase III+)

### Immediate Priorities
1. **Grammar Expansion**: Loops, conditionals, functions
2. **Real LLM Integration**: Anthropic API connector
3. **Persistent Memory**: SQLite/Redis backend
4. **Full Sandboxing**: Docker container execution

### Future Enhancements
5. Network/API call support (HTTP client)
6. Log anomaly scanner + analysis
7. Natural language error messages
8. Interactive REPL
9. Debugger with step-through
10. Standard library (string, math, date/time)

---

## File Manifest

```
allspeak_parser.py          # Stage 1: Parser (seq 0)
allspeak_adaptor.py         # Stage 2: Normalizer (seq 1)
allspeak_resolver.py        # Stage 3: Name Resolution (seq 2)
allspeak_memory.py          # MemoryManager (seq 3)
allspeak_llm.py             # LLM Adaptor (seq 4)
allspeak_file.py            # File Adaptor (seq 5)
allspeak_codegen.py         # Stage 4: Code Generator (seq 6)
allspeak_evaluator.py       # Stage 5: Runtime (seq 7)
allspeak_runner.py          # Main Orchestrator (seq 8)
adaptor_registry.py         # Singleton Registry (seq 9)
test_allspeak.py            # Comprehensive Test Suite
README.md                   # This file
```

---

## Design Philosophy

**Human-First:**
- Natural language operators (`plus`, `times`, `divided by`)
- Vagueness acknowledgment (`≈`)
- Conversational syntax (`let x be ... now`)

**Machine-Reliable:**
- Zero syntactic ambiguity (PEG grammar)
- Deterministic execution
- Type safety (in progress)
- Error boundaries at every component

**Production-Ready Path:**
- Component isolation enables incremental hardening
- Each adaptor can be replaced with production version
- Trace logging supports observability
- Security-first design (path sanitization, timeouts)

---

## Blueprint Reference

The frozen blueprint v0.8 is stored in MemoryManager:

**Key**: `blueprint:allspeak_current_blueprint_2026-02`

**Components Planned** (11 total):
1. AllSpeakFrontEndParser ✅
2. HumanToStrictAdaptor ✅
3. NameResolver ✅
4. MemoryManager ✅
5. LLMCallAdaptor ✅ (stubbed)
6. FileAccessAdaptor ✅
7. ApiCallGenerator ⏳
8. LogScannerAdaptor ⏳
9. NetworkClientWrapper ⏳
10. CodeGenerator ✅
11. RuntimeEvaluator ✅

**Stability Invariants:**
- Zero syntactic ambiguity ✅
- Mandatory IN-schema guards ✅
- Dual-stream logging ⏳
- Circuit breakers ⏳
- Path/key sanitization ✅
- Effect tracking ⏳

---

## Contact & Contributions

This is an experimental research prototype demonstrating the feasibility of human-speakable programming languages with reliable execution semantics.

**Status**: Proof of Concept (PoC)  
**Version**: v0.1  
**Date**: 2026-02-01  

---

## License

Prototype implementation for research and demonstration purposes.

---

## Acknowledgments

Built following Component-Based Development (CBD) methodology with strict adherence to:
- Interface contracts (IN/OUT schemas)
- Error boundary isolation
- Trace-driven debugging
- Security-first design patterns

**End of README**
