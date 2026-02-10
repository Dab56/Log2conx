import asyncio
import random
import time

async def handle_client(reader, writer):
    addr = writer.get_extra_info('peername')
    print(f"Accepted connection from {addr}")
    
    try:
        while True:
            # Generate some mock data (serial protocol like)
            # Standard packet: [Header][Data][Checksum]
            header = b'\xAA\x55'
            cmd = bytes([random.randint(0, 255)])
            payload = bytes([random.randint(0, 255) for _ in range(random.randint(2, 5))])
            footer = b'\x0D\x0A'
            
            packet = header + cmd + payload + footer
            writer.write(packet)
            await writer.drain()
            
            print(f"Sent packet: {packet.hex()}")
            await asyncio.sleep(random.uniform(0.5, 2.0))
    except Exception as e:
        print(f"Client {addr} disconnected: {e}")
    finally:
        writer.close()
        await writer.wait_closed()

async def main(port):
    server = await asyncio.start_server(handle_client, '127.0.0.1', port)
    addr = server.sockets[0].getsockname()
    print(f"Mock TCP Server serving on {addr}")

    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 9001
    asyncio.run(main(port))
