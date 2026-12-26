# Writes the examples in testdata.
# usage: python3 gen/main.py TOKENIZER_DIR TREE_DIR
#   TOKENIZER_DIR holds the .test files of html5lib-tests
#   TREE_DIR holds the .dat files of html/syntax/parsing of web-platform-tests
import glob
import json
import os
import re
import sys

# The names of the states that a file may start in, and an element for each.
STATES = {
    "Data state": "",
    "RCDATA state": "letters",
    "RAWTEXT state": "raw",
    "Script data state": "script",
    "PLAINTEXT state": "plain",
    "CDATA section state": "data",
}


def quoted(text):
    out = ""
    for sign in text:
        code = ord(sign)
        if sign in "%|=" or code < 32 or 126 < code < 160:
            out += "%%%02X" % code
        else:
            out += sign
    return out


# Tells whether a text has no lone halves of pairs, which no UTF-8 can hold.
def isSound(text):
    return not any(0xD800 <= ord(sign) < 0xE000 for sign in text)


def isSoundToken(token):
    return all(isSound(one) for one in token if isinstance(one, str))


def lined(token):
    kind = token[0]
    if kind == "DOCTYPE":
        _, name, public, system, isFine = token
        parts = [name or "", public, system, "fine" if isFine else "quirky"]
        shown = [quoted("(none)" if one is None else one) for one in parts]
        return "D " + "|".join(shown)
    if kind == "StartTag":
        out = "S " + quoted(token[1])
        for name, value in token[2].items():
            out += "|%s=%s" % (quoted(name), quoted(value))
        return out + ("|/" if len(token) > 3 and token[3] else "")
    if kind == "EndTag":
        return "E " + quoted(token[1])
    if kind == "Comment":
        return "C " + quoted(token[1])
    if kind == "ProcessingInstruction":
        return "P " + "|".join(quoted(one) for one in token[1:])
    return "T " + quoted(token[1])


def pieces(folder):
    for path in sorted(glob.glob(os.path.join(folder, "*.test"))):
        for one in json.load(open(path)).get("tests", []):
            text = json.dumps([one["input"], one["output"]])
            if one.get("doubleEscaped"):
                text = text.replace("\\\\u", "\\u")
            source, output = json.loads(text)
            if not isSound(source) or not all(map(isSoundToken, output)):
                continue
            for state in one.get("initialStates", ["Data state"]):
                last = one.get("lastStartTag", "")
                yield STATES[state], last, source, output


def writePieces(folder):
    with open("testdata/pieces.txt", "w") as out:
        for state, last, source, output in pieces(folder):
            out.write("I %s|%s|%s\n" % (state, last, quoted(source)))
            for token in output:
                if token != "ParseError":
                    out.write(lined(token) + "\n")


# Tells whether a tree is what a page becomes after its programs ran, or after
# a list copied its chosen option. Both happen once the page has been read.
def isLater(example):
    if b"<selectedcontent>" in example:
        return True
    source, tree = example.split(b"#document\n", 1)
    if b"document.write(" in source or b"documentElement.remove" in source:
        return True
    return b'id="B"' in tree or b'"size", "5"' in source


def writeTrees(folder):
    with open("testdata/trees.txt", "wb") as out:
        for path in sorted(glob.glob(os.path.join(folder, "*.dat"))):
            data = open(path, "rb").read()
            # Lone halves of pairs are no text.
            data.decode()
            text = re.sub(rb"(?ms)^#(new-)?errors\n.*?(?=^#[a-z])", b"", data)
            text = re.sub(rb"(?ms)^#description\n.*?(?=^#[a-z]|\Z)", b"\n", text)
            text = re.sub(rb"\n{2,}#data", b"\n\n#data", text)
            for one in (text.strip(b"\n") + b"\n\n").split(b"#data\n")[1:]:
                if not isLater(one):
                    out.write(b"#data\n" + one)


writePieces(sys.argv[1])
writeTrees(sys.argv[2])
