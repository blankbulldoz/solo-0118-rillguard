import argparse
import json
from threading import Thread
from rill.httpd import Service
from .client import Client
from .capture import capture
from .watch import observe
from .scenes import attempt
from .scenes import data_path, queue_path, control_path, traffic


def main():
    groups = {data_path: ['read', 'fill', 'xor', 'conditional'],
              queue_path: ['contention', 'inspect', 'withdraw'], control_path: ['tune', 'undo']}
    routes = {name: handler for handler, names in groups.items() for name in names}
    parser = argparse.ArgumentParser(description='在独立临时卷演示一次公开操作')
    parser.add_argument('action', choices=[*routes, 'traffic', 'history', 'watch'])
    action = parser.parse_args().action
    with Service(('127.0.0.1', 0)) as service:
        worker = Thread(target=service.serve_forever, args=(.02,), daemon=True)
        worker.start()
        try:
            client = Client(service.server_port)
            if action == 'history':
                data_path(client, 'conditional')
                result = [list(capture(client)), attempt(client, 'history', instance='old', after=0, limit=2)]
            elif action == 'watch':
                client.call('submit', kind='read', volume='rust', start=8, count=2, pace=30)
                result = list(observe(client, 3, .05))
            else:
                result = traffic(client) if action == 'traffic' else routes[action](client, action)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        finally:
            service.shutdown()
            worker.join()


if __name__ == '__main__':
    main()
