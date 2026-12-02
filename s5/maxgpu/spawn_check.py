#!/usr/bin/env python3
"""Check spawned workers import this campaign's search module."""
import concurrent.futures
import multiprocessing

import deep_search


def imported_search_path():
    import search
    return search.__file__


if __name__ == '__main__':
    with concurrent.futures.ProcessPoolExecutor(max_workers=1, mp_context=multiprocessing.get_context('spawn')) as pool:
        path = pool.submit(imported_search_path).result()
    assert path.endswith('/s5/maxgpu/search.py'), path
    print('Spawn import check passed:', path, flush=True)
