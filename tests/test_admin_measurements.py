from concurrent.futures import ThreadPoolExecutor
import pytest
import admin_measurements as cache


@pytest.fixture(autouse=True)
def clear():
    cache._results.clear()
    yield
    cache._results.clear()


def test_concurrent_requests_share_one_audit_and_cannot_mutate_cache():
    calls=[]
    def calculate():
        calls.append(1)
        return {'scores':[95]}
    with ThreadPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(lambda _:cache.measure('screens',calculate),range(8)))
    assert len(calls)==1
    results[0]['scores'][0]=0
    assert cache.measure('screens',calculate)=={'scores':[95]}


def test_expiry_and_failure_recompute(monkeypatch):
    now=[0]
    monkeypatch.setattr(cache,'monotonic',lambda:now[0])
    assert cache.measure('worth',lambda:1)==1
    now[0]=cache.TTL+1
    def fail():
        raise ValueError('audit unavailable')
    with pytest.raises(ValueError):
        cache.measure('worth',fail)
    assert cache.measure('worth',lambda:2)==2
