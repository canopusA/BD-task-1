import sys
import os
import mmap
import numpy as np
from multiprocessing import Pool, cpu_count


def process_chunk(args):
    path, start, size = args

    with open(path, "rb") as f:
        mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)

        arr = np.frombuffer(
            mm,
            dtype=">u4",
            count=size // 4,
            offset=start
        )

        
        total = 0
        sub = 8_000_000

        for i in range(0, len(arr), sub):
            total += int(arr[i:i + sub].sum(dtype=np.uint64))

        mn = int(arr.min())
        mx = int(arr.max())

        del arr
        mm.close()

        return total, mn, mx


def main():
    if len(sys.argv) != 2:
        sys.exit(1)

    path = sys.argv[1]

    try:
        file_size = os.path.getsize(path)
    except OSError:
        sys.exit(1)

    file_size = os.path.getsize(path)

    workers = cpu_count() or 1

    chunk_size = 256 * 1024 * 1024 

    tasks = []

    for start in range(0, file_size, chunk_size):
        end = min(start + chunk_size, file_size)
        end -= end % 4
        size = end - start

        if size > 0:
            tasks.append((path, start, size))

    total_sum = 0
    global_min = 0xFFFFFFFF
    global_max = 0

    with Pool(workers) as pool:
        for s, mn, mx in pool.imap_unordered(process_chunk, tasks):
            total_sum += s
            global_min = min(global_min, mn)
            global_max = max(global_max, mx)

    print(f"sum={total_sum}")
    print(f"min={global_min}")
    print(f"max={global_max}")


if __name__ == "__main__":
    main()