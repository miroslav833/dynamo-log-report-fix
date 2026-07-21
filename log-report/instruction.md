Apache-style access log is in /app/access.log. Parse it and write a JSON summary report to
/app/report.json. The task is done when all of the following hold:

1. You should make a valid /app/report.json that holds a single object whose keys are exactly "total_requests", "unique_ips" and "top_path", with nothing else in it.
2. "total_requests" is an integer: number of non-empty lines in /app/access.log. Each non-empty line counts as one request.
3. "unique_ips" is an integer: number of distinct client IP addresses, where client IP is the first whitespace-separated field on a line.
4. "top_path" is a string: the requested path that occurs most often across the log. The path is the second token inside the quoted request field, so a line whose quoted request is "GET /index.html HTTP/1.1" contributes the path /index.html. If two or more paths tie for the highest count, report the lexicographically smallest of them.
5. /app/access.log is left byte-for-byte unmodified.

You have 120 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.