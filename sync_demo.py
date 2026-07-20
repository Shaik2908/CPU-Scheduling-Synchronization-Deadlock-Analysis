
import threading

INCREMENTS_PER_THREAD = 100_000
EXPECTED_TOTAL = INCREMENTS_PER_THREAD * 2


class UnsynchronizedCounter:
    

    def __init__(self):
        self.value = 0
        self._barrier = threading.Barrier(2)

    def run_increments(self, n):
        for _ in range(n):
            
            current = self.value

            
            self._barrier.wait()

            
            self.value = current + 1


def run_unsynchronized_demo():
    counter = UnsynchronizedCounter()

    t1 = threading.Thread(target=counter.run_increments, args=(INCREMENTS_PER_THREAD,))
    t2 = threading.Thread(target=counter.run_increments, args=(INCREMENTS_PER_THREAD,))

    t1.start()
    t2.start()
    t1.join()
    t2.join()

    print("--- Unsynchronized run (race condition forced via Barrier) ---")
    print(f"Expected total: {EXPECTED_TOTAL}")
    print(f"Actual total:   {counter.value}")
    lost = EXPECTED_TOTAL - counter.value
    print(f"Lost increments: {lost}")
    print(f"Result: {'INCORRECT as expected (race condition demonstrated)' if lost > 0 else 'unexpectedly correct'}")
    print()
    return counter.value


class SynchronizedCounter:
    

    def __init__(self):
        self.value = 0
        self._lock = threading.Lock()  

    def run_increments(self, n):
        for _ in range(n):
            with self._lock:  
                current = self.value
                self.value = current + 1


def run_synchronized_demo():
    counter = SynchronizedCounter()

    t1 = threading.Thread(target=counter.run_increments, args=(INCREMENTS_PER_THREAD,))
    t2 = threading.Thread(target=counter.run_increments, args=(INCREMENTS_PER_THREAD,))

    t1.start()
    t2.start()
    t1.join()
    t2.join()

    print("--- Synchronized run (Lock / binary semaphore around read-modify-write) ---")
    print(f"Expected total: {EXPECTED_TOTAL}")
    print(f"Actual total:   {counter.value}")
    print(f"Result: {'CORRECT' if counter.value == EXPECTED_TOTAL else 'INCORRECT (unexpected)'}")
    print()
    return counter.value


def main():
    unsync_result = run_unsynchronized_demo()
    sync_result = run_synchronized_demo()

    assert unsync_result != EXPECTED_TOTAL, "Unsynchronized run should have been incorrect."
    assert sync_result == EXPECTED_TOTAL, "Synchronized run should have been correct."
    print("Summary: unsynchronized run was incorrect (as required); synchronized run was correct.")


if __name__ == "__main__":
    main()
