import asyncio, binascii
from bleak import BleakClient, BleakScanner
from datetime import datetime

ADDRESS = "24:f4:95:ca:21:91" 
CHAR_WRITE = "0000ae01-0000-1000-8000-00805f9b34fb"
CHAR_NOTIFY = "0000ae02-0000-1000-8000-00805f9b34fb"

log_file = None
latest_challenge = None

def on_notify(_, data: bytearray):
    global latest_challenge
    response = binascii.hexlify(data).decode()
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"RX: {response}")
    
    # Extract the 16-byte challenge if this is a standard response
    if len(response) == 34 and response.startswith('01'):
        latest_challenge = response[2:]  # Remove the '01' prefix
        print(f"    -> Extracted challenge: {latest_challenge}")
    
    if log_file:
        log_file.write(f"[{timestamp}] RX: {response}\n")
        log_file.flush()

async def send_command(client, command, wait_time=0.5):
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"TX: {command}", end=" ... ")
    if log_file:
        log_file.write(f"[{timestamp}] TX: {command}\n")
        log_file.flush()
    await client.write_gatt_char(CHAR_WRITE, bytes.fromhex(command.replace(" ", "")), response=False)
    await asyncio.sleep(wait_time)
    print("sent")

async def main():
    global log_file, latest_challenge
    
    print("JieLi RCSP Live Authentication Test")
    print("Get fresh challenge -> immediate echo response")
    
    # Open log file
    log_filename = f"skeleton_live_auth_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    log_file = open(log_filename, 'w')
    print(f"Logging to: {log_filename}")
    
    print(f"Connecting to {ADDRESS}...")
    try:
        async with BleakClient(ADDRESS, timeout=12.0) as client:
            await client.start_notify(CHAR_NOTIFY, on_notify)
            print("Connected! Starting live authentication...")
            
            for attempt in range(3):
                print(f"\n=== ATTEMPT {attempt + 1} ===")
                
                # Get fresh challenge
                print("Getting fresh challenge...")
                await send_command(client, "00 01", wait_time=1.2)
                
                if latest_challenge:
                    # Immediately try echo response
                    echo_cmd = f"02 {latest_challenge}"
                    print(f"Sending echo response: {echo_cmd}")
                    await send_command(client, echo_cmd, wait_time=1.5)
                else:
                    print("No challenge received, trying next attempt...")
                
                # Reset for next attempt
                latest_challenge = None
            
            # Try a few more standard commands to see if anything changed
            print("\n=== POST-AUTH TESTING ===")
            print("Testing if authentication unlocked new responses...")
            for cmd in ["00 01", "00 02", "01 00", "20 01", "30 00"]:
                await send_command(client, cmd)
            
            print("\n=== LIVE AUTH TEST COMPLETE ===")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if log_file:
            log_file.close()
            print(f"Log saved to: {log_filename}")

asyncio.run(main())