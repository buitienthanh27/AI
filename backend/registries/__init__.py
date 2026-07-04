import os
import sys

# Ensure backend directory is in the path so we can import from registries
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
