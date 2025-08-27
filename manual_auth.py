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
    print(f"\n>>> RX: {response}")
    
    # Extract the 16-byte challenge if this is a standard response
    if len(response) == 34 and response.startswith('01'):
        latest_challenge = response[2:]  # Remove the '01' prefix
        print(f">>> CHALLENGE EXTRACTED: {latest_challenge}")
        print(f">>> TO ECHO, TYPE: 02 {' '.join(latest_challenge[i:i+2] for i in range(0, len(latest_challenge), 2))}")
    
    if log_file:
        log_file.write(f"[{timestamp}] RX: {response}\n")
        log_file.flush()

async def send_command(client, command):
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"TX: {command}")
    if log_file:
        log_file.write(f"[{timestamp}] TX: {command}\n")
        log_file.flush()
    await client.write_gatt_char(CHAR_WRITE, bytes.fromhex(command.replace(" ", "")), response=False)

async def main():
    global log_file, latest_challenge
    
    print("=== MANUAL JieLi RCSP Authentication ===")
    print("Commands:")
    print("  'challenge' or 'c' -> Send 00 01 to get fresh challenge")
    print("  'echo' or 'e' -> Echo the latest challenge with 02 prefix")
    print("  '00 XX' -> Send any hex command")
    print("  'quit' or 'q' -> Exit")
    
    # Open log file
    log_filename = f"manual_auth_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    log_file = open(log_filename, 'w')
    print(f"Logging to: {log_filename}")
    
    print(f"\nConnecting to {ADDRESS}...")
    try:
        async with BleakClient(ADDRESS, timeout=15.0) as client:
            await client.start_notify(CHAR_NOTIFY, on_notify)
            print(">>> CONNECTED! Ready for manual commands...")
            print(">>> TIP: Type 'challenge' first, then immediately 'echo' when you see the response")
            
            while True:
                try:
                    cmd = input("\n> ").strip().lower()
                    
                    if cmd in ['quit', 'q']:
                        break
                    elif cmd in ['challenge', 'c']:
                        await send_command(client, "00 01")
                    elif cmd in ['echo', 'e']:
                        if latest_challenge:
                            echo_cmd = f"02{latest_challenge}"
                            await send_command(client, echo_cmd)
                            latest_challenge = None  # Clear after use
                        else:
                            print("No challenge available. Type 'challenge' first.")
                    elif cmd:
                        # Assume it's a hex command
                        try:
                            await send_command(client, cmd)
                        except:
                            print(f"Invalid hex command: {cmd}")
                            
                    # Small delay to see responses
                    await asyncio.sleep(0.3)
                    
                except (EOFError, KeyboardInterrupt):
                    break
            
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure the skeleton is awake and not connected to another device!")
    finally:
        if log_file:
            log_file.close()
            print(f"Log saved to: {log_filename}")

if __name__ == "__main__":
    asyncio.run(main())