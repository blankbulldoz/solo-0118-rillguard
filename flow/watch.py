import argparse
import json
import time
from .client import Client


def observe(client, samples, interval):
    baseline = None
    for i in range(samples):
        if i:
            time.sleep(interval)
        start = time.monotonic()
        view = client.call('view')
        current = view['process']
        if baseline is None:
            baseline = current['instance']
        elif baseline != current['instance']:
            raise RuntimeError('采样期间实例发生变化')
        yield dict(process=current, profile=view['profile'], live=view['live'],
                   finished=view['finished'], request_ms=round((time.monotonic() - start) * 1000, 3))


def main():
    parser = argparse.ArgumentParser(description='定间隔观察正在执行和等待的扇区范围')
    parser.add_argument('--port', type=int, default=8718)
    parser.add_argument('--samples', type=int, default=20)
    parser.add_argument('--interval', type=int, default=100)
    args = parser.parse_args()
    if not 1 <= args.samples <= 1000 or not 10 <= args.interval <= 5000:
        parser.error('采样次数为 1 至 1000，间隔为 10 至 5000 毫秒')
    for snapshot in observe(Client(args.port), args.samples, args.interval / 1000):
        print(json.dumps(snapshot, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
