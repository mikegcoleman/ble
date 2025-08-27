import asyncio
from bleak import BleakClient, BleakScanner

WRITE_UUID = "0000ae01-0000-1000-8000-00805f9b34fb"
NOTIFY_UUID = "0000ae02-0000-1000-8000-00805f9b34fb"
AUTH = "02 70 61 73 73"

def hx(s):
    return bytes.fromhex(''.join(s.split()))

def on_notify(sender, data):
    print(f"RX: {data.hex()}")

async def main():
    print("=== Simple Skeleton Test ===")
    
    # Try scanning first
    print("Scanning for devices...")
    devices = await BleakScanner.discover(timeout=5.0)
    skelly = None
    for d in devices:
        print(f"Found: {d.name} ({d.address})")
        if d.name and "skelly" in d.name.lower():
            skelly = d
    
    if not skelly:
        print("No skeleton found, trying known MAC...")
        # Try known MAC directly
        client = BleakClient("24:F4:95:CA:21:91")
    else:
        print(f"Using discovered skeleton: {skelly.address}")
        client = BleakClient(skelly)
    
    try:
        print("Connecting...")
        await client.connect()
        print("Connected!")
        
        print("Starting notifications...")
        await client.start_notify(NOTIFY_UUID, on_notify)
        await asyncio.sleep(0.5)
        
        print("Sending auth...")
        await client.write_gatt_char(WRITE_UUID, hx(AUTH), response=False)
        await asyncio.sleep(1.0)
        
        # Test one eye animation
        print("Testing eye animation...")
        await client.write_gatt_char(WRITE_UUID, hx("aa f9 01 00 00 00 00 00 00 00 bf"), response=False)
        await asyncio.sleep(2.0)
        
        print("Disconnecting...")
        await client.disconnect()
        print("Done!")
        
    except Exception as e:
        print(f"Error: {e}")
        print("\nTroubleshooting tips:")
        print("1. Turn skeleton OFF and ON")
        print("2. Make sure it's not connected to another device")
        print("3. Try running as Administrator")

if __name__ == "__main__":
    asyncio.run(main())