from time import monotonic
from .validation import Refusal, fields, number


def page(engine, query):
    fields(query, 'instance after limit')
    cursor = number(query, 'after', 0, 2**53 - 1)
    limit = number(query, 'limit', 1, 64)
    with engine.signal:
        if query.get('instance') != engine.identity.instance:
            raise Refusal('实例已经变化，不能接读上一实例的回执', 409)
        end = engine.completions.finished
        retained = list(engine.completions.recent.values())
        low = end - len(retained)
        if cursor > end:
            raise Refusal('游标超过已结束数量', 409)
        if cursor < low:
            raise Refusal(f'回执已淘汰，最早可从 {low} 后接读', 410)
        now = monotonic()
        rows = [item.receipt(now) for item in retained[cursor-low:cursor-low+limit]]
        return dict(instance=engine.identity.instance, after=cursor, next=cursor + len(rows),
                    through=end, receipts=rows)
