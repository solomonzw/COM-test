import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import serial
from colorama import Fore, Style, init

init(autoreset=True)

def main():
    parser = argparse.ArgumentParser(description="Device test runner")
    parser.add_argument("--port", default="COM3", help="Serial port")
    parser.add_argument("--baudrate", type=int, default=115200, help="Baud rate")
    parser.add_argument("--timeout", type=float, default=10.0, help="Test timeout in seconds")
    
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    list_parser = subparsers.add_parser("list", help="List available tests")
    
    run_parser = subparsers.add_parser("run", help="Run a test")
    run_parser.add_argument("test", help="Test name to run")
    run_parser.add_argument("--arg", action="append", default=[], dest="args", help="Test argument as key=value")

    args = parser.parse_args()

    log_dir = Path("logs") / f"session-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file_path = log_dir / "session.jsonl"

    try:
        with serial.Serial(args.port, args.baudrate, timeout=1) as ser, open(log_file_path, "a") as log_file:
            if args.command == "list":
                ser.write(b'{"cmd":"list"}\\n')
            elif args.command == "run":
                test_args = dict(arg.split("=", 1) for arg in args.args)
                cmd = {"cmd": "run", "test": args.test, "args": test_args}
                ser.write(json.dumps(cmd).encode() + b"\\n")

            start_time = time.time()
            error_lines = []
            
            while time.time() - start_time < args.timeout:
                line = ser.readline()
                if not line:
                    continue

                raw_line = line.decode(errors="ignore").strip()
                log_entry = {
                    "host_ts": datetime.now(timezone.utc).isoformat(),
                    "raw": raw_line,
                }

                try:
                    parsed_json = json.loads(raw_line)
                    log_entry["json"] = parsed_json
                    
                    if parsed_json.get("level") == "ERROR":
                        error_lines.append(raw_line)
                        print(Fore.RED + raw_line)
                    elif parsed_json.get("level") == "WARN":
                        print(Fore.YELLOW + raw_line)
                    else:
                        print(raw_line)
                    
                    if parsed_json.get("step") == "end":
                        status = parsed_json.get("kv", {}).get("status")
                        if status == "PASS":
                            print(Fore.GREEN + f"Test '{args.test}' PASSED.")
                        else:
                            print(Fore.RED + f"Test '{args.test}' FAILED.")
                            generate_failed_prompt(log_dir, args, error_lines, parsed_json)
                        log_file.write(json.dumps(log_entry) + "\\n")
                        return

                except json.JSONDecodeError:
                    print(Fore.CYAN + raw_line)
                    log_file.write(json.dumps(log_entry) + "\\n")
                    continue
                
                log_file.write(json.dumps(log_entry) + "\\n")


            print(Fore.RED + f"Timeout waiting for 'end' event after {args.timeout}s.")
            generate_failed_prompt(log_dir, args, error_lines, None)

    except serial.SerialException as e:
        print(Fore.RED + f"Serial error: {e}")
        sys.exit(1)

def generate_failed_prompt(log_dir, args, error_lines, end_event):
    prompt_path = log_dir / "failed_prompt.txt"
    with open(prompt_path, "w") as f:
        f.write(f"Test: {args.test}\\n")
        f.write(f"Args: {args.args}\\n\\n")

        if error_lines:
            f.write("Last ERROR context:\\n")
            for line in error_lines[-5:]: # last 5 error lines
                f.write(f"  {line}\\n")
            f.write("\\n")

        if end_event:
            f.write("End event details:\\n")
            kv = end_event.get("kv", {})
            for key, value in kv.items():
                f.write(f"  {key}: {value}\\n")
        
        f.write("\\n--- AI Debugging Assistant ---\\n")
        f.write("Identify potential breakpoints and root causes across service boundaries.\\n")
    print(f"Generated failure analysis prompt: {prompt_path}")


if __name__ == "__main__":
    main()
