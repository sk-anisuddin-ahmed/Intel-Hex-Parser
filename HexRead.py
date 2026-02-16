from pathlib import Path
import os

class Hex_Read():
    def __init__(self):
        self.data = {}
        pass

    def Hex_Decode(self, path=""):
        data = {}

        Extended_Segment = 0
        Start_Segment = 0
        Extended_Linear = 0
        Start_Linear = 0

        with open(path, "r") as file:
            for line in file:
                if line.startswith(":"):
                    line = line.strip()
                    start_code = line[0]
                    byte_count = int(line[1:3], 16)
                    address = int(line[3:7], 16)
                    record_type = int(line[7:9], 16)
                    data_bytes = line[9:-2]
                    checksum = int(line[-2:], 16)

                    match record_type:
                        case 0x00:  # Data Record
                            # Validate checksum with original address
                            orig_address = address
                            chksum_cal = byte_count + (orig_address >> 8) + (orig_address & 0xFF) + record_type
                            chksum_cal += sum(int(data_bytes[i:i+2], 16) for i in range(0, len(data_bytes), 2))
                            chksum_cal = (0x100 - (chksum_cal & 0xFF)) & 0xFF
                            if chksum_cal != checksum:
                                print(f"Checksum mismatch: calculated 0x{chksum_cal:02X}, expected 0x{checksum:02X}")
                                continue
                            
                            # Calculate absolute address after validation
                            if Extended_Linear != 0:
                                address = (Extended_Linear << 16) + orig_address
                            elif Extended_Segment != 0:
                                address = (Extended_Segment << 4) + orig_address
                            else:
                                address = orig_address
                            
                            # Store data 2 bytes per address
                            for i in range(0, len(data_bytes), 4):
                                byte_val = int(data_bytes[i:i+4], 16)
                                entry = {"value": byte_val}
                                if i == 0:
                                    entry["checksum"] = checksum
                                data[address] = entry
                                address += 2

                        case 0x01:  # End of File
                            break

                        case 0x02:  # Extended Segment Address
                            Extended_Segment = int(data_bytes, 16)

                        case 0x03:  # Start Segment Address
                            Start_Segment = int(data_bytes, 16)

                        case 0x04:  # Extended Linear Address
                            Extended_Linear = int(data_bytes, 16)

                        case 0x05:  # Start Linear Address
                            Start_Linear = int(data_bytes, 16)

                        case _:  # Unknown Record Type
                            print(f"Unhandled record type: {record_type}")

        self.data = data
        return self.Hex_Decoded_File_Print(path)

    def Hex_Decoded_File_Print(self, path=""):
        base_name = os.path.basename(path)
        base_name = base_name.replace(".hex", "")
        output_file_name = base_name + "_Hex_Parsed.csv"
        assets = Path("assets")
        assets.mkdir(parents=True, exist_ok=True)
        output_path = assets / output_file_name

        with open(output_path, "w") as file:
            file.write("Address,Data,Checksum\n")
            for address in sorted(self.data.keys()):
                entry = self.data[address]
                checksum = entry.get("checksum")
                checksum_text = f"0x{checksum:02X}" if checksum is not None else ""
                file.write(f"0x{address:04X},0x{entry['value']:04X},{checksum_text}\n")
        return output_path