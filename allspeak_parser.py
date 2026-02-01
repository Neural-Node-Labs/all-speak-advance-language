"""
AllSpeakFrontEndParser_v0.3
Identity: Transform raw ∀Speak surface syntax into Abstract Syntax Tree (AST)

IN-Schema: { program_text: str }
OUT-Schema: { ast: dict, success: bool, errors: list[dict] }
Error-Schema: { line: int, column: int, message: str, code: str }
"""

import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import json


@dataclass
class Token:
    """Token representation for lexical analysis"""
    type: str
    value: Any
    line: int
    column: int


class AllSpeakFrontEndParser:
    """PEG-based parser for ∀Speak language"""
    
    def __init__(self):
        self.tokens: List[Token] = []
        self.current_pos = 0
        self.errors: List[Dict] = []
        
    def parse(self, program_text: str) -> Dict[str, Any]:
        """
        Main parsing entry point
        
        IN-Schema: { program_text: str }
        OUT-Schema: { ast: dict, success: bool, errors: list[dict] }
        """
        try:
            # Trace: parse_start
            print(f"[TRACE] parse_start: {len(program_text)} characters", flush=True)
            
            # Tokenize input
            self.tokens = self._tokenize(program_text)
            self.current_pos = 0
            self.errors = []
            
            # Parse program
            ast = self._parse_program()
            
            if self.errors:
                # Trace: parse_error
                print(f"[TRACE] parse_error: {len(self.errors)} errors found", flush=True)
                return {
                    "ast": None,
                    "success": False,
                    "errors": self.errors
                }
            
            # Trace: parse_complete
            print(f"[TRACE] parse_complete: AST with {len(ast.get('statements', []))} statements", flush=True)
            
            return {
                "ast": ast,
                "success": True,
                "errors": []
            }
            
        except Exception as e:
            # Failure map: catch unexpected parsing errors
            error = {
                "line": 0,
                "column": 0,
                "message": f"Unexpected parser error: {str(e)}",
                "code": "PARSER_INTERNAL_ERROR"
            }
            print(f"[TRACE] parse_error: {error}", flush=True)
            return {
                "ast": None,
                "success": False,
                "errors": [error]
            }
    
    def _tokenize(self, text: str) -> List[Token]:
        """Lexical analysis - convert text to tokens"""
        tokens = []
        lines = text.split('\n')
        
        # Token patterns (order matters for precedence)
        patterns = [
            ('COMMENT', r'//[^\n]*'),
            ('APPROX', r'≈'),
            ('NUMBER', r'\d+\.?\d*'),
            ('STRING', r'"[^"]*"'),
            ('LET', r'\blet\b'),
            ('BE', r'\bbe\b'),
            ('NOW', r'\bnow\b'),
            ('SAY', r'\bsay\b'),
            ('PRINT', r'\bprint\b'),
            ('INITIATE', r'\binitiate\b'),
            ('LLM', r'\bllm\b'),
            ('WITH', r'\bwith\b'),
            ('KEY', r'\bkey\b'),
            ('AND', r'\band\b'),
            ('MEMORY', r'\bmemory\b'),
            ('READ', r'\bread\b'),
            ('FILE', r'\bfile\b'),
            ('ASK', r'\bask\b'),
            ('TO', r'\bto\b'),
            ('SUMMARIZE', r'\bsummarize\b'),
            ('PUT', r'\bput\b'),
            ('THE', r'\bthe\b'),
            ('SUMMARY', r'\bsummary\b'),
            ('PLUS', r'\bplus\b'),
            ('MINUS', r'\bminus\b'),
            ('TIMES', r'\btimes\b'),
            ('DIVIDED', r'\bdivided\b'),
            ('BY', r'\bby\b'),
            ('IDENTIFIER', r'[a-zA-Z_][a-zA-Z0-9_]*'),
            ('LPAREN', r'\('),
            ('RPAREN', r'\)'),
            ('PLUS_OP', r'\+'),
            ('MINUS_OP', r'-'),
            ('MULT_OP', r'\*'),
            ('DIV_OP', r'/'),
            ('DOT', r'\.'),
            ('WHITESPACE', r'[ \t]+'),
            ('NEWLINE', r'\n'),
        ]
        
        for line_num, line in enumerate(lines, 1):
            col = 0
            while col < len(line):
                matched = False
                
                for token_type, pattern in patterns:
                    regex = re.compile(pattern)
                    match = regex.match(line, col)
                    
                    if match:
                        value = match.group(0)
                        
                        # Skip whitespace and comments
                        if token_type not in ('WHITESPACE', 'COMMENT', 'NEWLINE'):
                            # Convert string literals
                            if token_type == 'STRING':
                                value = value[1:-1]  # Remove quotes
                            elif token_type == 'NUMBER':
                                value = float(value) if '.' in value else int(value)
                            
                            tokens.append(Token(
                                type=token_type,
                                value=value,
                                line=line_num,
                                column=col
                            ))
                        
                        col = match.end()
                        matched = True
                        break
                
                if not matched:
                    # Unknown character
                    self.errors.append({
                        "line": line_num,
                        "column": col,
                        "message": f"Unexpected character: '{line[col]}'",
                        "code": "UNEXPECTED_CHARACTER"
                    })
                    col += 1
        
        return tokens
    
    def _current_token(self) -> Optional[Token]:
        """Get current token without consuming"""
        if self.current_pos < len(self.tokens):
            return self.tokens[self.current_pos]
        return None
    
    def _consume(self, expected_type: Optional[str] = None) -> Optional[Token]:
        """Consume and return current token"""
        token = self._current_token()
        if token:
            if expected_type and token.type != expected_type:
                self.errors.append({
                    "line": token.line,
                    "column": token.column,
                    "message": f"Expected {expected_type}, got {token.type}",
                    "code": "UNEXPECTED_TOKEN"
                })
                return None
            self.current_pos += 1
            return token
        return None
    
    def _parse_program(self) -> Dict[str, Any]:
        """PROGRAM → STATEMENT+"""
        statements = []
        
        while self._current_token():
            stmt = self._parse_statement()
            if stmt:
                statements.append(stmt)
            else:
                # Skip to next statement on error
                self.current_pos += 1
        
        return {
            "type": "PROGRAM",
            "statements": statements
        }
    
    def _parse_statement(self) -> Optional[Dict[str, Any]]:
        """STATEMENT → ASSIGNMENT | PRINT | LLM_INIT | FILE_LLM_PIPELINE"""
        token = self._current_token()
        
        if not token:
            return None
        
        if token.type == 'LET':
            return self._parse_assignment()
        elif token.type in ('SAY', 'PRINT'):
            return self._parse_print()
        elif token.type == 'INITIATE':
            return self._parse_llm_init()
        elif token.type == 'READ':
            return self._parse_file_llm_pipeline()
        else:
            self.errors.append({
                "line": token.line,
                "column": token.column,
                "message": f"Unexpected statement start: {token.type}",
                "code": "UNEXPECTED_STATEMENT"
            })
            return None
    
    def _parse_assignment(self) -> Optional[Dict[str, Any]]:
        """ASSIGNMENT → 'let' ID 'be' (NUMBER | APPROX_NUMBER | EXPR) 'now'"""
        let_token = self._consume('LET')
        if not let_token:
            return None
        
        id_token = self._consume('IDENTIFIER')
        if not id_token:
            return None
        
        be_token = self._consume('BE')
        if not be_token:
            return None
        
        # Check for approximate value
        is_vague = False
        approx_token = self._current_token()
        if approx_token and approx_token.type == 'APPROX':
            self._consume('APPROX')
            is_vague = True
        
        # Parse value expression
        value = self._parse_expression()
        if value is None:
            return None
        
        # Mark as vague if approximate
        if is_vague:
            value = {
                "type": "VAGUE_VALUE",
                "value": value,
                "original_marker": "≈"
            }
        
        now_token = self._consume('NOW')
        if not now_token:
            return None
        
        # Consume optional trailing dot
        dot_token = self._current_token()
        if dot_token and dot_token.type == 'DOT':
            self._consume('DOT')
        
        return {
            "type": "ASSIGNMENT",
            "identifier": id_token.value,
            "value": value,
            "is_vague": is_vague,
            "line": let_token.line
        }
    
    def _parse_print(self) -> Optional[Dict[str, Any]]:
        """PRINT → ('say' | 'print') EXPR"""
        print_token = self._consume()
        if not print_token or print_token.type not in ('SAY', 'PRINT'):
            return None
        
        expr = self._parse_expression()
        if expr is None:
            return None
        
        # Consume optional trailing dot
        dot_token = self._current_token()
        if dot_token and dot_token.type == 'DOT':
            self._consume('DOT')
        
        return {
            "type": "PRINT",
            "expression": expr,
            "line": print_token.line
        }
    
    def _parse_llm_init(self) -> Optional[Dict[str, Any]]:
        """LLM_INIT → 'initiate' 'llm' 'with' 'key' ID 'and' 'memory' ID"""
        init_token = self._consume('INITIATE')
        if not init_token:
            return None
        
        if not self._consume('LLM'):
            return None
        if not self._consume('WITH'):
            return None
        if not self._consume('KEY'):
            return None
        
        key_token = self._consume('IDENTIFIER')
        if not key_token:
            return None
        
        if not self._consume('AND'):
            return None
        if not self._consume('MEMORY'):
            return None
        
        memory_token = self._consume('IDENTIFIER')
        if not memory_token:
            return None
        
        return {
            "type": "LLM_INIT",
            "api_key_var": key_token.value,
            "memory_key": memory_token.value,
            "line": init_token.line
        }
    
    def _parse_file_llm_pipeline(self) -> Optional[Dict[str, Any]]:
        """FILE_LLM_PIPELINE → 'read' 'file' STRING 'ask' 'llm' 'to' 'summarize' 'put' 'the' 'summary' 'to' 'file' STRING"""
        read_token = self._consume('READ')
        if not read_token:
            return None
        
        if not self._consume('FILE'):
            return None
        
        input_file_token = self._consume('STRING')
        if not input_file_token:
            return None
        
        if not self._consume('ASK'):
            return None
        if not self._consume('LLM'):
            return None
        if not self._consume('TO'):
            return None
        if not self._consume('SUMMARIZE'):
            return None
        if not self._consume('PUT'):
            return None
        if not self._consume('THE'):
            return None
        if not self._consume('SUMMARY'):
            return None
        if not self._consume('TO'):
            return None
        if not self._consume('FILE'):
            return None
        
        output_file_token = self._consume('STRING')
        if not output_file_token:
            return None
        
        return {
            "type": "FILE_LLM_PIPELINE",
            "input_file": input_file_token.value,
            "output_file": output_file_token.value,
            "operation": "summarize",
            "line": read_token.line
        }
    
    def _parse_expression(self) -> Optional[Dict[str, Any]]:
        """EXPR → TERM (('+' | 'plus' | '-' | 'minus') TERM)*"""
        left = self._parse_term()
        if left is None:
            return None
        
        while True:
            token = self._current_token()
            if not token:
                break
            
            if token.type in ('PLUS', 'PLUS_OP'):
                self._consume()
                right = self._parse_term()
                if right is None:
                    return None
                left = {
                    "type": "BINARY_OP",
                    "operator": "plus",
                    "left": left,
                    "right": right
                }
            elif token.type in ('MINUS', 'MINUS_OP'):
                self._consume()
                right = self._parse_term()
                if right is None:
                    return None
                left = {
                    "type": "BINARY_OP",
                    "operator": "minus",
                    "left": left,
                    "right": right
                }
            else:
                break
        
        return left
    
    def _parse_term(self) -> Optional[Dict[str, Any]]:
        """TERM → FACTOR (('*' | 'times' | '/' | 'divided by') FACTOR)*"""
        left = self._parse_factor()
        if left is None:
            return None
        
        while True:
            token = self._current_token()
            if not token:
                break
            
            if token.type in ('TIMES', 'MULT_OP'):
                self._consume()
                right = self._parse_factor()
                if right is None:
                    return None
                left = {
                    "type": "BINARY_OP",
                    "operator": "times",
                    "left": left,
                    "right": right
                }
            elif token.type == 'DIVIDED':
                self._consume()
                # Expect 'by' after 'divided'
                if not self._consume('BY'):
                    return None
                right = self._parse_factor()
                if right is None:
                    return None
                left = {
                    "type": "BINARY_OP",
                    "operator": "divided-by",
                    "left": left,
                    "right": right
                }
            elif token.type == 'DIV_OP':
                self._consume()
                right = self._parse_factor()
                if right is None:
                    return None
                left = {
                    "type": "BINARY_OP",
                    "operator": "divided-by",
                    "left": left,
                    "right": right
                }
            else:
                break
        
        return left
    
    def _parse_factor(self) -> Optional[Dict[str, Any]]:
        """FACTOR → NUMBER | ID | '(' EXPR ')'"""
        token = self._current_token()
        
        if not token:
            self.errors.append({
                "line": 0,
                "column": 0,
                "message": "Unexpected end of input",
                "code": "UNEXPECTED_EOF"
            })
            return None
        
        if token.type == 'NUMBER':
            self._consume()
            return {
                "type": "LITERAL",
                "value": token.value
            }
        elif token.type == 'IDENTIFIER':
            self._consume()
            return {
                "type": "VARIABLE",
                "name": token.value
            }
        elif token.type == 'LPAREN':
            self._consume('LPAREN')
            expr = self._parse_expression()
            if expr is None:
                return None
            if not self._consume('RPAREN'):
                return None
            return expr
        else:
            self.errors.append({
                "line": token.line,
                "column": token.column,
                "message": f"Expected number, identifier, or '(', got {token.type}",
                "code": "UNEXPECTED_FACTOR"
            })
            return None


# Module-level convenience function
def parse_allspeak(program_text: str) -> Dict[str, Any]:
    """Convenience function for parsing ∀Speak code"""
    parser = AllSpeakFrontEndParser()
    return parser.parse(program_text)


if __name__ == "__main__":
    # Test cases
    test_programs = [
        "let x be 42 now.",
        "say x plus 7.",
        "let temp be ≈ 25 now.\nprint temp.",
        "initiate llm with key api_key_var and memory chat1",
        'read file "input.txt" ask llm to summarize put the summary to file "out.md"'
    ]
    
    for prog in test_programs:
        print(f"\n{'='*60}")
        print(f"Program: {prog}")
        print(f"{'='*60}")
        result = parse_allspeak(prog)
        print(json.dumps(result, indent=2))
