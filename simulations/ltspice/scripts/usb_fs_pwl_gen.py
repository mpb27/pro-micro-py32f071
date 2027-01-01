import os

from libassert import ASSERT

# ==============================================================================
# USB Full-Speed (12 Mbps) PWL Waveform Generator for LTspice
# ==============================================================================
# Generates three Piece-Wise Linear (PWL) files:
#   1. dp.txt : Logic-level stimulus for D+ driver input (0V or 3.3V)
#   2. dm.txt : Logic-level stimulus for D- driver input (0V or 3.3V)
#   3. oe.txt : Output Enable for tri-state driver (3.3V = Driving, 0V = Hi-Z)
# ==============================================================================

# USB 2.0 Standard PIDs (4-bit PID + 4-bit bitwise complement, transmitted LSB first)
PIDS = {
    "OUT":   0b11100001,  # 0xE1 -> LSB first: 1000 0111
    "IN":    0b01101001,  # 0x69 -> LSB first: 1001 0110
    "SOF":   0b10100101,  # 0xA5 -> LSB first: 1010 0101
    "SETUP": 0b00101101,  # 0x2D -> LSB first: 1011 0100
    "DATA0": 0b11000011,  # 0xC3 -> LSB first: 1100 0011
    "DATA1": 0b01001011,  # 0x4B -> LSB first: 1101 0010
    "ACK":   0b11010010,  # 0xD2 -> LSB first: 0100 1011
    "NAK":   0b01011010,  # 0x5A -> LSB first: 0101 1010
    "STALL": 0b00011110,  # 0x1E -> LSB first: 0111 1000
}


def byte_to_lsb_bits(byte_val: int, num_bits: int = 8) -> str:
    """Converts an integer into an LSB-first binary string of length num_bits."""
    return "".join(str((byte_val >> i) & 1) for i in range(num_bits))


def calc_crc5(data_bits: str) -> str:
    """
    Calculates USB CRC5 (polynomial x^5 + x^2 + 1) over an LSB-first bit string
    (typically 11 bits: 7-bit address + 4-bit endpoint, or 11-bit frame number).
    Returns a 5-bit LSB-first inverted CRC string ready for transmission.
    """
    crc = 0x1F  # Initial remainder: all 1s
    for bit_char in data_bits:
        bit = int(bit_char)
        feedback = (crc & 1) ^ bit
        crc >>= 1
        if feedback:
            crc ^= 0x14

    crc ^= 0x1F
    return "".join(str((crc >> i) & 1) for i in range(5))


def calc_crc16(data_bytes: list[int]) -> str:
    """
    Calculates USB CRC16 (polynomial x^16 + x^15 + x^2 + 1) over payload bytes.
    Returns a 16-bit inverted CRC string ready for transmission.
    """
    crc = 0xFFFF  # Initial remainder: all 1s
    for byte in data_bytes:
        for i in range(8):
            bit = (byte >> i) & 1  # Process LSB first
            feedback = (crc & 1) ^ bit
            crc >>= 1
            if feedback:
                crc ^= 0xA001

    crc ^= 0xFFFF
    return "".join(str((crc >> i) & 1) for i in range(16))


def bit_stuff(bitstream: str) -> str:
    """
    Inserts a '0' after every six consecutive '1's to guarantee clock recovery
    transitions in the NRZI signal (USB 2.0 spec section 7.1.9).
    Note: Applied to PID + Payload + CRC, NOT to the SYNC pattern.
    """
    stuffed = []
    ones_count = 0
    for bit in bitstream:
        stuffed.append(bit)
        if bit == "1":
            ones_count += 1
            if ones_count == 6:
                stuffed.append("0")  # Insert stuffed '0'
                ones_count = 0
        else:
            ones_count = 0
    return "".join(stuffed)


def build_packet_bits(packet_type: str, **kwargs) -> str:
    """
    Assembles a complete un-encoded bitstream (SYNC + Bit-Stuffed [PID + Body + CRC]).

    Supported packet types:
      - Handshake ("ACK", "NAK", "STALL"): no extra args
      - Token ("OUT", "IN", "SETUP"): addr=<0..127>, endp=<0..15>
      - Start-of-Frame ("SOF"): frame=<0..2047>
      - Data ("DATA0", "DATA1"): payload=<list of ints, e.g. [0x12, 0x34]>
    """
    if packet_type not in PIDS:
        raise ValueError(f"Unknown packet type: {packet_type}")

    # 1. SYNC Pattern: 7 zeros followed by 1 one (transmitted before bit-stuffing)
    sync_bits = "00000001"

    # 2. PID Field (8 bits, LSB first)
    pid_bits = byte_to_lsb_bits(PIDS[packet_type], 8)

    # 3. Packet Body + CRC
    if packet_type in ("ACK", "NAK", "STALL"):
        body_and_crc = ""

    elif packet_type in ("OUT", "IN", "SETUP"):
        addr = kwargs.get("addr", 0)
        endp = kwargs.get("endp", 0)
        ASSERT(type(addr) is int and 0 <= addr <= 127, "USB address must be in range 0..127", addr=addr)
        ASSERT(type(endp) is int and 0 <= endp <= 15, "USB endpoint must be in range 0..15", endp=endp)
        addr_bits = byte_to_lsb_bits(addr, 7)
        endp_bits = byte_to_lsb_bits(endp, 4)
        token_data = addr_bits + endp_bits
        body_and_crc = token_data + calc_crc5(token_data)

    elif packet_type == "SOF":
        frame = kwargs.get("frame", 1)
        ASSERT(type(frame) is int and 0 <= frame <= 2047, "USB frame number must be in range 0..2047", frame=frame)
        frame_bits = byte_to_lsb_bits(frame, 11)
        body_and_crc = frame_bits + calc_crc5(frame_bits)

    elif packet_type in ("DATA0", "DATA1"):
        payload = kwargs.get("payload", [])
        ASSERT(isinstance(payload, list), "USB payload must be a list of bytes", payload=payload)
        for byte in payload:
            ASSERT(type(byte) is int and 0 <= byte <= 255, "USB payload bytes must be in range 0..255", byte=byte)
        payload_bits = "".join(byte_to_lsb_bits(b, 8) for b in payload)
        body_and_crc = payload_bits + calc_crc16(payload)

    # Apply bit-stuffing to everything after SYNC
    stuffed_body = bit_stuff(pid_bits + body_and_crc)
    return sync_bits + stuffed_body


