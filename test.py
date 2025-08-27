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
    await asyncio.sleep(1)  # Wait 1 second
    print("sent")  # Confirm command was sent

async def scan_devices():
    print("Scanning for BLE devices...")
    devices = await BleakScanner.discover(timeout=10.0)
    print(f"Found {len(devices)} devices:")
    
    target_found = False
    for device in devices:
        name = device.name or "Unknown"
        rssi = f" (RSSI: {device.rssi})" if hasattr(device, 'rssi') and device.rssi else ""
        print(f"  {device.address} - {name}{rssi}")
        
        if device.address.lower() == ADDRESS.lower():
            target_found = True
            print(f"  *** TARGET DEVICE FOUND: {device.address} ***")
    
    if not target_found:
        print(f"  *** TARGET DEVICE {ADDRESS} NOT FOUND ***")
    
    return target_found

async def main():
    global log_file
    
    # First scan for devices
    device_found = await scan_devices()
    
    if not device_found:
        print("\nTarget device not found. Make sure:")
        print("1. Device is powered on")
        print("2. Device is in pairing/discoverable mode")
        print("3. Device is not connected to another app")
        return
    
    # Open log file
    log_filename = f"skeleton_commands_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    log_file = open(log_filename, 'w')
    print(f"\nLogging to: {log_filename}")
    
    print(f"Connecting to {ADDRESS}...")
    async with BleakClient(ADDRESS, timeout=15.0) as client:
        await client.start_notify(CHAR_NOTIFY, on_notify)
        print("Connected and notifications enabled. Starting command testing...")
        
        try:
            # Test various command patterns - skeleton devices often use different formats
            commands = [
                # Original pattern that worked before
                "AA AA 00 01",
                # Try basic commands
                "01", "02", "03", "04", "05",
                # Try different headers
                "FF 01", "FF 02", "FF 03",
                "00 01", "00 02", "00 03",
                # Try skeleton-specific patterns
                "01 00", "02 00", "03 00",
                "10 00", "11 00", "12 00",
                # Common BLE command patterns
                "A0 01", "A0 02", "A0 03",
                "B0 01", "B0 02", "B0 03",
                # Try your original working pattern variations
                "AA AA 00 01", "AA AA 00 02", "AA AA 00 03",
                "AA AA 01 01", "AA AA 01 02", "AA AA 01 03",
                # Movement commands (common patterns)
                "20 01", "20 02", "21 01", "21 02",
            ]
            
            print(f"Testing {len(commands)} different command patterns...")
            print("Watch your skeleton for any movement and note which commands work!\n")
            
            for command in commands:
                await send_command(client, command)
            
            print("\n=== EXTENDED TESTING MODE ===")
            print("Now testing extended 00 XX patterns and other potential commands...")
            
            # Extended testing - more comprehensive exploration
            extended_commands = []
            
            # Test all 00 XX patterns from 04 to FF
            for i in range(4, 256):
                extended_commands.append(f"00 {i:02X}")
            
            # Test various other headers with different payloads
            for header in ["01", "02", "03", "10", "11", "20", "21", "30", "40", "50", "60", "70", "80", "90", "A0", "B0", "C0", "D0", "E0", "F0", "FF"]:
                for payload in ["01", "02", "03", "04", "05", "10", "20", "FF"]:
                    extended_commands.append(f"{header} {payload}")
            
            # Test 3-byte patterns
            for prefix in ["AA AA", "FF FF", "00 00", "11 22", "AB CD"]:
                for suffix in ["01", "02", "03", "04", "05", "10", "20", "FF"]:
                    extended_commands.append(f"{prefix} {suffix}")
            
            # Test single byte commands higher range
            for i in range(10, 256):
                extended_commands.append(f"{i:02X}")
            
            print(f"Testing {len(extended_commands)} extended command patterns...")
            print("This will take several minutes. Watch for any skeleton movement!\n")
            
            for i, command in enumerate(extended_commands):
                if i % 50 == 0:
                    print(f"Progress: {i}/{len(extended_commands)} commands tested...")
                await send_command(client, command)
            
            print("\n=== ALL EXTENDED TESTING COMPLETE ===")
            print("Automated testing complete. Press Ctrl+C to exit or enter manual commands:")
            
            # Switch to manual mode
            while True:
                line = input("> ").strip()
                if not line: 
                    continue
                await send_command(client, line)
                
        except (EOFError, KeyboardInterrupt):
            pass
        finally:
            await client.stop_notify(CHAR_NOTIFY)
            if log_file:
                log_file.close()
                print(f"\nLog saved to: {log_filename}")

asyncio.run(main())
