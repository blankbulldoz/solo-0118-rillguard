import argparse
import json
from .client import Client


def capture(client, cursor=None, instance=None):
    view = client.call('view')
    instance = instance or view['process']['instance']
    if cursor is None:
        cursor = view['oldest_after']
    target = view['finished']
    while True:
        page = client.call('history', instance=instance, after=cursor,
                           limit=max(1, min(64, target - cursor)))
        if cursor >= target:
            if cursor > target:
                raise ValueError('游标超过采样边界')
            break
        for position, row in enumerate(page['receipts'], cursor + 1):
            yield dict(instance=instance, position=position, receipt=row)
        cursor = page['next']
        if cursor >= target:
            break
    yield dict(instance=instance, through=target, process=view['process'], profile=view['profile'])


def main():
    parser = argparse.ArgumentParser(description='按结束次序导出当前可读回执和采样边界')
    parser.add_argument('--port', type=int, default=8718)
    parser.add_argument('--instance')
    parser.add_argument('--after', type=int)
    args = parser.parse_args()
    if (args.after is None) != (args.instance is None):
        parser.error('续读时需要同时提供实例和游标')
    for item in capture(Client(args.port), args.after, args.instance):
        print(json.dumps(item, ensure_ascii=False))


if __name__ == '__main__':
    main()
