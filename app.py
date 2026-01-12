#!/usr/bin/env python3
"""UV shebang entry point for the application.

This file allows running the app with: python app.py
Or with UV: uv run app.py
"""

import sys
from app.main import main

if __name__ == "__main__":
    sys.exit(main())
