import asyncio
from bleak import BleakClient, BleakScanner

WRITE_UUID  = "0000ae01-0000-1000-8000-00805f9b34fb"  # AE01 (write)
NOTIFY_UUID = "0000ae02-0000-1000-8000-00805f9b34fb"  # AE02 (notify)
AUTH = "02 70 61 73 73"  # observed auth from capture (0x02 + "pass")

# 18 eyes-animation frames captured in order (AA F9 …). Index is 1-based.
# Extracted from eyes_unique_aaf9.csv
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
    print(f"NOTIFY [{sender}]:", data.hex())

async def connect_and_auth(name: str = "Animated Skelly", max_retries: int = 3) -> BleakClient:
    """Connect to skeleton and authenticate with retry logic"""
    
    # Try known MAC address first if available
    known_mac = "24:F4:95:CA:21:91"
    
    for attempt in range(max_retries):
        try:
            print(f"Connection attempt {attempt + 1}/{max_retries}")
            
            # Try direct connection to known MAC first
            if attempt == 0:
                print(f"Trying direct connection to known MAC: {known_mac}")
                client = BleakClient(known_mac)
            else:
                # Fall back to discovery
                print(f"Scanning for '{name}'...")
                dev = None
                for d in await BleakScanner.discover(timeout=8.0):
                    if d.name and name.lower() in d.name.lower():
                        print(f"Found: {d.name} ({d.address})")
                        dev = d
                        break
                if not dev:
                    print(f"Device not found in scan, attempt {attempt + 1}")
                    continue
                client = BleakClient(dev)
            
            print("Attempting to connect...")
            await client.connect()
            print("Connected!")
            
            # Give device time to settle after connection
            await asyncio.sleep(1.0)
            
            print("Enabling notifications...")
            await client.start_notify(NOTIFY_UUID, on_notify)
            await asyncio.sleep(0.5)  # Let notifications settle
            
            # Send captured auth
            print("Sending authentication...")
            await client.write_gatt_char(WRITE_UUID, hx(AUTH), response=False)
            await asyncio.sleep(1.0)  # Give more time for auth response
            print("Authentication sent!")
            
            return client
            
        except Exception as e:
            print(f"Connection attempt {attempt + 1} failed: {e}")
            try:
                if 'client' in locals():
                    await client.disconnect()
            except:
                pass
            
            if attempt < max_retries - 1:
                print(f"Retrying in 2 seconds...")
                await asyncio.sleep(2)
            else:
                print("All connection attempts failed")
                raise RuntimeError(f"Failed to connect after {max_retries} attempts: {e}")

async def eyes_mode(client: BleakClient, n: int):
    """Set eyes to animation mode n (1-18)"""
    if not (1 <= n <= len(EYES_FRAMES)):
        raise ValueError(f"eyes_mode out of range (1..{len(EYES_FRAMES)})")
    frame = EYES_FRAMES[n-1]
    print(f"TX eyes {n}:", frame)
    await client.write_gatt_char(WRITE_UUID, hx(frame), response=False)
    await asyncio.sleep(0.35)

async def demo_cycle(client: BleakClient):
    """Demo: cycle through first few eye animations"""
    print("\n=== Demo: Cycling through eye animations ===")
    for n in range(1, min(6, len(EYES_FRAMES) + 1)):  # Show first 5
        print(f"Setting eyes to mode {n}...")
        await eyes_mode(client, n)
        await asyncio.sleep(2.0)  # Hold each animation for 2 seconds

async def interactive_mode(client: BleakClient):
    """Interactive mode for manual control"""
    print(f"\n=== Interactive Mode ===")
    print(f"Available eye animations: 1-{len(EYES_FRAMES)}")
    print("Commands:")
    print("  <number>  - Set eye animation (1-18)")
    print("  demo      - Run demo cycle")
    print("  quit      - Exit")
    
    while True:
        try:
            cmd = input("\n> ").strip().lower()
            
            if cmd in ['quit', 'q', 'exit']:
                break
            elif cmd == 'demo':
                await demo_cycle(client)
            elif cmd.isdigit():
                n = int(cmd)
                if 1 <= n <= len(EYES_FRAMES):
                    await eyes_mode(client, n)
                else:
                    print(f"Invalid number. Use 1-{len(EYES_FRAMES)}")
            else:
                print("Invalid command. Type a number (1-18), 'demo', or 'quit'")
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")

def print_troubleshooting_tips():
    """Print troubleshooting tips for connection issues"""
    print("\n=== TROUBLESHOOTING TIPS ===")
    print("1. Make sure the skeleton is powered ON")
    print("2. Make sure Bluetooth is enabled on your computer")
    print("3. Try turning the skeleton OFF and ON again")
    print("4. Make sure no other devices are connected to the skeleton")
    print("5. Try moving closer to the skeleton (within 3 feet)")
    print("6. On Windows, try running as Administrator")
    print("7. Check Windows Bluetooth settings - skeleton might need to be 'paired'")
    print("8. If previously paired, try 'forgetting' the device and reconnecting")

async def main():
    """Main function"""
    try:
        client = await connect_and_auth()
        
        # Quick demo
        await demo_cycle(client)
        
        # Interactive mode
        await interactive_mode(client)
        
        print("Disconnecting...")
        await client.disconnect()
        print("Disconnected!")
        
    except Exception as e:
        print(f"Error: {e}")
        print_troubleshooting_tips()

if __name__ == "__main__":
    print("=== Animated Skeleton BLE Control ===")
    print("This script controls the Home Depot 6.5' Animatronic Skeleton")
    print("Make sure the skeleton is powered on and in pairing mode")
    print()
    asyncio.run(main())