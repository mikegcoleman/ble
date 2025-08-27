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
    await asyncio.sleep(0.8)  # Give time for response
    print("sent")

async def main():
    global log_file
    
    print("JieLi RCSP Authentication Test")
    print("Attempting echo authentication challenge...")
    
    # Open log file
    log_filename = f"skeleton_auth_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    log_file = open(log_filename, 'w')
    print(f"Logging to: {log_filename}")
    
    print(f"Connecting to {ADDRESS}...")
    try:
        async with BleakClient(ADDRESS, timeout=10.0) as client:
            await client.start_notify(CHAR_NOTIFY, on_notify)
            print("Connected! Starting authentication sequence...")
            
            # Step 1: Get a fresh challenge
            print("\n=== STEP 1: Get fresh challenge ===")
            await send_command(client, "00 01")
            
            # Wait a bit longer to ensure we captured the response
            await asyncio.sleep(1)
            
            # Step 2: Try echo authentication with the most recent known challenge
            # From the previous run: 01838fb5fb93a7adfa2dbe141a75d36ab8
            # Challenge bytes: 838fb5fb93a7adfa2dbe141a75d36ab8
            print("\n=== STEP 2: Echo authentication attempt ===")
            echo_response = "02 838fb5fb93a7adfa2dbe141a75d36ab8"
            print(f"Sending echo of last known challenge...")
            await send_command(client, echo_response)
            
            # Step 3: Send a few more challenges to get fresh nonces if echo failed
            print("\n=== STEP 3: Get additional fresh challenges ===")
            for cmd in ["00 02", "00 03"]:
                await send_command(client, cmd)
                # Try echo with each fresh response (this would need to be done interactively)
            
            print("\n=== AUTHENTICATION TEST COMPLETE ===")
            print("Check the responses above:")
            print("- Look for different opcode patterns after the echo attempt")
            print("- Different response lengths or structures indicate auth success")
            print("- If still getting 01+16bytes, auth failed - need keyed handshake")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if log_file:
            log_file.close()
            print(f"Log saved to: {log_filename}")

asyncio.run(main())