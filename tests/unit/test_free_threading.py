from dibaso_common.runtime.free_threading import is_free_threaded


def test_is_free_threaded_returns_bool():
    assert isinstance(is_free_threaded(), bool)
