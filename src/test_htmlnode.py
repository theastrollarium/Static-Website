import unittest

from htmlnode import HTMLNode, LeafNode, ParentNode


class TestHTMLNode(unittest.TestCase):
    def test_props_to_html(self):
        node = HTMLNode(
            "a",
            "click me",
            None,
            {"href": "https://www.google.com", "target": "_blank"},
        )
        self.assertEqual(
            node.props_to_html(),
            ' href="https://www.google.com" target="_blank"',
        )

    def test_props_to_html_single_prop(self):
        node = HTMLNode("a", "link", props={"href": "https://www.boot.dev"})
        self.assertEqual(node.props_to_html(), ' href="https://www.boot.dev"')

    def test_props_to_html_none(self):
        node = HTMLNode("p", "hello")
        self.assertEqual(node.props_to_html(), "")

    def test_props_to_html_empty_dict(self):
        node = HTMLNode("p", "hello", props={})
        self.assertEqual(node.props_to_html(), "")

    def test_defaults_are_none(self):
        node = HTMLNode()
        self.assertIsNone(node.tag)
        self.assertIsNone(node.value)
        self.assertIsNone(node.children)
        self.assertIsNone(node.props)

    def test_values(self):
        child = HTMLNode("span", "inner")
        node = HTMLNode("div", None, [child], {"class": "box"})
        self.assertEqual(node.tag, "div")
        self.assertIsNone(node.value)
        self.assertEqual(node.children, [child])
        self.assertEqual(node.props, {"class": "box"})

    def test_to_html_not_implemented(self):
        node = HTMLNode("p", "hello")
        with self.assertRaises(NotImplementedError):
            node.to_html()

    def test_repr(self):
        node = HTMLNode("p", "What a strange world", None, {"class": "primary"})
        self.assertEqual(
            repr(node),
            "HTMLNode(p, What a strange world, None, {'class': 'primary'})",
        )


class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_a(self):
        node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})
        self.assertEqual(
            node.to_html(),
            '<a href="https://www.google.com">Click me!</a>',
        )

    def test_leaf_to_html_multiple_props(self):
        node = LeafNode(
            "a",
            "Click me!",
            {"href": "https://www.google.com", "target": "_blank"},
        )
        self.assertEqual(
            node.to_html(),
            '<a href="https://www.google.com" target="_blank">Click me!</a>',
        )

    def test_leaf_to_html_other_tags(self):
        self.assertEqual(LeafNode("b", "bold").to_html(), "<b>bold</b>")
        self.assertEqual(LeafNode("i", "italic").to_html(), "<i>italic</i>")
        self.assertEqual(LeafNode("code", "x = 1").to_html(), "<code>x = 1</code>")
        self.assertEqual(LeafNode("h1", "Title").to_html(), "<h1>Title</h1>")

    def test_leaf_to_html_no_tag(self):
        node = LeafNode(None, "Just some raw text")
        self.assertEqual(node.to_html(), "Just some raw text")

    def test_leaf_to_html_no_value(self):
        node = LeafNode("p", None)
        with self.assertRaises(ValueError):
            node.to_html()

    def test_leaf_has_no_children(self):
        node = LeafNode("p", "text")
        self.assertIsNone(node.children)

    def test_leaf_is_html_node(self):
        self.assertIsInstance(LeafNode("p", "text"), HTMLNode)

    def test_leaf_repr(self):
        node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})
        self.assertEqual(
            repr(node),
            "LeafNode(a, Click me!, {'href': 'https://www.google.com'})",
        )


class TestParentNode(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_many_children(self):
        node = ParentNode(
            "p",
            [
                LeafNode("b", "Bold text"),
                LeafNode(None, "Normal text"),
                LeafNode("i", "italic text"),
                LeafNode(None, "Normal text"),
            ],
        )
        self.assertEqual(
            node.to_html(),
            "<p><b>Bold text</b>Normal text<i>italic text</i>Normal text</p>",
        )

    def test_to_html_with_props(self):
        node = ParentNode(
            "div",
            [LeafNode("a", "link", {"href": "https://www.boot.dev"})],
            {"class": "box", "id": "main"},
        )
        self.assertEqual(
            node.to_html(),
            '<div class="box" id="main"><a href="https://www.boot.dev">link</a></div>',
        )

    def test_to_html_deep_nesting(self):
        node = ParentNode(
            "div",
            [
                ParentNode(
                    "ul",
                    [
                        ParentNode("li", [LeafNode("b", "one")]),
                        ParentNode("li", [LeafNode(None, "two")]),
                    ],
                ),
                LeafNode("p", "after"),
            ],
        )
        self.assertEqual(
            node.to_html(),
            "<div><ul><li><b>one</b></li><li>two</li></ul><p>after</p></div>",
        )

    def test_to_html_empty_children_list(self):
        node = ParentNode("div", [])
        self.assertEqual(node.to_html(), "<div></div>")

    def test_to_html_no_tag(self):
        node = ParentNode(None, [LeafNode("b", "x")])
        with self.assertRaises(ValueError) as ctx:
            node.to_html()
        self.assertIn("tag", str(ctx.exception))

    def test_to_html_no_children(self):
        node = ParentNode("div", None)
        with self.assertRaises(ValueError) as ctx:
            node.to_html()
        self.assertIn("children", str(ctx.exception))

    def test_error_messages_differ(self):
        with self.assertRaises(ValueError) as no_tag:
            ParentNode(None, []).to_html()
        with self.assertRaises(ValueError) as no_children:
            ParentNode("div", None).to_html()
        self.assertNotEqual(str(no_tag.exception), str(no_children.exception))

    def test_nested_leaf_without_value_raises(self):
        node = ParentNode("div", [LeafNode("p", None)])
        with self.assertRaises(ValueError):
            node.to_html()

    def test_required_arguments(self):
        with self.assertRaises(TypeError):
            ParentNode("div")

    def test_value_is_none(self):
        node = ParentNode("div", [LeafNode("b", "x")])
        self.assertIsNone(node.value)
        self.assertIsInstance(node, HTMLNode)

    def test_repr(self):
        node = ParentNode("div", [LeafNode("b", "x")], {"class": "box"})
        self.assertEqual(
            repr(node),
            "ParentNode(div, children: [LeafNode(b, x, None)], {'class': 'box'})",
        )

if __name__ == "__main__":
    unittest.main()
