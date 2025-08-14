#!/usr/bin/env python3
"""
Simple syntax test for app.py
"""

import sys
import os

def test_syntax():
    """Test if app.py has correct syntax"""
    try:
        # Add the frontend directory to Python path
        frontend_dir = os.path.join(os.path.dirname(__file__), 'frontend')
        sys.path.insert(0, frontend_dir)
        
        # Try to import the app module
        import app
        
        print("✅ Syntax check passed! app.py is valid Python code.")
        return True
        
    except SyntaxError as e:
        print(f"❌ Syntax Error: {e}")
        return False
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Testing app.py syntax...")
    success = test_syntax()
    
    if success:
        print("🎉 All syntax errors have been resolved!")
    else:
        print("⚠️ Please fix the errors before running the app.")
    
    sys.exit(0 if success else 1)
