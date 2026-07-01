import sys
sys.path.insert(0, '.')
import traceback
try:
    from app.api.endpoints import router
    print('SUCCESS')
except Exception as e:
    traceback.print_exc()
