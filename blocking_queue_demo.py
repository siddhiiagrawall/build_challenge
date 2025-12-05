# blocking_queue_demo.py
"""
Producer / Consumer demo using Condition (wait/notify).
Simple blocking queue implemented manually to show synchronization.
"""

from collections import deque
from threading import Thread, Condition
from typing import Any, List, Optional
import time


class SimpleBlockingQueue:
    """Blocking queue with optional maxsize. Uses Condition for wait/notify."""
    def __init__(self, maxsize: int = 0):
        self._maxsize = maxsize
        self._data = deque()
        self._cv = Condition()

    def put(self, item: Any) -> None:
        with self._cv:
            while self._maxsize and len(self._data) >= self._maxsize:
                # wait until there is room
                self._cv.wait()
            self._data.append(item)
            # notify any waiting getters
            self._cv.notify_all()

    def get(self) -> Any:
        with self._cv:
            while not self._data:
                # wait until something is available
                self._cv.wait()
            item = self._data.popleft()
            # notify putters in case they were blocked by maxsize
            self._cv.notify_all()
            return item

    def qsize(self) -> int:
        with self._cv:
            return len(self._data)


def producer_worker(items: List[Any], q: SimpleBlockingQueue, stop_token: Optional[Any] = None, pace: float = 0.0):
    """Read items and put them in queue. Put stop_token at the end."""
    for it in items:
        q.put(it)
        if pace:
            time.sleep(pace)
    # signal consumer to stop
    q.put(stop_token)


def consumer_worker(store: List[Any], q: SimpleBlockingQueue, stop_token: Optional[Any] = None, pace: float = 0.0):
    """Consume until stop_token is seen."""
    while True:
        val = q.get()
        if val == stop_token:
            break
        store.append(val)
        if pace:
            time.sleep(pace)


def demo_run(source: List[Any], maxsize: int = 0, pace: float = 0.0) -> List[Any]:
    """Run producer and consumer in separate threads and return the collected list."""
    q = SimpleBlockingQueue(maxsize=maxsize)
    destination: List[Any] = []

    t_prod = Thread(target=producer_worker, args=(source, q, None, pace))
    t_cons = Thread(target=consumer_worker, args=(destination, q, None, pace))

    # start consumer first so it waits if queue is empty
    t_cons.start()
    t_prod.start()

    t_prod.join()
    t_cons.join()
    return destination


if __name__ == "__main__":
    src = list(range(1, 11))
    print("source:", src)
    out = demo_run(src, maxsize=3, pace=0.01)
    print("destination:", out)
