import argparse
import json
import math
import time
from concurrent.futures import ThreadPoolExecutor
from .client import Client


def wave(client, pattern, rounds, pace=8):
    def submit(lane):
        start = {'near': 4 * lane, 'same': 0, 'far': 64 * lane}[pattern]
        operation = dict(kind='xor', volume='jade', start=start, count=4, value=1 << lane, pace=pace)
        records = []
        for _ in range(rounds):
            begin = time.monotonic()
            ticket = client.operate(**operation)
            records.append(dict(**ticket, elapsed_ms=round((time.monotonic() - begin) * 1000, 3)))
        return records

    start = time.monotonic()
    with ThreadPoolExecutor(4) as pool:
        rows = [item for group in pool.map(submit, range(4)) for item in group]
    elapsed = time.monotonic() - start
    return sorted(rows, key=lambda row: row['id']), elapsed


def summary(rows, elapsed):
    def p95(key):
        return sorted(row[key] for row in rows)[math.ceil(len(rows) * .95) - 1]
    done = sum(item['state'] == 'done' for item in rows)
    return dict(count=len(rows), done=done, ops_s=round(done / elapsed, 2),
                wait_p95=p95('wait_ms'), latency_p95=p95('elapsed_ms'),
                revisions=sorted({item['revision'] for item in rows}))


def main():
    parser = argparse.ArgumentParser(description='向运行中的砺格提交四路合成异或写入')
    parser.add_argument('pattern', choices=['near', 'far', 'same'])
    parser.add_argument('--rounds', type=int, default=8, choices=range(1, 101), metavar='1..100')
    parser.add_argument('--port', type=int, default=8718)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    client = Client(args.port)
    before = client.call('view')['process']
    rows, elapsed = wave(client, args.pattern, args.rounds)
    after = client.call('view')['process']
    report = dict(before=before, after=after, **summary(rows, elapsed))
    if args.details:
        report['receipts'] = rows
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
