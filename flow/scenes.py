from .client import RemoteError
from .load import wave, summary

BASE = dict(volume='jade', start=12, count=4)


def attempt(client, action, **values):
    try:
        return client.call(action, **values)
    except RemoteError as exc:
        return str(exc)


def data_path(client, action):
    read = dict(**BASE, kind='read')
    original = client.operate(**read)
    if action == 'read':
        return original, attempt(client, 'submit', **{**read, 'start': 254})
    write = dict(**BASE, kind='xor' if action == 'xor' else 'fill', value=99)
    if action == 'conditional':
        write['expected'] = original['after']
    first = client.operate(**write)
    if action == 'fill':
        second = attempt(client, 'submit', **{**write, 'value': 256})
    else:
        second = client.operate(**write)
    return original, first, second, client.operate(**read)


def queue_path(client, action):
    write = dict(**BASE, kind='fill', value=71, pace=50)
    first = client.call('submit', **write)['id']
    running = client.call('inspect', id=first, wait=15)
    second = client.call('submit', **BASE, kind='read')['id']
    live = client.call('view')['live']
    if action == 'withdraw':
        extra = [attempt(client, 'withdraw', id=first), client.call('withdraw', id=second)]
    elif action == 'inspect':
        extra = [attempt(client, 'inspect', id=999), client.call('inspect', id=second, wait=5)]
    else:
        extra = [client.operate(**{**BASE, 'volume': 'rust'}, kind='read')]
    return running, live, extra, client.finish(first), client.finish(second)


def control_path(client, action):
    result = [attempt(client, 'undo', revision=1)]
    first = client.call('submit', **BASE, kind='xor', value=23, pace=32)['id']
    result.append(client.call('tune', revision=1, width=1))
    result.append(attempt(client, 'tune', revision=1, width=4))
    if action == 'undo':
        result.append(client.call('undo', revision=2))
    result.extend([client.finish(first), client.call('view')['history']])
    return result


def traffic(client):
    reports = []
    for pattern in ('near', 'far'):
        rows, elapsed = wave(client, pattern, 2)
        reports.append(summary(rows, elapsed))
    return reports, client.call('view')['process']
