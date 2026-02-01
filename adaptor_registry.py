"""
AdaptorRegistry_v0.1_GlobalSingleton
Identity: Centralized registry providing component instances to generated code

IN-Schema: { component_name: str }
OUT-Schema: { instance: object }
Error-Schema: { component_name: str, message: str }
"""

from typing import Dict, Any, Optional


# Import component modules
from allspeak_memory import MemoryManager
from allspeak_llm import LLMCallAdaptor
from allspeak_file import FileAccessAdaptor


class AdaptorRegistry:
    """Singleton registry for component instances"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        # Trace: registry initialization
        print(f"[TRACE] registry_initialized: Creating component instances", flush=True)
        
        # Initialize components
        self.memory_manager = MemoryManager()
        self.llm_adaptor = LLMCallAdaptor(self.memory_manager)
        self.file_adaptor = FileAccessAdaptor()
        
        # Component registry
        self._components = {
            'memory_manager': self.memory_manager,
            'llm_adaptor': self.llm_adaptor,
            'file_adaptor': self.file_adaptor
        }
        
        self._initialized = True
    
    def get(self, component_name: str) -> Any:
        """
        Get component instance by name
        
        IN-Schema: { component_name: str }
        OUT-Schema: { instance: object }
        Raises KeyError if component not found
        """
        # Trace: instance requested
        print(f"[TRACE] instance_requested: '{component_name}'", flush=True)
        
        if component_name not in self._components:
            error_msg = f"Component not found: '{component_name}'. Available: {list(self._components.keys())}"
            print(f"[TRACE] registry_error: {error_msg}", flush=True)
            raise KeyError(error_msg)
        
        return self._components[component_name]


# Create global singleton instance
_registry = AdaptorRegistry()

# Export component instances for easy import
memory_manager = _registry.memory_manager
llm_adaptor = _registry.llm_adaptor
file_adaptor = _registry.file_adaptor


def get_registry() -> AdaptorRegistry:
    """Get the singleton registry instance"""
    return _registry


if __name__ == "__main__":
    # Test registry
    print("=== Test 1: Get Components ===")
    
    reg = AdaptorRegistry()
    
    mm = reg.get('memory_manager')
    print(f"Memory Manager: {type(mm).__name__}")
    
    llm = reg.get('llm_adaptor')
    print(f"LLM Adaptor: {type(llm).__name__}")
    
    fa = reg.get('file_adaptor')
    print(f"File Adaptor: {type(fa).__name__}")
    
    print("\n=== Test 2: Direct Import ===")
    from adaptor_registry import memory_manager as mm2, llm_adaptor as llm2, file_adaptor as fa2
    
    print(f"Memory Manager: {type(mm2).__name__}")
    print(f"LLM Adaptor: {type(llm2).__name__}")
    print(f"File Adaptor: {type(fa2).__name__}")
    
    print("\n=== Test 3: Singleton Verification ===")
    reg1 = AdaptorRegistry()
    reg2 = AdaptorRegistry()
    print(f"Same instance: {reg1 is reg2}")
    
    print("\n=== Test 4: Unknown Component ===")
    try:
        reg.get('unknown_component')
    except KeyError as e:
        print(f"Expected error: {e}")
