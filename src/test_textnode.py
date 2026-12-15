import unittest

from htmlnode import LeafNode
from textnode import TextNode, TextType, text_node_to_html_node


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)

    def test_eq_with_url(self):
        node = TextNode("anchor", TextType.LINK, "https://www.boot.dev")
        node2 = TextNode("anchor", TextType.LINK, "https://www.boot.dev")
        self.assertEqual(node, node2)

    def test_url_defaults_to_none(self):
        node = TextNode("plain", TextType.TEXT)
        self.assertIsNone(node.url)
        self.assertEqual(node, TextNode("plain", TextType.TEXT, None))

    def test_not_eq_different_text_type(self):
        node = TextNode("same text", TextType.BOLD)
        node2 = TextNode("same text", TextType.ITALIC)
        self.assertNotEqual(node, node2)

    def test_not_eq_different_text(self):
        node = TextNode("one", TextType.BOLD)
        node2 = TextNode("two", TextType.BOLD)
        self.assertNotEqual(node, node2)

    def test_not_eq_different_url(self):
        node = TextNode("anchor", TextType.LINK, "https://www.boot.dev")
        node2 = TextNode("anchor", TextType.LINK, "https://www.example.com")
        self.assertNotEqual(node, node2)

    def test_not_eq_url_vs_none(self):
        node = TextNode("anchor", TextType.LINK, "https://www.boot.dev")
        node2 = TextNode("anchor", TextType.LINK)
        self.assertNotEqual(node, node2)

    def test_not_eq_other_type(self):
        node = TextNode("text", TextType.TEXT)
        self.assertNotEqual(node, "text")

    def test_repr(self):
        node = TextNode("This is some anchor text", TextType.LINK, "https://www.boot.dev")
        self.assertEqual(
            repr(node),
            "TextNode(This is some anchor text, link, https://www.boot.dev)",
        )

class TestTextNodeToHTMLNode(unittest.TestCase):
    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")

    def test_bold(self):
        node = TextNode("bold words", TextType.BOLD)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "b")
        self.assertEqual(html_node.value, "bold words")
        self.assertIsNone(html_node.props)

    def test_italic(self):
        node = TextNode("italic words", TextType.ITALIC)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "i")
        self.assertEqual(html_node.value, "italic words")

    def test_code(self):
        node = TextNode("print('hi')", TextType.CODE)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "code")
        self.assertEqual(html_node.value, "print('hi')")

    def test_link(self):
        node = TextNode("Boot.dev", TextType.LINK, "https://www.boot.dev")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "a")
        self.assertEqual(html_node.value, "Boot.dev")
        self.assertEqual(html_node.props, {"href": "https://www.boot.dev"})

    def test_image(self):
        node = TextNode("a cat", TextType.IMAGE, "https://example.com/cat.png")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "img")
        self.assertEqual(html_node.value, "")
        self.assertEqual(
            html_node.props,
            {"src": "https://example.com/cat.png", "alt": "a cat"},
        )

    def test_returns_leaf_node(self):
        for text_type in TextType:
            html_node = text_node_to_html_node(TextNode("x", text_type, "https://x.com"))
            self.assertIsInstance(html_node, LeafNode)

    def test_renders_html(self):
        cases = [
            (TextNode("plain", TextType.TEXT), "plain"),
            (TextNode("bold", TextType.BOLD), "<b>bold</b>"),
            (TextNode("it", TextType.ITALIC), "<i>it</i>"),
            (TextNode("x = 1", TextType.CODE), "<code>x = 1</code>"),
            (
                TextNode("click", TextType.LINK, "https://www.boot.dev"),
                '<a href="https://www.boot.dev">click</a>',
            ),
            (
                TextNode("a cat", TextType.IMAGE, "https://example.com/cat.png"),
                '<img src="https://example.com/cat.png" alt="a cat"></img>',
            ),
        ]
        for node, expected in cases:
            self.assertEqual(text_node_to_html_node(node).to_html(), expected)

    def test_invalid_text_type_raises(self):
        node = TextNode("oops", "not a real type")
        with self.assertRaises(Exception):
            text_node_to_html_node(node)

    def test_none_text_type_raises(self):
        node = TextNode("oops", None)
        with self.assertRaises(Exception):
            text_node_to_html_node(node)

if __name__ == "__main__":
    unittest.main()
