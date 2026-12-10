"""Tiny reader for the literal parts of the original site's compiled bundle.

It reads JS array/object/string literals and simple c.jsx()/c.jsxs() element
calls, so the build can reuse the original text and data exactly (menus,
search index, Home tabs, hero slides, cookie policy text). Anything it does
not understand comes back as an Unknown marker.
"""
import html, json, re


class Unknown(str):
    pass


class Ident(str):
    pass


class Parser:
    def __init__(self, s, i=0):
        self.s, self.i = s, i

    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in " \n\t\r":
            self.i += 1

    def peek(self):
        self.ws()
        return self.s[self.i] if self.i < len(self.s) else ""

    def eat(self, ch):
        self.ws()
        if not self.s.startswith(ch, self.i):
            raise ValueError(f"expected {ch!r} at {self.i}: {self.s[self.i:self.i+60]!r}")
        self.i += len(ch)

    def string(self):
        q = self.s[self.i]
        self.i += 1
        out = []
        while True:
            c = self.s[self.i]
            if c == "\\":
                n = self.s[self.i + 1]
                if n == "u":
                    out.append(chr(int(self.s[self.i + 2:self.i + 6], 16)))
                    self.i += 6
                    continue
                out.append({"n": "\n", "t": "\t", "r": "\r"}.get(n, n))
                self.i += 2
                continue
            if c == "$" and q == "`" and self.s[self.i + 1] == "{":
                raise ValueError("template expression")
            if c == q:
                self.i += 1
                return "".join(out)
            out.append(c)
            self.i += 1

    def value(self):
        c = self.peek()
        if c in "\"'`":
            v = self.string()
        elif c == "[":
            v = self.array()
        elif c == "{":
            v = self.obj()
        elif c == "!" and self.s[self.i + 1] in "01":
            v = self.s[self.i + 1] == "0"
            self.i += 2
        elif c.isdigit() or c == "." or c == "-":
            m = re.compile(r"-?[0-9.]+(e-?\d+)?").match(self.s, self.i)
            self.i = m.end()
            v = float(m.group()) if any(x in m.group() for x in ".e") else int(m.group())
        else:
            m = re.compile(r"[A-Za-z_$][\w$]*(\.[A-Za-z_$][\w$]*)*").match(self.s, self.i)
            if not m:
                raise ValueError(f"bad value at {self.i}: {self.s[self.i:self.i+60]!r}")
            name = m.group()
            self.i = m.end()
            if self.peek() == "(":
                if name in ("c.jsx", "c.jsxs"):
                    return self.element()
                self.skip_balanced()
                return Unknown(name + "()")
            v = None if name in ("null", "undefined", "void") else Ident(name)
        return v

    def skip_balanced(self):
        depth = 0
        while True:
            c = self.s[self.i]
            if c in "\"'`":
                self.string()
                continue
            if c in "([{":
                depth += 1
            elif c in ")]}":
                depth -= 1
                if depth == 0:
                    self.i += 1
                    return
            self.i += 1

    def array(self):
        self.eat("[")
        out = []
        while self.peek() != "]":
            out.append(self.value())
            if self.peek() == ",":
                self.eat(",")
        self.eat("]")
        return out

    def obj(self):
        self.eat("{")
        out = {}
        while self.peek() != "}":
            self.ws()
            if self.s[self.i] in "\"'":
                k = self.string()
            else:
                m = re.compile(r"[\w$]+").match(self.s, self.i)
                k = m.group()
                self.i = m.end()
            self.eat(":")
            out[k] = self.value()
            if self.peek() == ",":
                self.eat(",")
        self.eat("}")
        return out

    def element(self):
        self.eat("(")
        tag = self.value()
        props = {}
        if self.peek() == ",":
            self.eat(",")
            props = self.value()
        if self.peek() == ",":  # key argument
            self.eat(",")
            self.value()
        self.eat(")")
        return {"$el": tag, "props": props if isinstance(props, dict) else {}}


def literal_after(src, marker):
    """Parse the literal that starts right after `marker` in src."""
    i = src.index(marker) + len(marker)
    return Parser(src, i).value()


def to_json(v):
    if isinstance(v, Ident):
        return {"$ident": str(v)}
    if isinstance(v, Unknown):
        return {"$unknown": str(v)}
    if isinstance(v, list):
        return [to_json(x) for x in v]
    if isinstance(v, dict):
        return {k: to_json(x) for k, x in v.items()}
    return v


VOID = {"br", "img", "input", "hr"}


def to_html(node):
    """Render a parsed element tree (only HTML tags; components are dropped)."""
    if node is None or node is False or node is True:
        return ""
    if isinstance(node, (Ident, Unknown)):
        return ""
    if isinstance(node, str):
        return html.escape(node, quote=False)
    if isinstance(node, (int, float)):
        return str(node)
    if isinstance(node, list):
        return "".join(to_html(x) for x in node)
    if isinstance(node, dict) and "$el" in node:
        tag, props = node["$el"], node["props"]
        kids = props.get("children")
        if not isinstance(tag, str) or isinstance(tag, (Ident, Unknown)):
            return ""
        attrs = ""
        if isinstance(props.get("className"), str) and not isinstance(props.get("className"), (Ident, Unknown)):
            attrs += f' class="{html.escape(props["className"])}"'
        for k in ("href", "target", "rel", "title"):
            if isinstance(props.get(k), str) and not isinstance(props.get(k), (Ident, Unknown)):
                attrs += f' {k}="{html.escape(props[k])}"'
        if tag in VOID:
            return f"<{tag}{attrs}>"
        return f"<{tag}{attrs}>{to_html(kids)}</{tag}>"
    return ""
