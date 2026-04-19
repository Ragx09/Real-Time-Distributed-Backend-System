import argparse
import asyncio
import json
import websockets


async def connect_client(url, idx, duration):
    try:
        async with websockets.connect(url) as websocket:
            await websocket.send(json.dumps({"type": "ping", "payload": {"client": idx}}))
            await asyncio.wait_for(websocket.recv(), timeout=5)
            await asyncio.sleep(duration)
            return True
    except Exception as exc:
        print(f"client={idx} error={exc}")
        return False


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--clients", type=int, default=50)
    parser.add_argument("--duration", type=int, default=10)
    args = parser.parse_args()

    results = await asyncio.gather(
        *[connect_client(args.url, idx, args.duration) for idx in range(args.clients)]
    )
    success = sum(1 for result in results if result)
    print(f"connected={success} total={args.clients}")


if __name__ == "__main__":
    asyncio.run(main())
