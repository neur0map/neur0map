"""python3 profile/test_stats.py"""
import xml.dom.minidom
import stats as n

old = {"stars": 1, "contributors": 2, "commits": 3, "release": "v1.0.0", "name": "Amaterasu"}
last = '<https://api.github.com/x?per_page=1&page=2>; rel="next", <https://api.github.com/x?per_page=1&page=8326>; rel="last"'


def offline(url):
    raise OSError("offline")


def answer(url):
    return {"stargazers_count": 2417, "release": "v2.0.7", "name": "Hyperion"}, last


assert n.pages(last) == 8326
assert n.update(old, offline) == old
assert n.update(old, answer) == {"stars": 2417, "contributors": 8326, "commits": 8326, "release": "v2.0.7", "name": "Hyperion"}
xml.dom.minidom.parseString(n.draw({**old, "stars": 1234567, "name": "<A & B>"}))
print("ok")
