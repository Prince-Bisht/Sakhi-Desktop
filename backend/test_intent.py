from intent import is_name_recall


positive_cases = [
    "Mera naam kya hai?",
    "mera nam ky hai?",
    "mera name kya hai",
    "merko mera naam bata",
    "mera nam bta",
    "What is my name?",
    "Do you remember my name?",
    "Tell me my name",
    "kya tumhe mera naam yaad hai"
]

negative_cases = [
    "What is my robot's name?",
    "What is your name?",
    "Mera naam Prince hai",
    "Python program likho",
    "Mere dost ka naam kya hai?"
]

print("SAKHI INTENT TEST")
print("=" * 40)

for message in positive_cases:

    assert is_name_recall(message), message

    print(message, "-> PASS")

for message in negative_cases:

    assert not is_name_recall(message), message

    print(message, "-> PASS")

print("\nAll 14 tests passed.")
print("API tokens consumed: 0")