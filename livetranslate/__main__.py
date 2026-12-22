import time

ENTRY_NS = time.perf_counter_ns()

from livetranslate.launch_entry import main

if __name__ == "__main__":
    raise SystemExit(main(ENTRY_NS))
