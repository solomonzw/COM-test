#pragma once

// Device Firmware test logging macros.
// These macros print a single JSON line to stdout.

#include <stdio.h>

// DF_BEGIN(TEST, ARGS_JSON)
#define DF_BEGIN(test_name, args_json) \\
    printf("{\"test\":\"%s\",\"step\":\"begin\",\"args\":%s}\\n", test_name, args_json)

// DF_STEP(TEST, STEP, MSG, KV_JSON)
#define DF_STEP(test_name, step_name, msg, kv_json) \\
    printf("{\"test\":\"%s\",\"step\":\"%s\",\"msg\":\"%s\",\"kv\":%s}\\n", test_name, step_name, msg, kv_json)

// DF_ERR(TEST, STEP, MSG, ERR_CODE, KV_JSON)
#define DF_ERR(test_name, step_name, msg, err_code, kv_json) \\
    printf("{\"test\":\"%s\",\"step\":\"%s\",\"msg\":\"%s\",\"err\":%d,\"kv\":%s}\\n", test_name, step_name, msg, err_code, kv_json)

// DF_END(TEST, STATUS_STR, ELAPSED_MS)
#define DF_END(test_name, status_str, elapsed_ms) \\
    printf("{\"test\":\"%s\",\"step\":\"end\",\"kv\":{\"status\":\"%s\",\"elapsed_ms\":%lu}}\\n", test_name, status_str, elapsed_ms)