def generate_pwl_files(
    packets: list[tuple[str, dict]],
    output_dir: str = ".",
    t_bit: float = 83.3333e-9,  # 1 / 12 MHz = 83.33 ns per bit
    t_rise: float = 10.0e-9,   # 10 ns rise/fall edge (USB FS spec: 4ns - 20ns)
    idle_bits_before: int = 4, # Bus idle time before first packet
    inter_packet_bits: int = 6,# Bus Hi-Z gap between multiple packets
    idle_bits_after: int = 4,  # Bus idle time after last packet
    v_high: float = 3.3,       # Logic High voltage (3.3V)
    v_low: float = 0.0,        # Logic Low voltage (0.0V)
):
    """
    Converts a sequence of USB packets into NRZI + EOP PWL time-voltage pairs
    and writes dp.txt, dm.txt, and oe.txt for LTspice.
    """
    # Initialize PWL point lists as (time_in_seconds, voltage)
    # Start in Idle J-state (D+ = High, D- = Low) with Output Enable Low (Hi-Z)
    dp_pts = [(0.0, v_high)]
    dm_pts = [(0.0, v_low)]
    oe_pts = [(0.0, v_low)]

    t = idle_bits_before * t_bit

    for pkt_idx, (pkt_type, pkt_kwargs) in enumerate(packets):
        bits = build_packet_bits(pkt_type, **pkt_kwargs)

        # --- 1. Assert Output Enable (OE) ---
        # Pre-load driver inputs to J-state (D+=3.3V, D-=0V) right before enabling
        dp_pts.append((t - t_rise, v_high))
        dm_pts.append((t - t_rise, v_low))
        oe_pts.extend([(t - t_rise, v_low), (t, v_high)])

        # Track current differential line state: J -> (3.3, 0.0), K -> (0.0, 3.3)
        dp_curr, dm_curr = v_high, v_low

        # --- 2. NRZI Data Encoding ---
        # Rule: '0' causes a state transition (J<->K); '1' holds previous state.
        for bit in bits:
            if bit == "0":
                # Hold voltage up to transition edge, then slew to opposite state
                dp_pts.append((t, dp_curr))
                dm_pts.append((t, dm_curr))

                dp_curr, dm_curr = dm_curr, dp_curr  # Swap J <-> K

                dp_pts.append((t + t_rise, dp_curr))
                dm_pts.append((t + t_rise, dm_curr))

            t += t_bit

        # --- 3. End of Packet (EOP) ---
        # Phase A: Single-Ended Zero (SE0 -> both D+ and D- driven Low for 2 bit times)
        dp_pts.extend([(t, dp_curr), (t + t_rise, v_low)])
        dm_pts.extend([(t, dm_curr), (t + t_rise, v_low)])
        t += 2 * t_bit

        # Phase B: Drive J-state (D+ High, D- Low) for 1 bit time before releasing bus
        dp_pts.extend([(t, v_low), (t + t_rise, v_high)])
        dm_pts.extend([(t, v_low), (t + t_rise, v_low)])
        t += t_bit

        # --- 4. Release Bus (Tri-state / Hi-Z) ---
        # De-assert OE so host 15k pulldowns and device 1.5k pull-up take over
        oe_pts.extend([(t, v_high), (t + t_rise, v_low)])

        # Add inter-packet delay (bus remains in Hi-Z Idle J)
        if pkt_idx < len(packets) - 1:
            t += inter_packet_bits * t_bit

    # Extend simulation end time so final idle state is clearly visible
    t += idle_bits_after * t_bit
    dp_pts.append((t, v_high))
    dm_pts.append((t, v_low))
    oe_pts.append((t, v_low))

    # Write PWL files to disk
    os.makedirs(output_dir, exist_ok=True)
    files = {"dp.txt": dp_pts, "dm.txt": dm_pts, "oe.txt": oe_pts}

    for filename, points in files.items():
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            for time_val, volt_val in points:
                # 12 significant digits avoids LTspice floating-point timestamp collisions
                f.write(f"{time_val:.12e} {volt_val:.3f}\n")

    print(f"Generated {len(files)} PWL files in '{os.path.abspath(output_dir)}':")
    print(f"Total simulation duration: {t * 1e6:.2f} us")


# ==============================================================================
# Example Usage: Simulate a Complete USB OUT Transaction (OUT -> DATA0 -> ACK)
# ==============================================================================
if __name__ == "__main__":
    usb_transaction = [
        # 1. Host sends OUT token to Device Address 1, Endpoint 2
        ("OUT",   {"addr": 1, "endp": 2}),
        # 2. Host sends DATA0 packet containing 4 bytes (includes 6 consecutive 1s to test bit-stuffing)
        ("DATA0", {"payload": [0xDE, 0xAD, 0xFF, 0x01]}),
        # 3. Peripheral replies with ACK handshake
        ("ACK",   {}),
    ]

    generate_pwl_files(
        packets=usb_transaction,
        output_dir=".",     # Saves dp.txt, dm.txt, oe.txt in current directory
        t_rise=10.0e-9,     # 10 ns edge rate
    )
