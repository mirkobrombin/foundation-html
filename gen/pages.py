# Writes random pages with random selectors, and which elements they are for.
# usage: python3 gen/pages.py PAGES SELECTORS SEED > testdata/selectors.txt
# It needs beautifulsoup4, html5lib and soupsieve.
import random
import sys
import warnings

import bs4
import soupsieve
import soupsieve.css_match

NAMES = ["div", "p", "ul", "li", "span", "b", "section", "em"]
CLASSES = ["a", "b", "c", "big-one"]
VALUES = ["x", "x-y", "x y", "xyz", "Zed", ""]


def page(pick, depth):
    out = ""
    for _ in range(pick.randint(0, 5 if depth else 3)):
        if pick.random() < 0.15:
            out += pick.choice(["word", "<!--note-->"])
            continue
        # Inline elements only, so that a reader leaves the tree as it is.
        name = pick.choice(["span", "div", "ins", "section", "q"])
        marks = ""
        if pick.random() < 0.5:
            count = pick.randint(1, 2)
            words = " ".join(pick.sample(CLASSES, count))
            marks += ' class="%s"' % words
        if pick.random() < 0.2:
            marks += ' id="n%d"' % pick.randint(1, 4)
        if pick.random() < 0.3:
            marks += ' title="%s"' % pick.choice(VALUES)
        if pick.random() < 0.2:
            marks += ' rel="%s"' % pick.choice(VALUES)
        inner = page(pick, depth - 1) if depth else ""
        out += "<%s%s>%s</%s>" % (name, marks, inner, name)
    return out


def rule(pick):
    return pick.choice(
        ["odd", "even", "2", "3", "2n+1", "-n+2", "n", "3n - 1", "+2n", "-2n+5"]
    )


def simple(pick, depth):
    kind = pick.randint(0, 9)
    if kind < 2:
        return "." + pick.choice(CLASSES)
    if kind == 2:
        return "#n%d" % pick.randint(1, 4)
    if kind < 5:
        name = pick.choice(["title", "rel", "class", "id"])
        sign = pick.choice(["", "=", "~=", "|=", "^=", "$=", "*="])
        if not sign:
            return "[%s]" % name
        flag = pick.choice(["", "", " i"])
        # The library finds an empty text everywhere, though nothing has it.
        values = VALUES[:-1] if sign in ("^=", "$=", "*=") else VALUES
        return '[%s%s"%s"%s]' % (name, sign, pick.choice(values), flag)
    if kind == 5:
        return ":nth-%s(%s)" % (
            pick.choice(["child", "last-child", "of-type", "last-of-type"]),
            rule(pick),
        )
    if kind == 6:
        return pick.choice(
            [
                ":first-child",
                ":last-child",
                ":only-child",
                ":first-of-type",
                ":last-of-type",
                ":only-of-type",
                ":empty",
            ]
        )
    if depth == 0:
        return "." + pick.choice(CLASSES)
    if kind == 7:
        name = pick.choice([":not", ":is", ":where"])
        return "%s(%s)" % (name, selectors(pick, depth - 1))
    if kind == 8:
        lead = pick.choice(["", "> ", "+ ", "~ "])
        return ":has(%s%s)" % (lead, chain(pick, depth - 1))
    return ":nth-child(%s of %s)" % (rule(pick), selectors(pick, depth - 1))


def compound(pick, depth):
    out = pick.choice(["", "*", "span", "div", "ins", "section", "q"])
    for _ in range(pick.choice([0, 0, 1, 1, 2]) if out else 1):
        out += simple(pick, depth)
    return out


def chain(pick, depth):
    out = compound(pick, depth)
    for _ in range(pick.choice([0, 0, 0, 1, 1, 2])):
        out += pick.choice([" ", " > ", " + ", " ~ "]) + compound(pick, depth)
    return out


def selectors(pick, depth):
    return ", ".join(chain(pick, depth) for _ in range(pick.choice([1, 1, 2])))


# Counts places one by one. The library misses some that are the last ones.
def hasPlace(self, one, rules):
    for rule in rules:
        if rule.selectors and not self.match_selectors(one, rule.selectors):
            return False
        around = one.parent.children if one.parent else [one]
        near = [x for x in around if isinstance(x, bs4.Tag)]
        if rule.of_type:
            near = [x for x in near if x.name == one.name]
        elif rule.selectors:
            near = [x for x in near if self.match_selectors(x, rule.selectors)]
        if rule.last:
            near.reverse()
        place = [x is one for x in near].index(True) + 1
        every = rule.a if rule.n else 0
        start = rule.b if rule.n else rule.a
        steps = range(len(near) + 9)
        if not any(every * step + start == place for step in steps):
            return False
    return True


def main():
    warnings.simplefilter("ignore")
    soupsieve.css_match.CSSMatch.match_nth = hasPlace
    pages, count, seed = map(int, sys.argv[1:4])
    pick = random.Random(seed)
    for _ in range(pages):
        source = "<!DOCTYPE html><body>" + page(pick, 4)
        tree = bs4.BeautifulSoup(source, "html5lib")
        places = {id(one): at for at, one in enumerate(tree.find_all(True))}
        print("H " + source)
        for _ in range(count):
            text = selectors(pick, 2)
            found = soupsieve.select(text, tree)
            # The library takes the page itself for an element around the first one.
            if tree.html in found:
                continue
            print("Q " + text)
            print("A" + "".join(" %d" % places[id(one)] for one in found))


main()
