import sys
import asyncio
from app.api.endpoints import process_intake, IntakeRequest
from fastapi import Request

async def main():
    req = IntakeRequest(domain_id="07-agriculture-eudr", text="test", input_data={})
    try:
        res = await process_intake(req)
        print("Success:", res)
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
