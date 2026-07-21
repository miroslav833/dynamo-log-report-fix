"""Reference solution for dynamo/log-report.

Reads /app/access.log and writes the three-key summary described in instruction.md
to /app/report.json. The input log is only ever opened for reading.
"""

import json
import re
from collections import Counter

REQUEST_RE = re.compile(r'"[A-Z]+ (\S+) [^"]*"')

paths, ips, total = Counter(), set(), 0

with open("/app/access.log") as log:
    for line in log:
        line = line.strip()
        if not line:
            continue
        total += 1
        ips.add(line.split()[0])
        match = REQUEST_RE.search(line)
        if match:
            paths[match.group(1)] += 1

# Highest count wins; ties break on the lexicographically smallest path.
top_path = min(paths.items(), key=lambda item: (-item[1], item[0]))[0]

with open("/app/report.json", "w") as out:
    json.dump(
        {
            "total_requests": total,
            "unique_ips": len(ips),
            "top_path": top_path,
        },
        out,
    )
