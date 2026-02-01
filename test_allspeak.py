"""
AllSpeak v0.1 Prototype - Comprehensive Test Suite & Demonstration

This file demonstrates all supported features of the minimal viable prototype.
"""

import json
from allspeak_runner import run_allspeak


def print_result(test_name: str, result: dict):
    """Pretty print test results"""
    print(f"\n{'='*70}")
    print(f"TEST: {test_name}")
    print(f"{'='*70}")
    print(f"Success: {result['success']}")
    
    if result['success']:
        print(f"\nOutput:")
        print(result['output'])
        print(f"\nExecution Time: {result['execution_time_ms']:.2f}ms")
        
        if result.get('warnings'):
            print(f"\nWarnings:")
            for warning in result['warnings']:
                print(f"  ⚠ {warning}")
    else:
        print(f"\nError Details:")
        print(f"  Stage: {result['error']['stage']}")
        print(f"  Component: {result['error']['component']}")
        
        if 'errors' in result['error']['details']:
            print(f"  Errors:")
            for error in result['error']['details']['errors']:
                print(f"    - Line {error.get('line', '?')}: {error.get('message', 'Unknown error')}")
        
        if 'error' in result['error']['details']:
            err = result['error']['details']['error']
            print(f"  {err.get('exception_type', 'Error')}: {err.get('message', 'Unknown')}")
    
    if result.get('generated_code'):
        print(f"\nGenerated Python Code:")
        print("-" * 70)
        print(result['generated_code'])
    
    print()


def run_all_tests():
    """Run all test cases"""
    
    print(f"\n{'#'*70}")
    print("# AllSpeak v0.1 Prototype - Test Suite")
    print(f"{'#'*70}\n")
    
    # Test 1: Basic variable assignment and arithmetic
    test1 = """
let x be 42 now.
say x plus 7.
"""
    result1 = run_allspeak(test1, enable_trace=True)
    print_result("Basic Assignment and Arithmetic", result1)
    
    # Test 2: Vague value (approximate)
    test2 = """
let temp be ≈ 25 now.
print temp.
"""
    result2 = run_allspeak(test2, enable_trace=True)
    print_result("Vague Value (Approximate)", result2)
    
    # Test 3: Multiple variables and operations
    test3 = """
let a be 10 now.
let b be 20 now.
let c be a plus b now.
print c times 2.
"""
    result3 = run_allspeak(test3, enable_trace=True)
    print_result("Multiple Variables and Operations", result3)
    
    # Test 4: Complex expression
    test4 = """
let x be 5 now.
let y be 3 now.
let result be x times y plus 10 divided by 2 now.
print result.
"""
    result4 = run_allspeak(test4, enable_trace=True)
    print_result("Complex Expression", result4)
    
    # Test 5: LLM initialization (stubbed)
    test5 = """
initiate llm with key my_api_key and memory session_1
"""
    result5 = run_allspeak(test5, enable_trace=True)
    print_result("LLM Initialization (Stubbed)", result5)
    
    # Test 6: File + LLM pipeline (stubbed, will fail without actual files)
    test6 = """
read file "test_input.txt" ask llm to summarize put the summary to file "test_output.md"
"""
    result6 = run_allspeak(test6, enable_trace=True)
    print_result("File + LLM Pipeline (Stubbed)", result6)
    
    # Test 7: Error case - undefined variable
    test7 = """
let x be 42 now.
print y.
"""
    result7 = run_allspeak(test7, enable_trace=True)
    print_result("Error: Undefined Variable", result7)
    
    # Test 8: Error case - syntax error
    test8 = """
let x be now.
"""
    result8 = run_allspeak(test8, enable_trace=True)
    print_result("Error: Syntax Error", result8)
    
    # Test 9: Parentheses in expressions
    test9 = """
let x be 5 now.
let y be (x plus 3) times 2 now.
print y.
"""
    result9 = run_allspeak(test9, enable_trace=True)
    print_result("Parentheses in Expressions", result9)
    
    # Test 10: Division operation
    test10 = """
let x be 100 now.
let y be x divided by 4 now.
print y.
"""
    result10 = run_allspeak(test10, enable_trace=True)
    print_result("Division Operation", result10)
    
    # Summary
    print(f"\n{'#'*70}")
    print("# Test Summary")
    print(f"{'#'*70}\n")
    
    results = [result1, result2, result3, result4, result5, result6, 
               result7, result8, result9, result10]
    
    passed = sum(1 for r in results if r['success'])
    failed = len(results) - passed
    
    print(f"Total Tests: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(passed/len(results)*100):.1f}%")
    
    # Note about expected failures
    print(f"\nNote: Tests 6, 7, and 8 are expected to fail (testing error handling)")


def demo_real_file_pipeline():
    """Demonstrate real file + LLM pipeline with actual file creation"""
    
    print(f"\n{'#'*70}")
    print("# BONUS DEMO: Real File + LLM Pipeline")
    print(f"{'#'*70}\n")
    
    # Create a test input file
    from allspeak_file import FileAccessAdaptor
    
    file_adaptor = FileAccessAdaptor()
    
    # Write test content
    test_content = """
Machine learning is a subset of artificial intelligence that focuses on 
enabling computers to learn from data without being explicitly programmed.
It uses algorithms to identify patterns and make predictions.
"""
    
    write_result = file_adaptor.execute('write', 'ml_intro.txt', test_content)
    
    if write_result['success']:
        print(f"✓ Created test file: ml_intro.txt")
        
        # Now run the pipeline
        pipeline_program = """
read file "ml_intro.txt" ask llm to summarize put the summary to file "ml_summary.md"
"""
        
        print(f"\nRunning AllSpeak program:")
        print(pipeline_program)
        
        result = run_allspeak(pipeline_program, enable_trace=True)
        print_result("File + LLM Pipeline with Real Files", result)
        
        # Read the output file
        if result['success']:
            read_result = file_adaptor.execute('read', 'ml_summary.md')
            if read_result['success']:
                print(f"\n✓ Summary file created successfully!")
                print(f"\nSummary content:")
                print(f"{'-'*70}")
                print(read_result['data'])
                print(f"{'-'*70}")
    else:
        print(f"✗ Failed to create test file: {write_result['error']}")


if __name__ == "__main__":
    # Run all standard tests
    run_all_tests()
    
    # Run bonus demo
    demo_real_file_pipeline()
    
    print(f"\n{'#'*70}")
    print("# AllSpeak v0.1 Prototype Test Suite Complete")
    print(f"{'#'*70}\n")
    
    print("\nNext Steps:")
    print("  1. Expand grammar to support loops, conditionals, functions")
    print("  2. Implement real LLM API integration")
    print("  3. Add persistent memory backend")
    print("  4. Implement full sandboxing")
    print("  5. Add network/API call support")
    print("  6. Comprehensive error recovery")
