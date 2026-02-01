"""
MemoryManager_v0.1_InMemory
Identity: Provide persistent key-value storage for LLM conversation state and blueprint snapshots

IN-Schema: { operation: str ('get'|'set'|'delete'|'list'), key: str, value: any?, namespace: str? }
OUT-Schema: { success: bool, data: any?, error: dict? }
Error-Schema: { key: str, message: str, code: str }
"""

import re
from typing import Dict, Any, Optional, List


class MemoryManager:
    """In-memory key-value store for LLM state and blueprints"""
    
    def __init__(self):
        self.store: Dict[str, Any] = {}
        self._initialize_blueprint()
    
    def _initialize_blueprint(self):
        """Bootstrap with frozen blueprint v0.8"""
        blueprint_key = "blueprint:allspeak_current_blueprint_2026-02"
        blueprint_content = {
            "version": "v0.8",
            "name": "∀Speak (All-speak)",
            "purpose": "dual-purpose human-speakable + reliably executable programming language",
            "components": [
                "AllSpeakFrontEndParser",
                "HumanToStrictAdaptor",
                "ASTBuilder + NameResolver + EffectTracker",
                "MemoryManager",
                "LLMCallAdaptor",
                "FileAccessAdaptor",
                "ApiCallGenerator",
                "LogScannerAdaptor",
                "NetworkClientWrapper",
                "CodeGenerator",
                "RuntimeEvaluator + Sandbox"
            ],
            "grammar_features": [
                "variable assignment (let...be...now)",
                "print/say statements",
                "vagueness markers (≈)",
                "loops (repeat, while, for-in)",
                "console input (ask)",
                "LLM invocation (ask llm)",
                "HTTP operations (get, calling api)",
                "memory init (initiate llm with key and memory)",
                "file + LLM pipeline",
                "log anomaly scan"
            ],
            "stability_invariants": [
                "Zero syntactic ambiguity (PEG/LALR)",
                "Mandatory IN-schema guards",
                "Dual-stream logging",
                "Circuit breakers on external calls",
                "Path/memory key sanitization",
                "Effect tracking (I/O, network, mutation)"
            ],
            "frozen_date": "2026-02-01"
        }
        
        self.store[blueprint_key] = blueprint_content
        print(f"[TRACE] memory_bootstrap: Blueprint v0.8 initialized at key '{blueprint_key}'", flush=True)
    
    def _sanitize_key(self, key: str) -> tuple[bool, Optional[str], Optional[str]]:
        """
        Sanitize key to prevent injection attacks
        Returns: (is_valid, sanitized_key, error_message)
        """
        if not key:
            return False, None, "Key cannot be empty"
        
        # Allow alphanumeric, underscore, hyphen, colon (for namespace)
        pattern = r'^[a-zA-Z0-9_:\-]+$'
        
        if not re.match(pattern, key):
            return False, None, f"Invalid key format: '{key}'. Only alphanumeric, underscore, hyphen, and colon allowed"
        
        # Limit key length
        if len(key) > 200:
            return False, None, f"Key too long: {len(key)} characters (max 200)"
        
        return True, key, None
    
    def _build_namespaced_key(self, key: str, namespace: Optional[str] = None) -> str:
        """Build full key with namespace"""
        if namespace:
            return f"{namespace}:{key}"
        return key
    
    def execute(self, operation: str, key: str, value: Any = None, namespace: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute memory operation
        
        IN-Schema: { operation: str, key: str, value: any?, namespace: str? }
        OUT-Schema: { success: bool, data: any?, error: dict? }
        """
        try:
            # Trace: operation start
            print(f"[TRACE] memory_operation_start: {operation} on key '{key}'", flush=True)
            
            # Sanitize key
            is_valid, sanitized_key, error_msg = self._sanitize_key(key)
            if not is_valid:
                return {
                    "success": False,
                    "data": None,
                    "error": {
                        "key": key,
                        "message": error_msg,
                        "code": "INVALID_KEY_FORMAT"
                    }
                }
            
            # Trace: key sanitized
            print(f"[TRACE] key_sanitized: '{key}' → '{sanitized_key}'", flush=True)
            
            # Build namespaced key
            full_key = self._build_namespaced_key(sanitized_key, namespace)
            
            # Execute operation
            if operation == 'set':
                return self._set(full_key, value)
            elif operation == 'get':
                return self._get(full_key)
            elif operation == 'delete':
                return self._delete(full_key)
            elif operation == 'list':
                return self._list(full_key)  # key used as prefix
            else:
                return {
                    "success": False,
                    "data": None,
                    "error": {
                        "key": key,
                        "message": f"Unknown operation: {operation}",
                        "code": "UNKNOWN_OPERATION"
                    }
                }
                
        except Exception as e:
            # Failure map: catch unexpected errors
            print(f"[TRACE] memory_operation_error: {str(e)}", flush=True)
            return {
                "success": False,
                "data": None,
                "error": {
                    "key": key,
                    "message": f"Memory operation failed: {str(e)}",
                    "code": "OPERATION_FAILED"
                }
            }
    
    def _set(self, key: str, value: Any) -> Dict[str, Any]:
        """Set key-value pair"""
        self.store[key] = value
        
        # Trace: operation_complete
        print(f"[TRACE] operation_complete: SET '{key}' (size: {len(str(value))} chars)", flush=True)
        
        return {
            "success": True,
            "data": {"key": key, "stored": True},
            "error": None
        }
    
    def _get(self, key: str) -> Dict[str, Any]:
        """Get value by key"""
        if key not in self.store:
            return {
                "success": False,
                "data": None,
                "error": {
                    "key": key,
                    "message": f"Key not found: '{key}'",
                    "code": "KEY_NOT_FOUND"
                }
            }
        
        value = self.store[key]
        
        # Trace: operation_complete
        print(f"[TRACE] operation_complete: GET '{key}' (size: {len(str(value))} chars)", flush=True)
        
        return {
            "success": True,
            "data": value,
            "error": None
        }
    
    def _delete(self, key: str) -> Dict[str, Any]:
        """Delete key-value pair"""
        if key not in self.store:
            return {
                "success": False,
                "data": None,
                "error": {
                    "key": key,
                    "message": f"Key not found: '{key}'",
                    "code": "KEY_NOT_FOUND"
                }
            }
        
        del self.store[key]
        
        # Trace: operation_complete
        print(f"[TRACE] operation_complete: DELETE '{key}'", flush=True)
        
        return {
            "success": True,
            "data": {"key": key, "deleted": True},
            "error": None
        }
    
    def _list(self, prefix: str = "") -> Dict[str, Any]:
        """List keys matching prefix"""
        matching_keys = [k for k in self.store.keys() if k.startswith(prefix)]
        
        # Trace: operation_complete
        print(f"[TRACE] operation_complete: LIST prefix '{prefix}' ({len(matching_keys)} matches)", flush=True)
        
        return {
            "success": True,
            "data": {
                "keys": matching_keys,
                "count": len(matching_keys),
                "prefix": prefix
            },
            "error": None
        }


# Module-level singleton instance
_memory_manager_instance = None


def get_memory_manager() -> MemoryManager:
    """Get or create singleton MemoryManager instance"""
    global _memory_manager_instance
    if _memory_manager_instance is None:
        _memory_manager_instance = MemoryManager()
    return _memory_manager_instance


if __name__ == "__main__":
    # Test cases
    mm = MemoryManager()
    
    print("\n=== Test 1: Set and Get ===")
    result = mm.execute('set', 'test_key', 'test_value')
    print(result)
    
    result = mm.execute('get', 'test_key')
    print(result)
    
    print("\n=== Test 2: Namespace ===")
    result = mm.execute('set', 'session_data', {'user': 'alice'}, namespace='llm_history')
    print(result)
    
    result = mm.execute('get', 'session_data', namespace='llm_history')
    print(result)
    
    print("\n=== Test 3: List ===")
    mm.execute('set', 'chat1', 'data1', namespace='llm_history')
    mm.execute('set', 'chat2', 'data2', namespace='llm_history')
    result = mm.execute('list', 'llm_history')
    print(result)
    
    print("\n=== Test 4: Invalid Key ===")
    result = mm.execute('set', 'invalid/../key', 'value')
    print(result)
    
    print("\n=== Test 5: Get Blueprint ===")
    result = mm.execute('get', 'allspeak_current_blueprint_2026-02', namespace='blueprint')
    print(result)
