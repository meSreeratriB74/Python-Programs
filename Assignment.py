def aggregate_metrics(logs):
    data = {}

    for log in logs:
        fields = log.split("|")

        # Skip invalid log format
        if len(fields) != 4:
            continue

        timestamp = fields[0].strip()
        service = fields[1].strip().lower()

        try:
            status = int(fields[2].strip())
            response_time = int(fields[3].strip())
        except:
            continue

        # Ignore outliers unless it's a server error
        if response_time > 5000 and not (500 <= status <= 599):
            continue

        if service not in data:
            data[service] = {
                "requests": 0,
                "errors": 0,
                "max_latency": 0
            }

        data[service]["requests"] += 1

        if 400 <= status <= 599:
            data[service]["errors"] += 1

        if response_time > data[service]["max_latency"]:
            data[service]["max_latency"] = response_time

    result = {}

    for service in data:
        requests = data[service]["requests"]
        errors = data[service]["errors"]

        result[service] = {
            "total_requests": requests,
            "error_rate": round((errors / requests) * 100, 2),
            "max_latency": data[service]["max_latency"]
        }

    return result


# Example
raw_logs = [
    "1717113600 | Auth-Service | 200 | 120",
    "1717113605 | auth-service | 500 | 6000",
    "1717113610 | Payment-Gate | 200 | 150",
    "1717113615 | Auth-Service | 200 | 5500",
    "INVALID_LOG_LINE_MISSING_PIPES",
    "1717113620 | Payment-Gate | 404 | 90",
    "1717113625 | payment-gate | 200 | ERROR_TIME"
]

print(aggregate_metrics(raw_logs))