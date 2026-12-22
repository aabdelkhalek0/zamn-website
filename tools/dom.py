"""A small HTML tree, shared by the audit and the Markdown writer."""
from html.parser import HTMLParser

VOID = {'img', 'br', 'hr', 'input', 'meta', 'link', 'source', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'use', 'col', 'wbr'}


class Node:
    real = False        # set by the Markdown writer

    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.kids = tag, attrs, parent, []

    def text(self):
        if self.tag in ('script', 'style', 'svg'):
            return ''
        return ' '.join(' '.join(k if isinstance(k, str) else k.text() for k in self.kids).split())

    def raw(self):
        return '' if self.tag in ('script', 'style', 'svg') else ''.join(k if isinstance(k, str) else k.raw() for k in self.kids)

    def all(self, *tags):
        for k in self.kids:
            if isinstance(k, Node):
                if not tags or k.tag in tags:
                    yield k
                yield from k.all(*tags)

    def up(self, test):
        p = self.parent
        while p:
            if test(p):
                return p
            p = p.parent


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node('root', {}, None)
        self.errors = []

    def handle_starttag(self, tag, attrs):
        n = Node(tag, {k: v if v is not None else '' for k, v in attrs}, self.cur)
        self.cur.kids.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.kids.append(Node(tag, {k: v or '' for k, v in attrs}, self.cur))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if self.cur.tag != tag:
            self.errors.append(f'</{tag}> closes <{self.cur.tag}>')
            p = self.cur
            while p and p.tag != tag:
                p = p.parent
            if not p:
                return
            self.cur = p
        self.cur = self.cur.parent

    def handle_data(self, data):
        self.cur.kids.append(data)


def parse(text):
    t = Tree()
    t.feed(text)
    return t
