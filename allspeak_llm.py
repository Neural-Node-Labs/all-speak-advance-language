"""
LLMCallAdaptor_v0.1_Stubbed
Identity: Simulate LLM API calls for prototype (echo mode)

IN-Schema: { prompt: str, memory_key: str?, api_key: str?, parameters: dict? }
OUT-Schema: { response: str, token_count: int, success: bool }
Error-Schema: { code: str, message: str, http_status: int? }
"""

import time
import random
from typing import Dict, Any, Optional
from datetime import datetime


class LLMCallAdaptor:
    """Stubbed LLM call adaptor for prototype testing"""
    
    def __init__(self, memory_manager=None):
        self.memory_manager = memory_manager
        self.call_count = 0
    
    def call(self, prompt: str, memory_key: Optional[str] = None, 
             api_key: Optional[str] = None, parameters: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Execute stubbed LLM call
        
        IN-Schema: { prompt: str, memory_key: str?, api_key: str?, parameters: dict? }
        OUT-Schema: { response: str, token_count: int, success: bool }
        """
        try:
            self.call_count += 1
            
            # Trace: llm_call_start
            print(f"[TRACE] llm_call_start: Call #{self.call_count}, prompt length: {len(prompt)}", flush=True)
            
            # Check for memory key and load history
            conversation_history = []
            if memory_key and self.memory_manager:
                # Trace: memory_lookup
                print(f"[TRACE] memory_lookup: Loading history from '{memory_key}'", flush=True)
                
                history_result = self.memory_manager.execute('get', memory_key, namespace='llm_history')
                if history_result['success']:
                    conversation_history = history_result['data']
                    if not isinstance(conversation_history, list):
                        conversation_history = []
            
            # Simulate processing delay
            delay = random.uniform(0.05, 0.2)
            time.sleep(delay)
            
            # Generate stubbed response
            response = self._generate_stub_response(prompt)
            
            # Calculate token count (simple approximation)
            token_count = len(prompt.split()) + len(response.split())
            
            # Trace: llm_response_generated
            print(f"[TRACE] llm_response_generated: {len(response)} chars, ~{token_count} tokens", flush=True)
            
            # Store in memory if key provided
            if memory_key and self.memory_manager:
                conversation_entry = {
                    "timestamp": datetime.now().isoformat(),
                    "prompt": prompt,
                    "response": response,
                    "token_count": token_count
                }
                
                # Append to history
                conversation_history.append(conversation_entry)
                
                # Store updated history
                store_result = self.memory_manager.execute(
                    'set', 
                    memory_key, 
                    conversation_history,
                    namespace='llm_history'
                )
                
                if not store_result['success']:
                    print(f"[TRACE] memory_store_warning: Failed to store history: {store_result['error']}", flush=True)
            
            # Trace: llm_call_complete
            print(f"[TRACE] llm_call_complete: Call #{self.call_count} finished", flush=True)
            
            return {
                "response": response,
                "token_count": token_count,
                "success": True,
                "call_id": self.call_count,
                "model": "stub-echo-v0.1"
            }
            
        except Exception as e:
            # Failure map: catch errors
            print(f"[TRACE] llm_call_error: {str(e)}", flush=True)
            return {
                "response": "",
                "token_count": 0,
                "success": False,
                "error": {
                    "code": "LLM_CALL_FAILED",
                    "message": f"LLM call failed: {str(e)}",
                    "http_status": None
                }
            }
    
    def _generate_stub_response(self, prompt: str) -> str:
        """Generate stubbed response based on prompt content"""
        prompt_lower = prompt.lower()
        
        # Check for summarize request
        if 'summarize' in prompt_lower or 'summary' in prompt_lower:
            # Return summary of first 50 characters
            content_preview = prompt[:50].strip()
            return f"SUMMARY: {content_preview}..."
        
        # Check for question
        if '?' in prompt:
            return f"LLM_RESPONSE: That's an interesting question. Based on the context: '{prompt[:30]}...', here's my analysis: [stubbed answer]"
        
        # Check for analysis request
        if 'analyze' in prompt_lower or 'explain' in prompt_lower:
            return f"ANALYSIS: {prompt[:40]}... [detailed stubbed analysis]"
        
        # Default echo response
        return f"LLM_ECHO: {prompt}"
    
    def init(self, api_key: str, memory_key: str) -> Dict[str, Any]:
        """
        Initialize LLM with API key and memory context
        
        This is called by generated code when executing: 
        'initiate llm with key <api_key> and memory <memory_key>'
        """
        try:
            print(f"[TRACE] llm_init: api_key='{api_key}', memory_key='{memory_key}'", flush=True)
            
            # In stub mode, just validate and acknowledge
            if not api_key:
                return {
                    "success": False,
                    "error": {
                        "code": "INVALID_API_KEY",
                        "message": "API key is required"
                    }
                }
            
            if not memory_key:
                return {
                    "success": False,
                    "error": {
                        "code": "INVALID_MEMORY_KEY",
                        "message": "Memory key is required"
                    }
                }
            
            # Initialize empty history if needed
            if self.memory_manager:
                history_result = self.memory_manager.execute('get', memory_key, namespace='llm_history')
                if not history_result['success']:
                    # Create new history
                    self.memory_manager.execute('set', memory_key, [], namespace='llm_history')
            
            return {
                "success": True,
                "api_key": api_key[:8] + "...",  # Masked for security
                "memory_key": memory_key,
                "initialized": True
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": {
                    "code": "INIT_FAILED",
                    "message": str(e)
                }
            }


# Module-level function for convenience
def create_llm_adaptor(memory_manager=None) -> LLMCallAdaptor:
    """Factory function to create LLM adaptor"""
    return LLMCallAdaptor(memory_manager)


if __name__ == "__main__":
    # Test cases
    from allspeak_memory import MemoryManager
    
    mm = MemoryManager()
    llm = LLMCallAdaptor(mm)
    
    print("\n=== Test 1: Simple Echo ===")
    result = llm.call("Hello, how are you?")
    print(result)
    
    print("\n=== Test 2: Summarize Request ===")
    result = llm.call("Please summarize this long document about machine learning and neural networks...")
    print(result)
    
    print("\n=== Test 3: With Memory ===")
    llm.init("test_api_key_123", "chat_session_1")
    result1 = llm.call("What is Python?", memory_key="chat_session_1")
    print(result1)
    
    result2 = llm.call("Tell me more about that", memory_key="chat_session_1")
    print(result2)
    
    print("\n=== Test 4: Check Memory History ===")
    history = mm.execute('get', 'chat_session_1', namespace='llm_history')
    print(f"History entries: {len(history['data']) if history['success'] else 0}")
