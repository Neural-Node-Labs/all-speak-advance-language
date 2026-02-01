"""
FileAccessAdaptor_v0.1_Restricted
Identity: Safe file read/write with path traversal prevention

IN-Schema: { operation: str ('read'|'write'|'append'), filepath: str, content: str?, encoding: str? }
OUT-Schema: { success: bool, data: str?, bytes_processed: int?, error: dict? }
Error-Schema: { filepath: str, message: str, code: str }
"""

import os
import re
from typing import Dict, Any, Optional


class FileAccessAdaptor:
    """Restricted file access with security controls"""
    
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB limit
    
    def __init__(self, base_dir: Optional[str] = None):
        # Use current working directory as base
        self.base_dir = base_dir or os.getcwd()
        print(f"[TRACE] file_adaptor_init: base_dir='{self.base_dir}'", flush=True)
    
    def _sanitize_filepath(self, filepath: str) -> tuple[bool, Optional[str], Optional[str]]:
        """
        Sanitize filepath to prevent path traversal attacks
        Returns: (is_valid, sanitized_path, error_message)
        """
        if not filepath:
            return False, None, "Filepath cannot be empty"
        
        # Reject absolute paths
        if os.path.isabs(filepath):
            return False, None, f"Absolute paths not allowed: '{filepath}'"
        
        # Reject parent directory traversal
        if '..' in filepath or filepath.startswith('/') or filepath.startswith('\\'):
            return False, None, f"Path traversal detected: '{filepath}'"
        
        # Extract filename and validate
        filename = os.path.basename(filepath)
        
        # Allow only safe characters in filename
        # Alphanumeric, underscore, hyphen, dot
        pattern = r'^[a-zA-Z0-9_\-\.]+$'
        if not re.match(pattern, filename):
            return False, None, f"Invalid filename: '{filename}'. Only alphanumeric, underscore, hyphen, and dot allowed"
        
        # Build full path relative to base directory
        full_path = os.path.join(self.base_dir, filepath)
        
        # Ensure resolved path is still within base directory
        resolved_path = os.path.abspath(full_path)
        base_resolved = os.path.abspath(self.base_dir)
        
        if not resolved_path.startswith(base_resolved):
            return False, None, f"Path escapes base directory: '{filepath}'"
        
        return True, resolved_path, None
    
    def execute(self, operation: str, filepath: str, content: Optional[str] = None, 
                encoding: str = 'utf-8') -> Dict[str, Any]:
        """
        Execute file operation
        
        IN-Schema: { operation: str, filepath: str, content: str?, encoding: str? }
        OUT-Schema: { success: bool, data: str?, bytes_processed: int?, error: dict? }
        """
        try:
            # Trace: operation start
            print(f"[TRACE] file_operation_start: {operation} on '{filepath}'", flush=True)
            
            # Sanitize filepath
            is_valid, safe_path, error_msg = self._sanitize_filepath(filepath)
            if not is_valid:
                return {
                    "success": False,
                    "data": None,
                    "bytes_processed": 0,
                    "error": {
                        "filepath": filepath,
                        "message": error_msg,
                        "code": "INVALID_FILEPATH"
                    }
                }
            
            # Trace: path sanitized
            print(f"[TRACE] path_sanitized: '{filepath}' → '{safe_path}'", flush=True)
            
            # Execute operation
            if operation == 'read':
                return self._read_file(safe_path, filepath, encoding)
            elif operation == 'write':
                return self._write_file(safe_path, filepath, content, encoding)
            elif operation == 'append':
                return self._append_file(safe_path, filepath, content, encoding)
            else:
                return {
                    "success": False,
                    "data": None,
                    "bytes_processed": 0,
                    "error": {
                        "filepath": filepath,
                        "message": f"Unknown operation: {operation}",
                        "code": "UNKNOWN_OPERATION"
                    }
                }
                
        except Exception as e:
            # Failure map: catch unexpected errors
            print(f"[TRACE] file_operation_error: {str(e)}", flush=True)
            return {
                "success": False,
                "data": None,
                "bytes_processed": 0,
                "error": {
                    "filepath": filepath,
                    "message": f"File operation failed: {str(e)}",
                    "code": "OPERATION_FAILED"
                }
            }
    
    def _read_file(self, safe_path: str, original_path: str, encoding: str) -> Dict[str, Any]:
        """Read file contents"""
        try:
            # Check if file exists
            if not os.path.exists(safe_path):
                return {
                    "success": False,
                    "data": None,
                    "bytes_processed": 0,
                    "error": {
                        "filepath": original_path,
                        "message": f"File not found: '{original_path}'",
                        "code": "FILE_NOT_FOUND"
                    }
                }
            
            # Check file size
            file_size = os.path.getsize(safe_path)
            if file_size > self.MAX_FILE_SIZE:
                return {
                    "success": False,
                    "data": None,
                    "bytes_processed": 0,
                    "error": {
                        "filepath": original_path,
                        "message": f"File too large: {file_size} bytes (max {self.MAX_FILE_SIZE})",
                        "code": "FILE_TOO_LARGE"
                    }
                }
            
            # Read file
            with open(safe_path, 'r', encoding=encoding) as f:
                content = f.read()
            
            bytes_read = len(content.encode(encoding))
            
            # Trace: operation complete
            print(f"[TRACE] bytes_read: {bytes_read} bytes from '{original_path}'", flush=True)
            print(f"[TRACE] operation_complete: READ '{original_path}'", flush=True)
            
            return {
                "success": True,
                "data": content,
                "bytes_processed": bytes_read,
                "error": None
            }
            
        except FileNotFoundError:
            return {
                "success": False,
                "data": None,
                "bytes_processed": 0,
                "error": {
                    "filepath": original_path,
                    "message": f"File not found: '{original_path}'",
                    "code": "FILE_NOT_FOUND"
                }
            }
        except PermissionError:
            return {
                "success": False,
                "data": None,
                "bytes_processed": 0,
                "error": {
                    "filepath": original_path,
                    "message": f"Permission denied: '{original_path}'",
                    "code": "PERMISSION_DENIED"
                }
            }
        except UnicodeDecodeError as e:
            return {
                "success": False,
                "data": None,
                "bytes_processed": 0,
                "error": {
                    "filepath": original_path,
                    "message": f"Encoding error: {str(e)}",
                    "code": "ENCODING_ERROR"
                }
            }
    
    def _write_file(self, safe_path: str, original_path: str, content: Optional[str], encoding: str) -> Dict[str, Any]:
        """Write file contents (create or overwrite)"""
        try:
            if content is None:
                content = ""
            
            # Create directory if needed
            dir_path = os.path.dirname(safe_path)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path, exist_ok=True)
            
            # Write file
            with open(safe_path, 'w', encoding=encoding) as f:
                f.write(content)
            
            bytes_written = len(content.encode(encoding))
            
            # Trace: operation complete
            print(f"[TRACE] bytes_written: {bytes_written} bytes to '{original_path}'", flush=True)
            print(f"[TRACE] operation_complete: WRITE '{original_path}'", flush=True)
            
            return {
                "success": True,
                "data": None,
                "bytes_processed": bytes_written,
                "error": None
            }
            
        except PermissionError:
            return {
                "success": False,
                "data": None,
                "bytes_processed": 0,
                "error": {
                    "filepath": original_path,
                    "message": f"Permission denied: '{original_path}'",
                    "code": "PERMISSION_DENIED"
                }
            }
        except Exception as e:
            return {
                "success": False,
                "data": None,
                "bytes_processed": 0,
                "error": {
                    "filepath": original_path,
                    "message": f"Write failed: {str(e)}",
                    "code": "WRITE_FAILED"
                }
            }
    
    def _append_file(self, safe_path: str, original_path: str, content: Optional[str], encoding: str) -> Dict[str, Any]:
        """Append to file contents"""
        try:
            if content is None:
                content = ""
            
            # Create directory if needed
            dir_path = os.path.dirname(safe_path)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path, exist_ok=True)
            
            # Append to file
            with open(safe_path, 'a', encoding=encoding) as f:
                f.write(content)
            
            bytes_written = len(content.encode(encoding))
            
            # Trace: operation complete
            print(f"[TRACE] bytes_written: {bytes_written} bytes appended to '{original_path}'", flush=True)
            print(f"[TRACE] operation_complete: APPEND '{original_path}'", flush=True)
            
            return {
                "success": True,
                "data": None,
                "bytes_processed": bytes_written,
                "error": None
            }
            
        except PermissionError:
            return {
                "success": False,
                "data": None,
                "bytes_processed": 0,
                "error": {
                    "filepath": original_path,
                    "message": f"Permission denied: '{original_path}'",
                    "code": "PERMISSION_DENIED"
                }
            }


# Module-level function for convenience
def create_file_adaptor(base_dir: Optional[str] = None) -> FileAccessAdaptor:
    """Factory function to create file adaptor"""
    return FileAccessAdaptor(base_dir)


if __name__ == "__main__":
    # Test cases
    fa = FileAccessAdaptor()
    
    print("\n=== Test 1: Write File ===")
    result = fa.execute('write', 'test_output.txt', 'Hello, AllSpeak!')
    print(result)
    
    print("\n=== Test 2: Read File ===")
    result = fa.execute('read', 'test_output.txt')
    print(result)
    print(f"Content: {result['data']}")
    
    print("\n=== Test 3: Append File ===")
    result = fa.execute('append', 'test_output.txt', '\nAppended line.')
    print(result)
    
    result = fa.execute('read', 'test_output.txt')
    print(f"Content after append: {result['data']}")
    
    print("\n=== Test 4: Path Traversal Attack ===")
    result = fa.execute('read', '../../../etc/passwd')
    print(result)
    
    print("\n=== Test 5: Invalid Filename ===")
    result = fa.execute('write', 'invalid;filename.txt', 'data')
    print(result)
