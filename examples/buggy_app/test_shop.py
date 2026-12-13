from shop import apply_discount, is_valid_email, reverse_words

def test_discount():
    assert apply_discount(200, 10) == 180

def test_email():
    assert is_valid_email("a@b.com")
    assert not is_valid_email("@b.com")

def test_reverse():
    assert reverse_words("hello world") == "world hello"