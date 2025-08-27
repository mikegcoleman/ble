import asyncio, binascii
from bleak import BleakClient, BleakScanner
from datetime import datetime

ADDRESS = "24:f4:95:ca:21:91" 
CHAR_WRITE = "0000ae01-0000-1000-8000-00805f9b34fb"
CHAR_NOTIFY = "0000ae02-0000-1000-8000-00805f9b34fb"

log_file = None

def on_notify(_, data: bytearray):
    response = binascii.hexlify(data).decode()
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"RX: {response}")
    if log_file:
        log_file.write(f"[{timestamp}] RX: {response}\n")
        log_file.flush()

async def send_command(client, command):
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"TX: {command}", end=" ... ")
    if log_file:
        log_file.write(f"[{timestamp}] TX: {command}\n")
        log_file.flush()
    await client.write_gatt_char(CHAR_WRITE, bytes.fromhex(command.replace(" ", "")), response=False)
    await asyncio.sleep(0.5)  # Shorter wait time
    print("sent")

async def main():
    global log_file
    
    print("Quick skeleton test - focusing on promising 00 XX patterns")
    
    # Open log file
    log_filename = f"skeleton_quick_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    log_file = open(log_filename, 'w')
    print(f"Logging to: {log_filename}")
    
    print(f"Connecting to {ADDRESS}...")
    try:
        async with BleakClient(ADDRESS, timeout=10.0) as client:
            await client.start_notify(CHAR_NOTIFY, on_notify)
            print("Connected! Testing 00 XX patterns systematically...")
            
            # First test the known working ones
            print("\n=== TESTING KNOWN WORKING COMMANDS ===")
            for cmd in ["00 01", "00 02", "00 03"]:
                await send_command(client, cmd)
            
            print("\n=== TESTING EXTENDED 00 XX PATTERNS ===")
            # Test 00 04 through 00 20 first (most likely to work)
            for i in range(4, 33):
                await send_command(client, f"00 {i:02X}")
            
            print("\n=== TESTING HIGHER 00 XX PATTERNS ===")
            # Test some higher values that might trigger different actions
            test_values = [0x30, 0x40, 0x50, 0x60, 0x70, 0x80, 0x90, 0xA0, 0xB0, 0xC0, 0xD0, 0xE0, 0xF0, 0xFF]
            for val in test_values:
                await send_command(client, f"00 {val:02X}")
            
            print("\n=== TESTING COMPLETE ===")
            print("Check your skeleton and logs for any responses or movement!")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if log_file:
            log_file.close()
            print(f"Log saved to: {log_filename}")

asyncio.run(main())