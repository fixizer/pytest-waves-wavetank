# The same for tests/mutation_sweep.py.
FIRST = {}
b("sweep-beside-a-queue", "sweep: it does not start between two parts",
  "    return next(iter(parts + queues), \"\")", "    return next(iter(parts), \"\")", "sweep-beside-a-queue")
b("sweep-beside-a-part", "sweep: it does not start beside a part",
  "    if process := _full_check():", "    if process := \"\":", "sweep-beside-a-queue")
