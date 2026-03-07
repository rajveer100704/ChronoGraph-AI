import sys
from pathlib import Path

# Add root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from backend.config import settings
    print("Success")
    print(f"Allowed Extensions: {settings.allowed_extensions}")
except Exception as e:
    import traceback
    traceback.print_exc()
    # Also print the validation error details if it's a ValidationError
    from pydantic import ValidationError
    if isinstance(e, ValidationError):
        print("\nValidation Error Details:")
        print(e.json(indent=2))
