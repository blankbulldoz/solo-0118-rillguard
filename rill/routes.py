from .archive import page
from .validation import fields, number, Refusal


def handle(coordinator, action, data):
    if action == 'history':
        return page(coordinator, data)
    if action == 'submit':
        return coordinator.submit(data)
    if action == 'inspect':
        fields(data, 'id wait')
        serial = number(data, 'id', 1, 2**53 - 1)
        wait = number({'wait': data.get('wait', 0)}, 'wait', 0, 5000)
        return coordinator.inspect(serial, wait / 1000)
    if action == 'withdraw':
        fields(data, 'id')
        return coordinator.withdraw(number(data, 'id', 1, 2**53 - 1))
    if action in ('tune', 'undo'):
        return coordinator.tune(data, action == 'undo')
    raise Refusal('不存在这个操作', 404)
