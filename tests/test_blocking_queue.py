# tests/test_blocking_queue.py
import unittest
from blocking_queue_demo import SimpleBlockingQueue, demo_run
from threading import Thread


class BlockingQueueTests(unittest.TestCase):
    def test_put_get_order(self):
        q = SimpleBlockingQueue(maxsize=2)
        q.put("a")
        q.put("b")
        self.assertEqual(q.get(), "a")
        self.assertEqual(q.get(), "b")

    def test_demo_transfers_all(self):
        src = [1, 2, 3, 4, 5]
        out = demo_run(src, maxsize=3, pace=0)
        self.assertEqual(out, src)


if __name__ == "__main__":
    unittest.main()
