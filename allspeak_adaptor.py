"""
HumanToStrictAdaptor_v0.2
Identity: Normalize human-friendly variations into canonical strict forms before AST processing

IN-Schema: { ast: dict }
OUT-Schema: { normalized_ast: dict }
Error-Schema: { node_id: str, message: str }
"""

from typing import Dict, Any, List
import copy


class HumanToStrictAdaptor:
    """Normalizes human-friendly syntax into strict canonical forms"""
    
    def __init__(self):
        self.errors: List[Dict] = []
        self.node_counter = 0
        
        # Operator normalization map
        self.operator_map = {
            'plus': '+',
            'minus': '-',
            'times': '*',
            'divided-by': '/'
        }
    
    def normalize(self, ast: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize AST to canonical form
        
        IN-Schema: { ast: dict }
        OUT-Schema: { normalized_ast: dict }
        """
        try:
            # Trace: normalization_start
            print(f"[TRACE] normalization_start: Processing AST", flush=True)
            
            self.errors = []
            self.node_counter = 0
            
            # Deep copy to avoid mutating original
            normalized = copy.deepcopy(ast)
            
            # Recursively normalize
            normalized = self._normalize_node(normalized)
            
            # Trace: normalization_complete
            print(f"[TRACE] normalization_complete: {self.node_counter} nodes processed", flush=True)
            
            if self.errors:
                return {
                    "normalized_ast": None,
                    "success": False,
                    "errors": self.errors
                }
            
            return {
                "normalized_ast": normalized,
                "success": True,
                "errors": []
            }
            
        except Exception as e:
            # Failure map: catch unexpected errors
            error = {
                "node_id": "root",
                "message": f"Normalization error: {str(e)}"
            }
            print(f"[TRACE] normalization_error: {error}", flush=True)
            return {
                "normalized_ast": None,
                "success": False,
                "errors": [error]
            }
    
    def _normalize_node(self, node: Any) -> Any:
        """Recursively normalize AST nodes"""
        if not isinstance(node, dict):
            return node
        
        self.node_counter += 1
        node_id = f"node_{self.node_counter}"
        
        try:
            node_type = node.get('type')
            
            if node_type == 'PROGRAM':
                return self._normalize_program(node)
            elif node_type == 'ASSIGNMENT':
                return self._normalize_assignment(node, node_id)
            elif node_type == 'PRINT':
                return self._normalize_print(node, node_id)
            elif node_type == 'BINARY_OP':
                return self._normalize_binary_op(node, node_id)
            elif node_type == 'VAGUE_VALUE':
                return self._normalize_vague_value(node, node_id)
            elif node_type == 'LLM_INIT':
                return node  # No normalization needed
            elif node_type == 'FILE_LLM_PIPELINE':
                return node  # No normalization needed
            elif node_type in ('LITERAL', 'VARIABLE'):
                return node  # Already canonical
            else:
                # Unknown node type
                self.errors.append({
                    "node_id": node_id,
                    "message": f"Unknown node type: {node_type}"
                })
                return node
                
        except Exception as e:
            # Failure map: node-level error handling
            self.errors.append({
                "node_id": node_id,
                "message": f"Error normalizing node: {str(e)}"
            })
            return node
    
    def _normalize_program(self, node: Dict) -> Dict:
        """Normalize PROGRAM node"""
        normalized_statements = []
        for stmt in node.get('statements', []):
            normalized_statements.append(self._normalize_node(stmt))
        
        return {
            **node,
            'statements': normalized_statements
        }
    
    def _normalize_assignment(self, node: Dict, node_id: str) -> Dict:
        """Normalize ASSIGNMENT node"""
        # Normalize the value expression
        normalized_value = self._normalize_node(node['value'])
        
        # Trace: node_normalized
        print(f"[TRACE] node_normalized: ASSIGNMENT {node.get('identifier')}", flush=True)
        
        return {
            **node,
            'value': normalized_value
        }
    
    def _normalize_print(self, node: Dict, node_id: str) -> Dict:
        """Normalize PRINT node (say → print)"""
        # Normalize the expression
        normalized_expr = self._normalize_node(node['expression'])
        
        # Trace: node_normalized
        print(f"[TRACE] node_normalized: PRINT statement", flush=True)
        
        # Already using 'PRINT' as canonical type
        return {
            **node,
            'expression': normalized_expr
        }
    
    def _normalize_binary_op(self, node: Dict, node_id: str) -> Dict:
        """Normalize BINARY_OP node (human operators → symbols)"""
        operator = node.get('operator')
        
        # Normalize operator to symbol
        canonical_op = self.operator_map.get(operator, operator)
        
        # Normalize left and right operands
        normalized_left = self._normalize_node(node['left'])
        normalized_right = self._normalize_node(node['right'])
        
        # Trace: node_normalized
        print(f"[TRACE] node_normalized: BINARY_OP {operator} → {canonical_op}", flush=True)
        
        return {
            **node,
            'operator': canonical_op,
            'left': normalized_left,
            'right': normalized_right
        }
    
    def _normalize_vague_value(self, node: Dict, node_id: str) -> Dict:
        """Normalize VAGUE_VALUE node (≈ marker handling)"""
        # Recursively normalize the inner value
        normalized_inner = self._normalize_node(node['value'])
        
        # Extract numeric value if it's a literal
        numeric_value = None
        if isinstance(normalized_inner, dict) and normalized_inner.get('type') == 'LITERAL':
            numeric_value = normalized_inner.get('value')
        
        # Trace: node_normalized
        print(f"[TRACE] node_normalized: VAGUE_VALUE ≈{numeric_value}", flush=True)
        
        # Tag with vagueness metadata
        return {
            'type': 'VAGUE_VALUE',
            'value': normalized_inner,
            'vague': True,
            'original_marker': node.get('original_marker', '≈'),
            'metadata': {
                'precision': 'approximate',
                'numeric_value': numeric_value
            }
        }


# Module-level convenience function
def normalize_ast(ast: Dict[str, Any]) -> Dict[str, Any]:
    """Convenience function for normalizing AST"""
    adaptor = HumanToStrictAdaptor()
    return adaptor.normalize(ast)


if __name__ == "__main__":
    # Test with sample AST
    sample_ast = {
        "type": "PROGRAM",
        "statements": [
            {
                "type": "ASSIGNMENT",
                "identifier": "x",
                "value": {
                    "type": "BINARY_OP",
                    "operator": "plus",
                    "left": {"type": "LITERAL", "value": 10},
                    "right": {"type": "LITERAL", "value": 5}
                },
                "is_vague": False,
                "line": 1
            },
            {
                "type": "PRINT",
                "expression": {
                    "type": "BINARY_OP",
                    "operator": "times",
                    "left": {"type": "VARIABLE", "name": "x"},
                    "right": {"type": "LITERAL", "value": 2}
                },
                "line": 2
            }
        ]
    }
    
    import json
    result = normalize_ast(sample_ast)
    print(json.dumps(result, indent=2))
