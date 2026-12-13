def apply_discount(price, percent):
    return price - price * percent / 100

def is_valid_email(email):
    return "@" in email and "." in email.split("@")[-1]

def reverse_words(text):
    return " ".join(reversed(text.split()))