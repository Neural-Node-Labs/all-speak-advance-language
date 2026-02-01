"""
AllSpeakMiniPrototypeRunner_v0.1_MainOrchestrator
Identity: Top-level orchestrator wiring all components into end-to-end execution pipeline

IN-Schema: { program_text: str, enable_trace: bool?, timeout_seconds: int? }
OUT-Schema: { success: bool, output: str, generated_code: str?, execution_time_ms: float?, error: dict?, trace_log: list[dict]? }
Error-Schema: { stage: str, component: str, details: dict }
"""

from typing import Dict, Any, Optional, List
import json


# Import all components
from allspeak_parser import AllSpeakFrontEndParser
from allspeak_adaptor import HumanToStrictAdaptor
from allspeak_resolver import NameResolver
from allspeak_codegen import CodeGenerator
from allspeak_evaluator import RuntimeEvaluator
from adaptor_registry import get_registry


class AllSpeakMiniPrototypeRunner:
    """Main orchestrator for ∀Speak prototype execution"""
    
    def __init__(self):
        # Initialize pipeline components
        self.parser = AllSpeakFrontEndParser()
        self.adaptor = HumanToStrictAdaptor()
        self.resolver = NameResolver()
        self.codegen = CodeGenerator()
        self.evaluator = RuntimeEvaluator()
        
        # Get adaptor registry
        self.registry = get_registry()
        
        # Set registry in evaluator
        self.evaluator.set_adaptor_registry(self.registry)
        
        # Trace log
        self.trace_log: List[Dict] = []
    
    def run(self, program_text: str, enable_trace: bool = False, 
            timeout_seconds: Optional[int] = None) -> Dict[str, Any]:
        """
        Execute ∀Speak program end-to-end
        
        IN-Schema: { program_text: str, enable_trace: bool?, timeout_seconds: int? }
        OUT-Schema: { success: bool, output: str, generated_code: str?, execution_time_ms: float?, error: dict?, trace_log: list[dict]? }
        """
        try:
            # Trace: pipeline_start
            self._log_trace("pipeline_start", {"program_length": len(program_text)})
            print(f"\n{'='*60}")
            print(f"[TRACE] pipeline_start: Processing ∀Speak program")
            print(f"{'='*60}\n")
            
            # Stage 1: Parse
            self._log_trace("stage_transition", {"stage": "parsing"})
            print(f"[STAGE 1] Parsing...")
            parse_result = self.parser.parse(program_text)
            
            if not parse_result['success']:
                return self._error_response(
                    stage="parsing",
                    component="AllSpeakFrontEndParser",
                    details=parse_result,
                    enable_trace=enable_trace
                )
            
            ast = parse_result['ast']
            print(f"[STAGE 1] ✓ Parsed successfully ({len(ast['statements'])} statements)")
            
            # Stage 2: Normalize
            self._log_trace("stage_transition", {"stage": "normalization"})
            print(f"\n[STAGE 2] Normalizing...")
            normalize_result = self.adaptor.normalize(ast)
            
            if not normalize_result['success']:
                return self._error_response(
                    stage="normalization",
                    component="HumanToStrictAdaptor",
                    details=normalize_result,
                    enable_trace=enable_trace
                )
            
            normalized_ast = normalize_result['normalized_ast']
            print(f"[STAGE 2] ✓ Normalized successfully")
            
            # Stage 3: Resolve names
            self._log_trace("stage_transition", {"stage": "name_resolution"})
            print(f"\n[STAGE 3] Resolving names...")
            resolve_result = self.resolver.resolve(normalized_ast)
            
            if not resolve_result['success']:
                return self._error_response(
                    stage="name_resolution",
                    component="NameResolver",
                    details=resolve_result,
                    enable_trace=enable_trace
                )
            
            resolved_ast = resolve_result['resolved_ast']
            symbol_table = resolve_result['symbol_table']
            print(f"[STAGE 3] ✓ Resolved successfully ({len(symbol_table)} symbols)")
            
            # Stage 4: Generate code
            self._log_trace("stage_transition", {"stage": "code_generation"})
            print(f"\n[STAGE 4] Generating Python code...")
            codegen_result = self.codegen.generate(resolved_ast, symbol_table)
            
            if not codegen_result['success']:
                return self._error_response(
                    stage="code_generation",
                    component="CodeGenerator",
                    details=codegen_result,
                    enable_trace=enable_trace
                )
            
            python_code = codegen_result['python_code']
            warnings = codegen_result.get('warnings', [])
            print(f"[STAGE 4] ✓ Generated {len(python_code)} chars of Python code")
            if warnings:
                print(f"[STAGE 4] ⚠ Warnings: {len(warnings)}")
                for warning in warnings:
                    print(f"  - {warning}")
            
            # Stage 5: Evaluate
            self._log_trace("stage_transition", {"stage": "evaluation"})
            print(f"\n[STAGE 5] Executing code...")
            eval_result = self.evaluator.evaluate(python_code, timeout_seconds)
            
            if not eval_result['success']:
                return self._error_response(
                    stage="evaluation",
                    component="RuntimeEvaluator",
                    details=eval_result,
                    enable_trace=enable_trace,
                    generated_code=python_code
                )
            
            output = eval_result['output']
            execution_time_ms = eval_result['execution_time_ms']
            print(f"[STAGE 5] ✓ Executed in {execution_time_ms:.2f}ms")
            
            # Trace: pipeline_complete
            self._log_trace("pipeline_complete", {
                "execution_time_ms": execution_time_ms,
                "output_length": len(output)
            })
            
            print(f"\n{'='*60}")
            print(f"[TRACE] pipeline_complete: Success")
            print(f"{'='*60}\n")
            
            # Build success response
            response = {
                "success": True,
                "output": output,
                "generated_code": python_code if enable_trace else None,
                "execution_time_ms": execution_time_ms,
                "warnings": warnings,
                "error": None
            }
            
            if enable_trace:
                response["trace_log"] = self.trace_log
            
            return response
            
        except Exception as e:
            # Trace: pipeline_failed
            self._log_trace("pipeline_failed", {"error": str(e)})
            print(f"\n[TRACE] pipeline_failed: {str(e)}")
            
            return {
                "success": False,
                "output": "",
                "generated_code": None,
                "execution_time_ms": 0,
                "error": {
                    "stage": "unknown",
                    "component": "AllSpeakMiniPrototypeRunner",
                    "details": {
                        "message": f"Pipeline failure: {str(e)}",
                        "exception_type": type(e).__name__
                    }
                },
                "trace_log": self.trace_log if enable_trace else None
            }
    
    def _error_response(self, stage: str, component: str, details: Dict, 
                       enable_trace: bool, generated_code: Optional[str] = None) -> Dict[str, Any]:
        """Build error response"""
        # Trace: pipeline_failed
        self._log_trace("pipeline_failed", {
            "stage": stage,
            "component": component
        })
        
        print(f"\n[ERROR] Pipeline failed at stage: {stage}")
        print(f"[ERROR] Component: {component}")
        
        return {
            "success": False,
            "output": details.get('output', ''),
            "generated_code": generated_code,
            "execution_time_ms": details.get('execution_time_ms', 0),
            "error": {
                "stage": stage,
                "component": component,
                "details": details
            },
            "trace_log": self.trace_log if enable_trace else None
        }
    
    def _log_trace(self, event: str, data: Dict):
        """Log trace event"""
        self.trace_log.append({
            "event": event,
            "data": data
        })


