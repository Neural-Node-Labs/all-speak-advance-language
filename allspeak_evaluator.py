"""
RuntimeEvaluator_v0.1_BasicExec
Identity: Execute generated Python code in controlled environment

IN-Schema: { python_code: str, timeout_seconds: int? }
OUT-Schema: { success: bool, output: str, execution_time_ms: float, error: dict? }
Error-Schema: { exception_type: str, message: str, traceback: str }
"""

import io
import sys
import time
import traceback
from typing import Dict, Any, Optional
import signal
from contextlib import contextmanager


class TimeoutException(Exception):
    """Custom exception for timeout"""
    pass


@contextmanager
def timeout_context(seconds: int):
    """Context manager for timeout (Unix-based systems)"""
    def timeout_handler(signum, frame):
        raise TimeoutException(f"Execution timeout after {seconds} seconds")
    
    # Try to use signal-based timeout (Unix/Linux/Mac)
    try:
        old_handler = signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(seconds)
        try:
            yield
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old_handler)
    except (AttributeError, ValueError):
        # signal.SIGALRM not available (Windows)
        # Fallback to simple time check (not perfect but better than nothing)
        yield


class RuntimeEvaluator:
    """Evaluates generated Python code safely"""
    
    DEFAULT_TIMEOUT = 5  # seconds
    
    def __init__(self):
        self.adaptor_registry = None
    
    def set_adaptor_registry(self, registry):
        """Set the adaptor registry for code execution"""
        self.adaptor_registry = registry
    
    def evaluate(self, python_code: str, timeout_seconds: Optional[int] = None) -> Dict[str, Any]:
        """
        Execute Python code in controlled environment
        
        IN-Schema: { python_code: str, timeout_seconds: int? }
        OUT-Schema: { success: bool, output: str, execution_time_ms: float, error: dict? }
        """
        try:
            # Trace: eval_start
            print(f"[TRACE] eval_start: Executing {len(python_code)} chars of code", flush=True)
            
            timeout = timeout_seconds or self.DEFAULT_TIMEOUT
            
            # Capture stdout
            stdout_capture = io.StringIO()
            original_stdout = sys.stdout
            
            # Prepare execution globals
            exec_globals = self._prepare_globals()
            exec_locals = {}
            
            # Measure execution time
            start_time = time.perf_counter()
            
            try:
                # Redirect stdout
                sys.stdout = stdout_capture
                
                # Execute with timeout
                with timeout_context(timeout):
                    exec(python_code, exec_globals, exec_locals)
                
                # Restore stdout
                sys.stdout = original_stdout
                
                end_time = time.perf_counter()
                execution_time_ms = (end_time - start_time) * 1000
                
                # Get captured output
                output = stdout_capture.getvalue()
                
                # Trace: code_executed
                print(f"[TRACE] code_executed: {execution_time_ms:.2f}ms", flush=True)
                
                # Trace: eval_complete
                print(f"[TRACE] eval_complete: Success", flush=True)
                
                return {
                    "success": True,
                    "output": output,
                    "execution_time_ms": execution_time_ms,
                    "error": None
                }
                
            finally:
                # Always restore stdout
                sys.stdout = original_stdout
            
        except TimeoutException as e:
            # Trace: timeout_triggered
            print(f"[TRACE] timeout_triggered: {str(e)}", flush=True)
            
            return {
                "success": False,
                "output": stdout_capture.getvalue(),
                "execution_time_ms": timeout * 1000,
                "error": {
                    "exception_type": "TimeoutError",
                    "message": str(e),
                    "traceback": traceback.format_exc()
                }
            }
            
        except SyntaxError as e:
            # Syntax error in generated code
            print(f"[TRACE] eval_error: SyntaxError", flush=True)
            
            return {
                "success": False,
                "output": "",
                "execution_time_ms": 0,
                "error": {
                    "exception_type": "SyntaxError",
                    "message": f"Syntax error at line {e.lineno}: {e.msg}",
                    "traceback": traceback.format_exc()
                }
            }
            
        except NameError as e:
            # Undefined name
            print(f"[TRACE] eval_error: NameError", flush=True)
            
            return {
                "success": False,
                "output": stdout_capture.getvalue(),
                "execution_time_ms": 0,
                "error": {
                    "exception_type": "NameError",
                    "message": str(e),
                    "traceback": traceback.format_exc()
                }
            }
            
        except Exception as e:
            # Generic execution error
            print(f"[TRACE] eval_error: {type(e).__name__}", flush=True)
            
            return {
                "success": False,
                "output": stdout_capture.getvalue(),
                "execution_time_ms": 0,
                "error": {
                    "exception_type": type(e).__name__,
                    "message": str(e),
                    "traceback": traceback.format_exc()
                }
            }
    
    def _prepare_globals(self) -> Dict[str, Any]:
        """Prepare global namespace for code execution"""
        # Import adaptor registry
        if self.adaptor_registry:
            from adaptor_registry import llm_adaptor, file_adaptor, memory_manager
            
            exec_globals = {
                '__builtins__': __builtins__,
                'llm_adaptor': llm_adaptor,
                'file_adaptor': file_adaptor,
                'memory_manager': memory_manager,
                'print': print,  # Allow print
                'len': len,
                'str': str,
                'int': int,
                'float': float,
                'range': range,
                'list': list,
                'dict': dict,
                'set': set,
            }
        else:
            # Minimal globals if no registry
            exec_globals = {
                '__builtins__': __builtins__,
                'print': print,
            }
        
        return exec_globals


# Module-level convenience function
def evaluate_code(python_code: str, timeout_seconds: Optional[int] = None) -> Dict[str, Any]:
    """Convenience function for code evaluation"""
    evaluator = RuntimeEvaluator()
    return evaluator.evaluate(python_code, timeout_seconds)


if __name__ == "__main__":
    # Test cases
    evaluator = RuntimeEvaluator()
    
    print("=== Test 1: Simple Print ===")
    code1 = """
x = 42
print(x + 7)
"""
    result = evaluator.evaluate(code1)
    print(f"Success: {result['success']}")
    print(f"Output: {result['output']}")
    print(f"Time: {result['execution_time_ms']:.2f}ms")
    
    print("\n=== Test 2: Syntax Error ===")
    code2 = """
x = 42
print(x +
"""
    result = evaluator.evaluate(code2)
    print(f"Success: {result['success']}")
    if result['error']:
        print(f"Error: {result['error']['exception_type']}: {result['error']['message']}")
    
    print("\n=== Test 3: Runtime Error ===")
    code3 = """
x = 42
print(y)  # Undefined variable
"""
    result = evaluator.evaluate(code3)
    print(f"Success: {result['success']}")
    if result['error']:
        print(f"Error: {result['error']['exception_type']}: {result['error']['message']}")
    
    print("\n=== Test 4: Timeout (if on Unix) ===")
    code4 = """
import time
time.sleep(10)
"""
    result = evaluator.evaluate(code4, timeout_seconds=1)
    print(f"Success: {result['success']}")
    if result['error']:
        print(f"Error: {result['error']['exception_type']}: {result['error']['message']}")
