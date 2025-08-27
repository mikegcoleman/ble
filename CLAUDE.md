# BLE Skeleton Control Analysis

## Project Overview
Working on controlling an "Animated Skeleton" BLE device using Python and the `bleak` library.

## Device Details
- **MAC Address**: `24:f4:95:ca:21:91`
- **Write Characteristic**: `0000ae01-0000-1000-8000-00805f9b34fb` (AE01)
- **Notify Characteristic**: `0000ae02-0000-1000-8000-00805f9b34fb` (AE02)

## Key Findings from Log Analysis

### Commands That Generate Responses
Only these 3 commands generate responses from the skeleton:
- `00 01` → Response pattern: `01[32-char hex]`
- `00 02` → Response pattern: `01[32-char hex]` 
- `00 03` → Response pattern: `01[32-char hex]`

### Response Analysis
1. **All responses start with `01`** - likely a status/acknowledgment byte
2. **32-character hex strings follow** - appears to be random/timestamped data
3. **Responses are different each time** the same command is sent:
   - `00 01` gave: `010324c22b76fd3aa416a87aea07d685dd`, then `01c34405965ec5f8b4523991234114ad91`
   - `00 02` gave: `014ca96db48f6121bfe2553211736b942f`, then `01dc754a39c62951dd54d31a9f8e060f05`
   - `00 03` gave: `017c575f23e395bf33a2a02272f9add7c7`, then `01b2b67a467273f630baacb7db00711f6e`

### Commands Tested With No Response
- Single bytes: `01`, `02`, `03`, `04`, `05`
- FF-prefixed: `FF 01`, `FF 02`, `FF 03`
- Reverse patterns: `01 00`, `02 00`, `03 00`
- Higher values: `10 00`, `11 00`, `12 00`
- A0/B0 patterns: `A0 01`, `A0 02`, `A0 03`, `B0 01`, `B0 02`, `B0 03`
- Original AA patterns: `AA AA 00 01`, `AA AA 00 02`, `AA AA 00 03`, etc.
- Movement patterns: `20 01`, `20 02`, `21 01`, `21 02`

## Environment Issues
- **WSL2**: Bluetooth/BLE not available (BlueZ service missing)
- **Windows**: Script works properly with Python + bleak

## Next Steps for Analysis
1. **Test if `00 01/02/03` cause physical movement** - watch skeleton during commands
2. **Explore more `00 XX` patterns**: Try `00 04`, `00 05`, `00 06`, etc.
3. **Test response timing consistency** - send same commands multiple times quickly
4. **Decode response format** - the 32-char hex might contain status/sensor data
5. **Try sequential commands** - send `00 01` then `00 02` quickly to see interactions

## Current Script Status
The `test.py` script is working and logs all TX/RX to timestamped files. It:
- Scans for devices first
- Connects using `async with BleakClient`
- Tests multiple command patterns automatically
- Logs everything with timestamps
- Switches to manual mode after automated testing

## Command to Run Analysis
Run from Windows command prompt in the project directory:
```cmd
python test.py
```

The script will automatically test patterns and log results for analysis.