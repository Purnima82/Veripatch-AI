from slots import merge_slots

def test_unsorted_nested_touching():
    assert merge_slots([[8, 10], [1, 6], [2, 3], [6, 7]]) == [[1, 7], [8, 10]]

def test_empty():
    assert merge_slots([]) == []

def test_input_unchanged():
    data = [[1, 3], [2, 4]]
    merge_slots(data)
    assert data == [[1, 3], [2, 4]]
