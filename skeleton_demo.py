import asyncio
from bleak import BleakClient, BleakScanner

WRITE_UUID  = "0000ae01-0000-1000-8000-00805f9b34fb"  # AE01 (write)
NOTIFY_UUID = "0000ae02-0000-1000-8000-00805f9b34fb"  # AE02 (notify)
AUTH = "02 70 61 73 73"  # observed auth from capture (0x02 + "pass")

# 18 eyes-animation frames captured in order (AA F9 …). Index is 1-based.
EYES_FRAMES = [
    "aa f9 0b 00 00 00 00 00 00 00 34",  # 1
    "aa f9 06 00 00 00 00 00 00 00 0c",  # 2
    "aa f9 09 00 00 00 00 00 00 00 4e",  # 3
    "aa f9 0c 00 00 00 00 00 00 00 87",  # 4
    "aa f9 03 00 00 00 00 00 00 00 c5",  # 5
    "aa f9 0f 00 00 00 00 00 00 00 c0",  # 6
    "aa f9 0d 00 00 00 00 00 00 00 ba",  # 7
    "aa f9 04 00 00 00 00 00 00 00 76",  # 8
    "aa f9 0a 00 00 00 00 00 00 00 09",  # 9
    "aa f9 07 00 00 00 00 00 00 00 31",  # 10
    "aa f9 01 00 00 00 00 00 00 00 bf",  # 11
    "aa f9 10 00 00 00 00 00 00 00 79",  # 12
    "aa f9 05 00 00 00 00 00 00 00 4b",  # 13
    "aa f9 0e 00 00 00 00 00 00 00 fd",  # 14
    "aa f9 08 00 00 00 00 00 00 00 73",  # 15
    "aa f9 11 00 00 00 00 00 00 00 44",  # 16
    "aa f9 02 00 00 00 00 00 00 00 f8",  # 17
    "aa f9 12 00 00 00 00 00 00 00 03",  # 18
]

def hx(s: str) -> bytes:
    """Convert hex string to bytes"""
    return bytes.fromhex(''.join(s.split()))

def on_notify(sender, data: bytearray):
    """Handle notifications from the skeleton"""
    print(f"RX: {data.hex()}")

async def connect_and_auth(known_mac="24:F4:95:CA:21:91"):
    """Connect to skeleton and authenticate"""
    print(f"Connecting to {known_mac}...")
    client = BleakClient(known_mac)
    await client.connect()
    print("Connected!")
    
    await asyncio.sleep(1.0)
    print("Enabling notifications...")
    await client.start_notify(NOTIFY_UUID, on_notify)
    await asyncio.sleep(0.5)
    
    print("Sending authentication...")
    await client.write_gatt_char(WRITE_UUID, hx(AUTH), response=False)
    await asyncio.sleep(1.0)
    print("Authentication complete!")
    return client

async def eyes_mode(client: BleakClient, n: int):
    """Set eyes to animation mode n (1-18)"""
    frame = EYES_FRAMES[n-1]
    print(f"TX eyes {n}: {frame}")
    await client.write_gatt_char(WRITE_UUID, hx(frame), response=False)
    await asyncio.sleep(0.5)

async def main():
    """Demo all 18 eye animations"""
    print("=== Animated Skeleton Demo ===")
    print("Testing all 18 eye animations...")
    
    try:
        client = await connect_and_auth()
        
        # Demo all 18 animations
        for i in range(1, 19):
            print(f"\nAnimation {i}/18:")
            await eyes_mode(client, i)
            await asyncio.sleep(2.0)  # Hold each for 2 seconds
        
        print("\nDemo complete! Disconnecting...")
        await client.disconnect()
        print("Done!")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())