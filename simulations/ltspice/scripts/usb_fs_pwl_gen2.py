import math
import os
import random

from usb_fs_pwl_gen import build_packet_bits


def generate_split_pwl_files(
    packet_events: list[tuple[str, str, dict]],
    output_dir: str = ".",
    sequence_name: str = "usb_transaction",
    delay_before_transaction: float = 0.0,
    t_bit: float = 83.3333e-9,
    t_rise: float = 10.0e-9,
    idle_bits_before: int = 4,
    inter_packet_bits: int = 6,
    idle_bits_after: int = 4,
    v_high: float = 1.0,
    v_low: float = 0.0,
):
    """Write PWL files and a sequence-select include in output_dir/sequence_name.

    Each packet event is ``(role, packet_type, kwargs)``, where role is
    ``"host"`` or ``"device"``. Event order defines the shared bus timing.
    delay_before_transaction is an additional delay in seconds before idle_bits_before.
    Include the generated usb_fs_pwl_sources.inc from the parent netlist to select it.
    """
    if (
        not sequence_name
        or sequence_name in (".", "..")
        or os.path.basename(sequence_name) != sequence_name
    ):
        raise ValueError("sequence_name must be a single folder name")
    if not math.isfinite(delay_before_transaction) or delay_before_transaction < 0:
        raise ValueError(
            "delay_before_transaction must be a finite non-negative number of seconds"
        )

    sides = {
        role: {
            "dp": [(0.0, v_high)],
            "dm": [(0.0, v_low)],
            "oe": [(0.0, v_low)],
        }
        for role in ("host", "device")
    }

    t = delay_before_transaction + idle_bits_before * t_bit

    for event_index, (role, packet_type, packet_kwargs) in enumerate(packet_events):
        if role not in sides:
            raise ValueError(f"Unknown packet role: {role}")

        bits = build_packet_bits(packet_type, **packet_kwargs)
        side = sides[role]
        dp_pts, dm_pts, oe_pts = side["dp"], side["dm"], side["oe"]

        dp_pts.append((t - t_rise, v_high))
        dm_pts.append((t - t_rise, v_low))
        oe_pts.extend([(t - t_rise, v_low), (t, v_high)])

        dp_curr, dm_curr = v_high, v_low
        for bit in bits:
            if bit == "0":
                dp_pts.append((t, dp_curr))
                dm_pts.append((t, dm_curr))
                dp_curr, dm_curr = dm_curr, dp_curr
                dp_pts.append((t + t_rise, dp_curr))
                dm_pts.append((t + t_rise, dm_curr))
            t += t_bit

        dp_pts.extend([(t, dp_curr), (t + t_rise, v_low)])
        dm_pts.extend([(t, dm_curr), (t + t_rise, v_low)])
        t += 2 * t_bit

        dp_pts.extend([(t, v_low), (t + t_rise, v_high)])
        dm_pts.extend([(t, v_low), (t + t_rise, v_low)])
        t += t_bit

        oe_pts.extend([(t, v_high), (t + t_rise, v_low)])
        if event_index < len(packet_events) - 1:
            t += inter_packet_bits * t_bit

    t += idle_bits_after * t_bit
    for side in sides.values():
        side["dp"].append((t, v_high))
        side["dm"].append((t, v_low))
        side["oe"].append((t, v_low))

    sequence_dir = os.path.join(output_dir, sequence_name)
    os.makedirs(sequence_dir, exist_ok=True)
    files = {
        f"{role}_{signal}.txt": points
        for role, side in sides.items()
        for signal, points in side.items()
    }

    for filename, points in files.items():
        filepath = os.path.join(sequence_dir, filename)
        with open(filepath, "w", encoding="utf-8") as file:
            for time_val, volt_val in points:
                file.write(f"{time_val:.12e} {volt_val:.3f}\n")

    include_path = os.path.join(sequence_dir, "usb_fs_pwl_sources.inc")
    with open(include_path, "w", encoding="utf-8") as file:
        file.write(
            ".subckt USB_FS_PWL_INPUTS "
            "HOST_DP_DATA HOST_DM_DATA HOST_OE_DATA "
            "DEVICE_DP_DATA DEVICE_DM_DATA DEVICE_OE_DATA\n"
        )
        for role in ("host", "device"):
            role_name = role.upper()
            for signal in ("dp", "dm", "oe"):
                filename = f"{role}_{signal}.txt"
                file.write(
                    f'V_{role_name}_{signal.upper()} '
                    f'{role_name}_{signal.upper()}_DATA 0 PWL FILE="{filename}"\n'
                )
        file.write(".ends USB_FS_PWL_INPUTS\n")

    print(f"Generated {len(files)} PWL files for sequence '{sequence_name}'.")
    print(f"Total simulation duration: {t * 1e6:.2f} us")


if __name__ == "__main__":
    output_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    usb_transaction = [
        ("host", "OUT", {"addr": 1, "endp": 2}),
        ("host", "DATA0", {"payload": [0xDE, 0xAD, 0xFF, 0x01]}),
        ("device", "ACK", {}),
    ]

    generate_split_pwl_files(
        usb_transaction,
        output_dir=output_dir,
        sequence_name="usb_pwl_out_data0_ack",
        delay_before_transaction=0.0,
        v_high=1.0,
    )

    random_source = random.Random(0x64A11CE)
    random_payload = [random_source.getrandbits(8) for _ in range(64)]
    response_payloads = [
        ("random", random_payload),
        ("alt55aa", [0x55, 0xAA] * 32),
        ("ff00", [0xFF] * 32 + [0x00] * 32),
    ]

    for pattern_name, payload in response_payloads:
        device_response = [
            ("host", "IN", {"addr": 1, "endp": 2}),
            ("device", "DATA0", {"payload": payload}),
            ("host", "ACK", {}),
        ]
        generate_split_pwl_files(
            device_response,
            output_dir=output_dir,
            sequence_name=f"usb_pwl_device_in_64b_{pattern_name}",
            delay_before_transaction=0.0,
            v_high=1.0,
        )

    iso_random_source = random.Random(0x1023A11CE)
    iso_random_payload = [iso_random_source.getrandbits(8) for _ in range(1023)]
    # Isochronous transactions have no handshake packet.
    iso_device_response = [
        ("host", "IN", {"addr": 1, "endp": 2}),
        ("device", "DATA0", {"payload": iso_random_payload}),
    ]
    generate_split_pwl_files(
        iso_device_response,
        output_dir=output_dir,
        sequence_name="usb_pwl_device_in_1023b_random",
        delay_before_transaction=0.0,
        v_high=1.0,
    )
