import os
from rill.httpd import Service


def main():
    host = os.environ.get('RILL_HOST', '127.0.0.1')
    port = int(os.environ.get('RILL_PORT', '8718'))
    with Service((host, port)) as server:
        print(f'砺格已启动 http://{host}:{server.server_port}', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print('停止接收，等候在途操作完成。')


if __name__ == '__main__':
    main()
