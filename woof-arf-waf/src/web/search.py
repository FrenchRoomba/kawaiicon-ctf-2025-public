from fast_autocomplete import AutoComplete
import string
import re

WORDS = open("words.txt", "r").readlines()
AUTOCOMPLETER = AutoComplete(words={word.strip().lower(): {} for word in WORDS})
MAX_DISTANCE = 8  # lets be super helpful :)


def autocomplete(query):
    words = re.split("([^a-zA-Z0-9])", query)
    results = list()
    for word in words:
        if word.isdigit():
            results += word
            continue
        suggested = AUTOCOMPLETER.search(word=word.strip(), max_cost=MAX_DISTANCE)
        results += word if len(suggested) == 0 else suggested[0][0]
    return "".join(results)


PUPPIES = [
    "avocado",
    "banjo",
    "bella",
    "chloe",
    "dogmeat",
    "george",
    "reggie",
    "tango",
    "tank",
]


def search(query):
    results = list()
    for pup in PUPPIES:
        if pup.startswith(query):
            results += [{"name": pup, "image": pup + ".jpg"}]
    return results
