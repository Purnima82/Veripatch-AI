from veripatch.index import search

def test_finds_function():
    assert search("examples/buggy_app", "average")[0]["name"] == "average"