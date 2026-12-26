from kitforge.cache import StageCache, cache_key


def test_cache_key_depends_on_file_content_not_path(tmp_path):
    a = tmp_path / "a.wav"
    b = tmp_path / "b.wav"
    a.write_bytes(b"same bytes")
    b.write_bytes(b"same bytes")
    assert cache_key(a, "m", "1", {"x": 1}) == cache_key(b, "m", "1", {"x": 1})

    b.write_bytes(b"different")
    assert cache_key(a, "m", "1", {"x": 1}) != cache_key(b, "m", "1", {"x": 1})


def test_cache_key_ignores_param_order_but_not_values_or_model_version(tmp_path):
    f = tmp_path / "f.wav"
    f.write_bytes(b"audio")
    base = cache_key(f, "demucs", "1", {"a": 1, "b": 2})
    assert base == cache_key(f, "demucs", "1", {"b": 2, "a": 1})
    assert base != cache_key(f, "demucs", "1", {"a": 1, "b": 3})
    assert base != cache_key(f, "demucs", "2", {"a": 1, "b": 2})
    assert base != cache_key(f, "other", "1", {"a": 1, "b": 2})


def test_stage_cache_round_trip_and_miss(tmp_path):
    cache = StageCache(tmp_path / "cache")
    assert cache.get("k") is None
    assert not cache.has("k")
    cache.set("k", {"stems": [1, 2, 3]})
    assert cache.has("k")
    assert cache.get("k") == {"stems": [1, 2, 3]}
