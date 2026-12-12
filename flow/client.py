import json
import time
from http.client import HTTPConnection


class RemoteError(Exception):
    def __init__(self, status, message):
        self.status = status
        super().__init__(f'{status} {message}')


class Client:
    def __init__(self, port=8718):
        self.port = port

    def call(self, action, **data):
        connection = HTTPConnection('127.0.0.1', self.port, timeout=8)
        try:
            body = None if action == 'view' else json.dumps(data)
            connection.request('GET' if body is None else 'POST', '/rill/' + action, body,
                               {'Content-Type': 'application/json'})
            response = connection.getresponse()
            result = json.load(response)
            if response.status != 200:
                raise RemoteError(response.status, result['error'])
            return result
        finally:
            connection.close()

    def finish(self, serial):
        until = time.monotonic() + 35
        while time.monotonic() < until:
            item = self.call('inspect', id=serial, wait=1500)
            if item['state'] not in ('running', 'waiting'):
                return item
        raise TimeoutError(f'票号 {serial} 未在观察期内结束')

    def operate(self, **data):
        return self.finish(self.call('submit', **data)['id'])
