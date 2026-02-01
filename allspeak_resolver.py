"""
NameResolver_v0.1
Identity: Build symbol table and resolve variable references to prevent undefined name errors

IN-Schema: { normalized_ast: dict }
OUT-Schema: { resolved_ast: dict, symbol_table: dict }
Error-Schema: { variable: str, line: int, message: str }
"""

from typing import Dict, Any, List, Set


class NameResolver:
    """Resolves variable names and builds symbol table"""
    
    def __init__(self):
        self.symbol_table: Dict[str, Dict[str, Any]] = {}
        self.errors: List[Dict] = []
        self.referenced_vars: Set[str] = set()
    
    def resolve(self, normalized_ast: Dict[str, Any]) -> Dict[str, Any]:
        """
        Resolve names and build symbol table
        
        IN-Schema: { normalized_ast: dict }
        OUT-Schema: { resolved_ast: dict, symbol_table: dict }
        """
        try:
            # Trace: symbol resolution start
            print(f"[TRACE] resolution_start: Building symbol table", flush=True)
            
            self.symbol_table = {}
            self.errors = []
            self.referenced_vars = set()
            
            # Process AST
            resolved_ast = self._resolve_node(normalized_ast)
            
            if self.errors:
                return {
                    "resolved_ast": None,
                    "symbol_table": None,
                    "success": False,
                    "errors": self.errors
                }
            
            # Trace: resolution_complete
            print(f"[TRACE] resolution_complete: {len(self.symbol_table)} symbols registered", flush=True)
            
            return {
                "resolved_ast": resolved_ast,
                "symbol_table": self.symbol_table,
                "success": True,
                "errors": []
            }
            
        except Exception as e:
            # Failure map: catch unexpected errors
            error = {
                "variable": "unknown",
                "line": 0,
                "message": f"Name resolution error: {str(e)}"
            }
            print(f"[TRACE] resolution_error: {error}", flush=True)
            return {
                "resolved_ast": None,
                "symbol_table": None,
                "success": False,
                "errors": [error]
            }
    
    def _resolve_node(self, node: Any) -> Any:
        """Recursively resolve names in AST nodes"""
        if not isinstance(node, dict):
            return node
        
        node_type = node.get('type')
        
        if node_type == 'PROGRAM':
            return self._resolve_program(node)
        elif node_type == 'ASSIGNMENT':
            return self._resolve_assignment(node)
        elif node_type == 'PRINT':
            return self._resolve_print(node)
        elif node_type == 'BINARY_OP':
            return self._resolve_binary_op(node)
        elif node_type == 'VARIABLE':
            return self._resolve_variable(node)
        elif node_type == 'VAGUE_VALUE':
            return self._resolve_vague_value(node)
        elif node_type in ('LITERAL', 'LLM_INIT', 'FILE_LLM_PIPELINE'):
            return node  # No name resolution needed
        else:
            return node
    
    def _resolve_program(self, node: Dict) -> Dict:
        """Resolve PROGRAM node"""
        resolved_statements = []
        
        for stmt in node.get('statements', []):
            resolved_statements.append(self._resolve_node(stmt))
        
        return {
            **node,
            'statements': resolved_statements
        }
    
    def _resolve_assignment(self, node: Dict) -> Dict:
        """Resolve ASSIGNMENT node - register variable in symbol table"""
        var_name = node.get('identifier')
        line = node.get('line', 0)
        
        # First resolve the RHS expression
        resolved_value = self._resolve_node(node['value'])
        
        # Infer type from value
        var_type = self._infer_type(resolved_value)
        
        # Register in symbol table
        self.symbol_table[var_name] = {
            'scope': 'global',
            'type': var_type,
            'line_defined': line,
            'is_vague': node.get('is_vague', False)
        }
        
        # Trace: symbol_registered
        print(f"[TRACE] symbol_registered: {var_name} ({var_type})", flush=True)
        
        return {
            **node,
            'value': resolved_value
        }
    
    def _resolve_print(self, node: Dict) -> Dict:
        """Resolve PRINT node"""
        resolved_expr = self._resolve_node(node['expression'])
        
        return {
            **node,
            'expression': resolved_expr
        }
    
    def _resolve_binary_op(self, node: Dict) -> Dict:
        """Resolve BINARY_OP node"""
        resolved_left = self._resolve_node(node['left'])
        resolved_right = self._resolve_node(node['right'])
        
        return {
            **node,
            'left': resolved_left,
            'right': resolved_right
        }
    
    def _resolve_variable(self, node: Dict) -> Dict:
        """Resolve VARIABLE reference - check if defined"""
        var_name = node.get('name')
        line = node.get('line', 0)
        
        # Check if variable is defined
        if var_name not in self.symbol_table:
            # Check if it's being used before definition
            self.errors.append({
                "variable": var_name,
                "line": line,
                "message": f"Undefined variable: '{var_name}'"
            })
            return node
        
        # Mark as referenced
        self.referenced_vars.add(var_name)
        
        # Trace: symbol_resolved
        print(f"[TRACE] symbol_resolved: {var_name}", flush=True)
        
        # Annotate with type info
        return {
            **node,
            'resolved_type': self.symbol_table[var_name]['type']
        }
    
    def _resolve_vague_value(self, node: Dict) -> Dict:
        """Resolve VAGUE_VALUE node"""
        resolved_inner = self._resolve_node(node['value'])
        
        return {
            **node,
            'value': resolved_inner
        }
    
    def _infer_type(self, node: Any) -> str:
        """Infer type from AST node"""
        if not isinstance(node, dict):
            return 'unknown'
        
        node_type = node.get('type')
        
        if node_type == 'LITERAL':
            value = node.get('value')
            if isinstance(value, int):
                return 'int'
            elif isinstance(value, float):
                return 'float'
            elif isinstance(value, str):
                return 'string'
            else:
                return 'literal'
        elif node_type == 'VAGUE_VALUE':
            return 'vague_number'
        elif node_type == 'BINARY_OP':
            return 'number'  # Arithmetic operations return numbers
        elif node_type == 'VARIABLE':
            var_name = node.get('name')
            if var_name in self.symbol_table:
                return self.symbol_table[var_name]['type']
            return 'unknown'
        else:
            return 'unknown'


# Module-level convenience function
def resolve_names(normalized_ast: Dict[str, Any]) -> Dict[str, Any]:
    """Convenience function for name resolution"""
    resolver = NameResolver()
    return resolver.resolve(normalized_ast)


if __name__ == "__main__":
    # Test with sample normalized AST
    sample_ast = {
        "type": "PROGRAM",
        "statements": [
            {
                "type": "ASSIGNMENT",
                "identifier": "x",
                "value": {"type": "LITERAL", "value": 42},
                "is_vague": False,
                "line": 1
            },
            {
                "type": "PRINT",
                "expression": {
                    "type": "BINARY_OP",
                    "operator": "+",
                    "left": {"type": "VARIABLE", "name": "x"},
                    "right": {"type": "LITERAL", "value": 7}
                },
                "line": 2
            }
        ]
    }
    
    import json
    result = resolve_names(sample_ast)
    print(json.dumps(result, indent=2))
