"""A teaser release must bypass cached prose from earlier releases."""
def test_hook_cache_key_includes_teaser_version(monkeypatch):
    from routers import hook
    from schemas.api import HookRequest
    keys=[]
    monkeypatch.setattr(hook, 'load_features', lambda _: {})
    monkeypatch.setattr(hook.store, 'get_json', lambda key: keys.append(key) or [])
    request=HookRequest(chart_id='teaser-cache-test',concern='money',lens_id='pungun')
    monkeypatch.setattr(hook, 'TEASER_VERSION', 'teaser-before')
    assert hook.post_hook(request).cached
    monkeypatch.setattr(hook, 'TEASER_VERSION', 'teaser-after')
    assert hook.post_hook(request).cached
    assert keys[0]!=keys[1]
