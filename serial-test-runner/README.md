# Serial Test Runner

A Python-based CLI to drive device self-tests over a serial port and parse JSONL logs.

## Setup

1.  **Install dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

2.  **Connect the device:** Connect your device to the host machine via a serial (COM) port.

## Usage

The primary script is `run.py`, which supports two main commands: `list` and `run`.

### `list`

The `list` command queries the connected device for a list of available self-tests.

**Command:**

```bash
python run.py --port <your_port> list
```

**Example:**

```bash
python run.py --port COM3 list
```

The device should respond with a JSON payload for each available test. The tool will print these payloads to the console.

### `run`

The `run` command executes a specific test on the device with optional arguments and a timeout.

**Command:**

```bash
python run.py --port <your_port> run <test_name> [--arg key=value ...] [--timeout seconds]
```

**Example:**

```bash
python run.py --port COM3 run spi_loopback --arg len_bytes=64 --timeout 10
```

-   `--port`: The serial port to use (e.g., `COM3` on Windows, `/dev/ttyUSB0` on Linux).
-   `--baudrate`: The serial communication speed (defaults to `115200`).
-   `<test_name>`: The name of the test to execute.
-   `--arg`: A key-value pair to pass as an argument to the test. You can specify multiple `--arg` flags.
-   `--timeout`: An optional timeout in seconds for the test (defaults to `10`).

## Logging

-   All communications are logged to a session file in the `logs/` directory, named `session-<timestamp>.jsonl`.
-   Console output is color-coded for readability (e.g., ERRORs are red, PASS is green).
-   Non-JSON lines from the device are printed in cyan and are saved to the log file for debugging.

## Test End Condition

The test runner detects the end of a test by looking for a specific JSON event from the device:

```json
{"step":"end","kv":{"status":"PASS|FAIL","elapsed_ms":<number>}}
```

-   `status`: Must be either `"PASS"` or `"FAIL"`.
-   `elapsed_ms`: The time the test took to run on the device, in milliseconds.

## Failure Analysis

If a test fails (either by reporting `"FAIL"` or by timing out), the tool will generate a `failed_prompt.txt` file in the session's log directory. This file contains:

-   The test name and arguments.
-   The context of the last few ERROR messages.
-   Key-value data from the `"end"` event, if available.
-   A prompt for an AI assistant to help with debugging.

## Firmware Macros

An example firmware header, `examples/firmware/df.h`, is provided to standardize the JSON log format. It includes macros like `DF_BEGIN`, `DF_STEP`, `DF_ERR`, and `DF_END` to easily generate the required JSON lines from a C/C++ environment.