# Module-level convenience function
def run_allspeak(program_text: str, enable_trace: bool = False, 
                 timeout_seconds: Optional[int] = None) -> Dict[str, Any]:
    """Convenience function to run ∀Speak program"""
    runner = AllSpeakMiniPrototypeRunner()
    return runner.run(program_text, enable_trace, timeout_seconds)


if __name__ == "__main__":
    # Test programs
    test_programs = [
        # Test 1: Simple variable and print
        """
let x be 42 now.
say x plus 7.
""",
        
        # Test 2: Vague value
        """
let temp be ≈ 25 now.
print temp.
""",
        
        # Test 3: Multiple operations
        """
let a be 10 now.
let b be 20 now.
let c be a plus b now.
print c times 2.
""",
        
        # Test 4: LLM initialization (stubbed)
        """
initiate llm with key api_key_var and memory chat1
""",
    ]
    
    for i, program in enumerate(test_programs, 1):
        print(f"\n\n{'#'*70}")
        print(f"# TEST {i}")
        print(f"{'#'*70}")
        print(f"\n{program.strip()}\n")
        
        result = run_allspeak(program, enable_trace=True)
        
        print(f"\n{'='*60}")
        print("RESULT:")
        print(f"{'='*60}")
        print(f"Success: {result['success']}")
        
        if result['success']:
            print(f"Output:\n{result['output']}")
            print(f"Execution Time: {result['execution_time_ms']:.2f}ms")
            if result.get('warnings'):
                print(f"Warnings: {result['warnings']}")
        else:
            print(f"Error Stage: {result['error']['stage']}")
            print(f"Component: {result['error']['component']}")
            print(f"Details: {json.dumps(result['error']['details'], indent=2)}")
        
        if result.get('generated_code'):
            print(f"\nGenerated Code:\n{'-'*60}")
            print(result['generated_code'])
