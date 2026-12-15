import unittest

from inline_markdown import (
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
    text_to_textnodes,
    markdown_to_blocks,
    BlockType,
    block_to_block_type,
    markdown_to_html_node,
)
from textnode import TextNode, TextType
from htmlnode import ParentNode

class TestSplitNodesDelimiter(unittest.TestCase):
    def test_code(self):
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_bold(self):
        node = TextNode("This is **bold** text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode(" text", TextType.TEXT),
            ],
        )

    def test_italic(self):
        node = TextNode("This is _italic_ text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "_", TextType.ITALIC)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" text", TextType.TEXT),
            ],
        )

    def test_multiple_spans_in_one_node(self):
        node = TextNode("a `one` b `two` c", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(
            new_nodes,
            [
                TextNode("a ", TextType.TEXT),
                TextNode("one", TextType.CODE),
                TextNode(" b ", TextType.TEXT),
                TextNode("two", TextType.CODE),
                TextNode(" c", TextType.TEXT),
            ],
        )

    def test_delimiter_at_start(self):
        node = TextNode("**bold** then text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("bold", TextType.BOLD),
                TextNode(" then text", TextType.TEXT),
            ],
        )

    def test_delimiter_at_end(self):
        node = TextNode("text then **bold**", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("text then ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
            ],
        )

    def test_whole_node_is_delimited(self):
        node = TextNode("`all code`", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(new_nodes, [TextNode("all code", TextType.CODE)])

    def test_no_delimiter_returns_same_text(self):
        node = TextNode("nothing special here", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(new_nodes, [TextNode("nothing special here", TextType.TEXT)])

    def test_multiple_input_nodes(self):
        nodes = [
            TextNode("first `a` node", TextType.TEXT),
            TextNode("second `b` node", TextType.TEXT),
        ]
        new_nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
        self.assertEqual(
            new_nodes,
            [
                TextNode("first ", TextType.TEXT),
                TextNode("a", TextType.CODE),
                TextNode(" node", TextType.TEXT),
                TextNode("second ", TextType.TEXT),
                TextNode("b", TextType.CODE),
                TextNode(" node", TextType.TEXT),
            ],
        )

    def test_non_text_nodes_pass_through(self):
        bold = TextNode("has `backticks` inside", TextType.BOLD)
        link = TextNode("a `link`", TextType.LINK, "https://www.boot.dev")
        new_nodes = split_nodes_delimiter([bold, link], "`", TextType.CODE)
        self.assertEqual(new_nodes, [bold, link])

    def test_mixed_node_types(self):
        nodes = [
            TextNode("plain `code`", TextType.TEXT),
            TextNode("already bold", TextType.BOLD),
        ]
        new_nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
        self.assertEqual(
            new_nodes,
            [
                TextNode("plain ", TextType.TEXT),
                TextNode("code", TextType.CODE),
                TextNode("already bold", TextType.BOLD),
            ],
        )

    def test_empty_list(self):
        self.assertEqual(split_nodes_delimiter([], "`", TextType.CODE), [])

    def test_does_not_modify_input(self):
        node = TextNode("a `b` c", TextType.TEXT)
        nodes = [node]
        split_nodes_delimiter(nodes, "`", TextType.CODE)
        self.assertEqual(nodes, [TextNode("a `b` c", TextType.TEXT)])
        self.assertEqual(node.text, "a `b` c")

    def test_unclosed_delimiter_raises(self):
        node = TextNode("This is `unclosed code", TextType.TEXT)
        with self.assertRaises(ValueError) as ctx:
            split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertIn("`", str(ctx.exception))

    def test_unclosed_bold_raises(self):
        node = TextNode("This is **unclosed bold", TextType.TEXT)
        with self.assertRaises(ValueError):
            split_nodes_delimiter([node], "**", TextType.BOLD)

    def test_three_delimiters_raises(self):
        node = TextNode("a `b` c `d", TextType.TEXT)
        with self.assertRaises(ValueError):
            split_nodes_delimiter([node], "`", TextType.CODE)

    def test_chained_bold_then_italic_then_code(self):
        node = TextNode("a **bold** b _italic_ c `code` d", TextType.TEXT)
        nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
        nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
        self.assertEqual(
            nodes,
            [
                TextNode("a ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode(" b ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" c ", TextType.TEXT),
                TextNode("code", TextType.CODE),
                TextNode(" d", TextType.TEXT),
            ],
        )

    def test_chained_keeps_earlier_results(self):
        node = TextNode("**bold** and _italic_", TextType.TEXT)
        nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
        self.assertEqual(
            nodes,
            [
                TextNode("bold", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
            ],
        )

    def test_underscore_inside_code_is_untouched_when_code_goes_first(self):
        node = TextNode("see `snake_case_name` and _italic_", TextType.TEXT)
        nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
        self.assertEqual(
            nodes,
            [
                TextNode("see ", TextType.TEXT),
                TextNode("snake_case_name", TextType.CODE),
                TextNode(" and ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
            ],
        )

class TestExtractMarkdown(unittest.TestCase):
    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_extract_markdown_links(self):
        matches = extract_markdown_links(
            "A link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        )
        self.assertListEqual(
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
            matches,
        )

    def test_extract_images_ignores_links(self):
        matches = extract_markdown_images("just a [link](https://www.boot.dev)")
        self.assertListEqual([], matches)

    def test_extract_links_ignores_images(self):
        matches = extract_markdown_links("just an ![image](https://i.imgur.com/a.png)")
        self.assertListEqual([], matches)

    def test_extract_mixed(self):
        text = "![img](https://i.imgur.com/a.png) and [link](https://www.boot.dev)"
        self.assertListEqual(
            [("img", "https://i.imgur.com/a.png")], extract_markdown_images(text)
        )
        self.assertListEqual(
            [("link", "https://www.boot.dev")], extract_markdown_links(text)
        )

class TestSplitNodesImage(unittest.TestCase):
    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_single_image_with_trailing_text(self):
        node = TextNode("before ![pic](https://x.com/p.png) after", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("before ", TextType.TEXT),
                TextNode("pic", TextType.IMAGE, "https://x.com/p.png"),
                TextNode(" after", TextType.TEXT),
            ],
            split_nodes_image([node]),
        )

    def test_image_at_start(self):
        node = TextNode("![pic](https://x.com/p.png) then text", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("pic", TextType.IMAGE, "https://x.com/p.png"),
                TextNode(" then text", TextType.TEXT),
            ],
            split_nodes_image([node]),
        )

    def test_image_at_end(self):
        node = TextNode("text then ![pic](https://x.com/p.png)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("text then ", TextType.TEXT),
                TextNode("pic", TextType.IMAGE, "https://x.com/p.png"),
            ],
            split_nodes_image([node]),
        )

    def test_only_an_image(self):
        node = TextNode("![pic](https://x.com/p.png)", TextType.TEXT)
        self.assertListEqual(
            [TextNode("pic", TextType.IMAGE, "https://x.com/p.png")],
            split_nodes_image([node]),
        )

    def test_adjacent_images_have_no_empty_text_between(self):
        node = TextNode("![a](https://x.com/a.png)![b](https://x.com/b.png)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("a", TextType.IMAGE, "https://x.com/a.png"),
                TextNode("b", TextType.IMAGE, "https://x.com/b.png"),
            ],
            split_nodes_image([node]),
        )

    def test_same_image_twice(self):
        node = TextNode(
            "one ![pic](https://x.com/p.png) two ![pic](https://x.com/p.png) three",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("one ", TextType.TEXT),
                TextNode("pic", TextType.IMAGE, "https://x.com/p.png"),
                TextNode(" two ", TextType.TEXT),
                TextNode("pic", TextType.IMAGE, "https://x.com/p.png"),
                TextNode(" three", TextType.TEXT),
            ],
            split_nodes_image([node]),
        )

    def test_empty_alt_text(self):
        node = TextNode("see ![](https://x.com/p.png) here", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("see ", TextType.TEXT),
                TextNode("", TextType.IMAGE, "https://x.com/p.png"),
                TextNode(" here", TextType.TEXT),
            ],
            split_nodes_image([node]),
        )

    def test_no_images_returns_node_unchanged(self):
        node = TextNode("no images in here", TextType.TEXT)
        self.assertListEqual([node], split_nodes_image([node]))

    def test_links_are_left_alone(self):
        node = TextNode("a [link](https://www.boot.dev) only", TextType.TEXT)
        self.assertListEqual(
            [TextNode("a [link](https://www.boot.dev) only", TextType.TEXT)],
            split_nodes_image([node]),
        )

    def test_link_next_to_image_stays_in_text(self):
        node = TextNode(
            "[link](https://www.boot.dev) and ![pic](https://x.com/p.png)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("[link](https://www.boot.dev) and ", TextType.TEXT),
                TextNode("pic", TextType.IMAGE, "https://x.com/p.png"),
            ],
            split_nodes_image([node]),
        )

    def test_multiple_input_nodes(self):
        nodes = [
            TextNode("a ![one](https://x.com/1.png)", TextType.TEXT),
            TextNode("b ![two](https://x.com/2.png)", TextType.TEXT),
        ]
        self.assertListEqual(
            [
                TextNode("a ", TextType.TEXT),
                TextNode("one", TextType.IMAGE, "https://x.com/1.png"),
                TextNode("b ", TextType.TEXT),
                TextNode("two", TextType.IMAGE, "https://x.com/2.png"),
            ],
            split_nodes_image(nodes),
        )

    def test_non_text_nodes_pass_through(self):
        bold = TextNode("![not split](https://x.com/p.png)", TextType.BOLD)
        existing = TextNode("pic", TextType.IMAGE, "https://x.com/p.png")
        self.assertListEqual([bold, existing], split_nodes_image([bold, existing]))

    def test_empty_list(self):
        self.assertListEqual([], split_nodes_image([]))

    def test_does_not_modify_input(self):
        node = TextNode("a ![pic](https://x.com/p.png) b", TextType.TEXT)
        nodes = [node]
        split_nodes_image(nodes)
        self.assertEqual(len(nodes), 1)
        self.assertEqual(node.text, "a ![pic](https://x.com/p.png) b")
        self.assertEqual(node.text_type, TextType.TEXT)

    def test_malformed_image_stays_as_text(self):
        node = TextNode("broken ![pic](https://x.com/p.png and more", TextType.TEXT)
        self.assertListEqual([node], split_nodes_image([node]))

class TestSplitNodesLink(unittest.TestCase):
    def test_split_links(self):
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is text with a link ", TextType.TEXT),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode(
                    "to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"
                ),
            ],
            new_nodes,
        )

    def test_single_link_with_trailing_text(self):
        node = TextNode("before [site](https://x.com) after", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("before ", TextType.TEXT),
                TextNode("site", TextType.LINK, "https://x.com"),
                TextNode(" after", TextType.TEXT),
            ],
            split_nodes_link([node]),
        )

    def test_link_at_start(self):
        node = TextNode("[site](https://x.com) then text", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("site", TextType.LINK, "https://x.com"),
                TextNode(" then text", TextType.TEXT),
            ],
            split_nodes_link([node]),
        )

    def test_link_at_end(self):
        node = TextNode("text then [site](https://x.com)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("text then ", TextType.TEXT),
                TextNode("site", TextType.LINK, "https://x.com"),
            ],
            split_nodes_link([node]),
        )

    def test_only_a_link(self):
        node = TextNode("[site](https://x.com)", TextType.TEXT)
        self.assertListEqual(
            [TextNode("site", TextType.LINK, "https://x.com")],
            split_nodes_link([node]),
        )

    def test_adjacent_links_have_no_empty_text_between(self):
        node = TextNode("[a](https://x.com/a)[b](https://x.com/b)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("a", TextType.LINK, "https://x.com/a"),
                TextNode("b", TextType.LINK, "https://x.com/b"),
            ],
            split_nodes_link([node]),
        )

    def test_same_link_twice(self):
        node = TextNode(
            "one [site](https://x.com) two [site](https://x.com) three",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("one ", TextType.TEXT),
                TextNode("site", TextType.LINK, "https://x.com"),
                TextNode(" two ", TextType.TEXT),
                TextNode("site", TextType.LINK, "https://x.com"),
                TextNode(" three", TextType.TEXT),
            ],
            split_nodes_link([node]),
        )

    def test_no_links_returns_node_unchanged(self):
        node = TextNode("no links in here", TextType.TEXT)
        self.assertListEqual([node], split_nodes_link([node]))

    def test_images_are_not_treated_as_links(self):
        node = TextNode("an ![pic](https://x.com/p.png) only", TextType.TEXT)
        self.assertListEqual(
            [TextNode("an ![pic](https://x.com/p.png) only", TextType.TEXT)],
            split_nodes_link([node]),
        )

    def test_image_next_to_link_stays_in_text(self):
        node = TextNode(
            "![pic](https://x.com/p.png) and [site](https://x.com)", TextType.TEXT
        )
        self.assertListEqual(
            [
                TextNode("![pic](https://x.com/p.png) and ", TextType.TEXT),
                TextNode("site", TextType.LINK, "https://x.com"),
            ],
            split_nodes_link([node]),
        )

    def test_multiple_input_nodes(self):
        nodes = [
            TextNode("a [one](https://x.com/1)", TextType.TEXT),
            TextNode("b [two](https://x.com/2)", TextType.TEXT),
        ]
        self.assertListEqual(
            [
                TextNode("a ", TextType.TEXT),
                TextNode("one", TextType.LINK, "https://x.com/1"),
                TextNode("b ", TextType.TEXT),
                TextNode("two", TextType.LINK, "https://x.com/2"),
            ],
            split_nodes_link(nodes),
        )

    def test_non_text_nodes_pass_through(self):
        bold = TextNode("[not split](https://x.com)", TextType.BOLD)
        existing = TextNode("site", TextType.LINK, "https://x.com")
        self.assertListEqual([bold, existing], split_nodes_link([bold, existing]))

    def test_empty_list(self):
        self.assertListEqual([], split_nodes_link([]))

    def test_does_not_modify_input(self):
        node = TextNode("a [site](https://x.com) b", TextType.TEXT)
        nodes = [node]
        split_nodes_link(nodes)
        self.assertEqual(len(nodes), 1)
        self.assertEqual(node.text, "a [site](https://x.com) b")
        self.assertEqual(node.text_type, TextType.TEXT)

    def test_malformed_link_stays_as_text(self):
        node = TextNode("broken [site](https://x.com and more", TextType.TEXT)
        self.assertListEqual([node], split_nodes_link([node]))

    def test_brackets_without_parens_stay_as_text(self):
        node = TextNode("a [just brackets] here", TextType.TEXT)
        self.assertListEqual([node], split_nodes_link([node]))

class TestChainedSplitting(unittest.TestCase):
    def test_images_then_links(self):
        node = TextNode(
            "intro ![pic](https://x.com/p.png) middle [site](https://x.com) end",
            TextType.TEXT,
        )
        nodes = split_nodes_image([node])
        nodes = split_nodes_link(nodes)
        self.assertListEqual(
            [
                TextNode("intro ", TextType.TEXT),
                TextNode("pic", TextType.IMAGE, "https://x.com/p.png"),
                TextNode(" middle ", TextType.TEXT),
                TextNode("site", TextType.LINK, "https://x.com"),
                TextNode(" end", TextType.TEXT),
            ],
            nodes,
        )

    def test_links_then_images_gives_same_result(self):
        node = TextNode(
            "intro ![pic](https://x.com/p.png) middle [site](https://x.com) end",
            TextType.TEXT,
        )
        nodes = split_nodes_link([node])
        nodes = split_nodes_image(nodes)
        self.assertListEqual(
            [
                TextNode("intro ", TextType.TEXT),
                TextNode("pic", TextType.IMAGE, "https://x.com/p.png"),
                TextNode(" middle ", TextType.TEXT),
                TextNode("site", TextType.LINK, "https://x.com"),
                TextNode(" end", TextType.TEXT),
            ],
            nodes,
        )

    def test_all_splitters_together(self):
        node = TextNode(
            "a **bold** b ![pic](https://x.com/p.png) c [site](https://x.com) d `code` e",
            TextType.TEXT,
        )
        nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        nodes = split_nodes_image(nodes)
        nodes = split_nodes_link(nodes)
        nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
        self.assertListEqual(
            [
                TextNode("a ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode(" b ", TextType.TEXT),
                TextNode("pic", TextType.IMAGE, "https://x.com/p.png"),
                TextNode(" c ", TextType.TEXT),
                TextNode("site", TextType.LINK, "https://x.com"),
                TextNode(" d ", TextType.TEXT),
                TextNode("code", TextType.CODE),
                TextNode(" e", TextType.TEXT),
            ],
            nodes,
        )

    def test_splitting_twice_changes_nothing(self):
        node = TextNode("a [site](https://x.com) b", TextType.TEXT)
        once = split_nodes_link([node])
        twice = split_nodes_link(once)
        self.assertListEqual(once, twice)

class TestTextToTextNodes(unittest.TestCase):
    def test_full_example(self):
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        self.assertListEqual(
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode(
                    "obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"
                ),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
            text_to_textnodes(text),
        )

    def test_plain_text(self):
        self.assertListEqual(
            [TextNode("just some plain text", TextType.TEXT)],
            text_to_textnodes("just some plain text"),
        )

    def test_empty_string(self):
        self.assertListEqual([], text_to_textnodes(""))

    def test_only_bold(self):
        self.assertListEqual(
            [TextNode("bold", TextType.BOLD)], text_to_textnodes("**bold**")
        )

    def test_only_italic(self):
        self.assertListEqual(
            [TextNode("italic", TextType.ITALIC)], text_to_textnodes("_italic_")
        )

    def test_only_code(self):
        self.assertListEqual(
            [TextNode("code", TextType.CODE)], text_to_textnodes("`code`")
        )

    def test_only_image(self):
        self.assertListEqual(
            [TextNode("pic", TextType.IMAGE, "https://x.com/p.png")],
            text_to_textnodes("![pic](https://x.com/p.png)"),
        )

    def test_only_link(self):
        self.assertListEqual(
            [TextNode("site", TextType.LINK, "https://x.com")],
            text_to_textnodes("[site](https://x.com)"),
        )

    def test_adjacent_formats_without_text_between(self):
        self.assertListEqual(
            [
                TextNode("a", TextType.BOLD),
                TextNode("b", TextType.ITALIC),
                TextNode("c", TextType.CODE),
            ],
            text_to_textnodes("**a**_b_`c`"),
        )

    def test_multiple_of_the_same_kind(self):
        self.assertListEqual(
            [
                TextNode("one", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("two", TextType.BOLD),
                TextNode(" then ", TextType.TEXT),
                TextNode("a", TextType.LINK, "https://x.com/a"),
                TextNode(" ", TextType.TEXT),
                TextNode("b", TextType.LINK, "https://x.com/b"),
            ],
            text_to_textnodes(
                "**one** and **two** then [a](https://x.com/a) [b](https://x.com/b)"
            ),
        )

    def test_underscores_in_urls_are_not_italic(self):
        self.assertListEqual(
            [
                TextNode("see ", TextType.TEXT),
                TextNode("docs", TextType.LINK, "https://x.com/my_page_name"),
                TextNode(" and ", TextType.TEXT),
                TextNode("pic", TextType.IMAGE, "https://x.com/a_b_c.png"),
            ],
            text_to_textnodes(
                "see [docs](https://x.com/my_page_name) and ![pic](https://x.com/a_b_c.png)"
            ),
        )

    def test_underscores_in_code_are_not_italic(self):
        self.assertListEqual(
            [
                TextNode("call ", TextType.TEXT),
                TextNode("snake_case_name", TextType.CODE),
                TextNode(" now", TextType.TEXT),
            ],
            text_to_textnodes("call `snake_case_name` now"),
        )

    def test_bold_markers_in_code_are_not_bold(self):
        self.assertListEqual(
            [
                TextNode("use ", TextType.TEXT),
                TextNode("**not bold**", TextType.CODE),
                TextNode(" here", TextType.TEXT),
            ],
            text_to_textnodes("use `**not bold**` here"),
        )

    def test_image_syntax_in_code_is_not_an_image(self):
        self.assertListEqual(
            [
                TextNode("write ", TextType.TEXT),
                TextNode("![alt](https://x.com/p.png)", TextType.CODE),
            ],
            text_to_textnodes("write `![alt](https://x.com/p.png)`"),
        )

    def test_multiline_text_is_preserved(self):
        self.assertListEqual(
            [
                TextNode("line one\n", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode("\nline two", TextType.TEXT),
            ],
            text_to_textnodes("line one\n**bold**\nline two"),
        )

    def test_unclosed_bold_raises(self):
        with self.assertRaises(ValueError):
            text_to_textnodes("this is **not closed")

    def test_unclosed_italic_raises(self):
        with self.assertRaises(ValueError):
            text_to_textnodes("this is _not closed")

    def test_unclosed_code_raises(self):
        with self.assertRaises(ValueError):
            text_to_textnodes("this is `not closed")

    def test_malformed_link_stays_text(self):
        self.assertListEqual(
            [TextNode("a [broken](https://x.com link", TextType.TEXT)],
            text_to_textnodes("a [broken](https://x.com link"),
        )

    def test_node_types_in_example_order(self):
        text = "a **b** c _d_ e `f` g ![h](https://x.com/h.png) i [j](https://x.com/j)"
        types = [n.text_type for n in text_to_textnodes(text)]
        self.assertListEqual(
            [
                TextType.TEXT, TextType.BOLD, TextType.TEXT, TextType.ITALIC,
                TextType.TEXT, TextType.CODE, TextType.TEXT, TextType.IMAGE,
                TextType.TEXT, TextType.LINK,
            ],
            types,
        )

class TestMarkdownToBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_heading_paragraph_list(self):
        md = """# This is a heading

This is a paragraph of text. It has some **bold** and _italic_ words inside of it.

- This is the first list item in a list block
- This is a list item
- This is another list item"""
        self.assertEqual(
            markdown_to_blocks(md),
            [
                "# This is a heading",
                "This is a paragraph of text. It has some **bold** and _italic_ words inside of it.",
                "- This is the first list item in a list block\n- This is a list item\n- This is another list item",
            ],
        )

    def test_excessive_newlines(self):
        md = "first\n\n\n\n\nsecond\n\n\n\n\n\nthird"
        self.assertEqual(markdown_to_blocks(md), ["first", "second", "third"])

    def test_leading_and_trailing_newlines(self):
        md = "\n\n\n\nonly block\n\n\n\n"
        self.assertEqual(markdown_to_blocks(md), ["only block"])

    def test_leading_and_trailing_whitespace_is_stripped(self):
        md = "   spaced out   \n\n\t tabbed \t\n\nplain"
        self.assertEqual(markdown_to_blocks(md), ["spaced out", "tabbed", "plain"])

    def test_single_block(self):
        self.assertEqual(markdown_to_blocks("just one block"), ["just one block"])

    def test_single_newlines_stay_inside_a_block(self):
        md = "line one\nline two\nline three"
        self.assertEqual(markdown_to_blocks(md), ["line one\nline two\nline three"])

    def test_empty_string(self):
        self.assertEqual(markdown_to_blocks(""), [])

    def test_only_whitespace_and_newlines(self):
        self.assertEqual(markdown_to_blocks("\n\n   \n\n\t\n\n"), [])

    def test_whitespace_only_block_between_blocks_is_removed(self):
        md = "first\n\n   \n\nsecond"
        self.assertEqual(markdown_to_blocks(md), ["first", "second"])

    def test_inner_spacing_is_preserved(self):
        md = "a  b   c\n\nd    e"
        self.assertEqual(markdown_to_blocks(md), ["a  b   c", "d    e"])

    def test_windows_line_endings(self):
        md = "first block\r\nstill first\r\n\r\nsecond block"
        self.assertEqual(
            markdown_to_blocks(md), ["first block\nstill first", "second block"]
        )

    def test_code_block_with_inner_blank_line_is_split(self):
        md = "```\ncode\n\nmore code\n```"
        self.assertEqual(markdown_to_blocks(md), ["```\ncode", "more code\n```"])

    def test_many_blocks(self):
        md = "\n\n".join(f"block {i}" for i in range(50))
        blocks = markdown_to_blocks(md)
        self.assertEqual(len(blocks), 50)
        self.assertEqual(blocks[0], "block 0")
        self.assertEqual(blocks[-1], "block 49")

class TestMarkdownToBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_heading_paragraph_list(self):
        md = """# This is a heading

This is a paragraph of text. It has some **bold** and _italic_ words inside of it.

- This is the first list item in a list block
- This is a list item
- This is another list item"""
        self.assertEqual(
            markdown_to_blocks(md),
            [
                "# This is a heading",
                "This is a paragraph of text. It has some **bold** and _italic_ words inside of it.",
                "- This is the first list item in a list block\n- This is a list item\n- This is another list item",
            ],
        )

    def test_excessive_newlines(self):
        md = "first\n\n\n\n\nsecond\n\n\n\n\n\nthird"
        self.assertEqual(markdown_to_blocks(md), ["first", "second", "third"])

    def test_leading_and_trailing_newlines(self):
        md = "\n\n\n\nonly block\n\n\n\n"
        self.assertEqual(markdown_to_blocks(md), ["only block"])

    def test_leading_and_trailing_whitespace_is_stripped(self):
        md = "   spaced out   \n\n\t tabbed \t\n\nplain"
        self.assertEqual(markdown_to_blocks(md), ["spaced out", "tabbed", "plain"])

    def test_single_block(self):
        self.assertEqual(markdown_to_blocks("just one block"), ["just one block"])

    def test_single_newlines_stay_inside_a_block(self):
        md = "line one\nline two\nline three"
        self.assertEqual(markdown_to_blocks(md), ["line one\nline two\nline three"])

    def test_empty_string(self):
        self.assertEqual(markdown_to_blocks(""), [])

    def test_only_whitespace_and_newlines(self):
        self.assertEqual(markdown_to_blocks("\n\n   \n\n\t\n\n"), [])

    def test_whitespace_only_block_between_blocks_is_removed(self):
        md = "first\n\n   \n\nsecond"
        self.assertEqual(markdown_to_blocks(md), ["first", "second"])

    def test_inner_spacing_is_preserved(self):
        md = "a  b   c\n\nd    e"
        self.assertEqual(markdown_to_blocks(md), ["a  b   c", "d    e"])

    def test_windows_line_endings(self):
        md = "first block\r\nstill first\r\n\r\nsecond block"
        self.assertEqual(
            markdown_to_blocks(md), ["first block\nstill first", "second block"]
        )

    def test_code_block_with_inner_blank_line_is_split(self):
        md = "```\ncode\n\nmore code\n```"
        self.assertEqual(markdown_to_blocks(md), ["```\ncode", "more code\n```"])

    def test_many_blocks(self):
        md = "\n\n".join(f"block {i}" for i in range(50))
        blocks = markdown_to_blocks(md)
        self.assertEqual(len(blocks), 50)
        self.assertEqual(blocks[0], "block 0")
        self.assertEqual(blocks[-1], "block 49")


class TestBlockToBlockType(unittest.TestCase):
    def test_enum_members_and_values(self):
        self.assertEqual(
            [b.value for b in BlockType],
            ["paragraph", "heading", "code", "quote", "unordered_list", "ordered_list"],
        )

    # headings
    def test_headings_levels_1_to_6(self):
        for level in range(1, 7):
            block = "#" * level + " Heading text"
            self.assertEqual(block_to_block_type(block), BlockType.HEADING, block)

    def test_seven_hashes_is_not_a_heading(self):
        self.assertEqual(block_to_block_type("####### too deep"), BlockType.PARAGRAPH)

    def test_hash_without_space_is_not_a_heading(self):
        self.assertEqual(block_to_block_type("#no space"), BlockType.PARAGRAPH)
        self.assertEqual(block_to_block_type("##no space"), BlockType.PARAGRAPH)

    def test_lone_hash_is_not_a_heading(self):
        self.assertEqual(block_to_block_type("#"), BlockType.PARAGRAPH)

    def test_heading_with_inline_formatting(self):
        self.assertEqual(
            block_to_block_type("## A **bold** and _italic_ title"), BlockType.HEADING
        )

    def test_hash_in_the_middle_is_not_a_heading(self):
        self.assertEqual(block_to_block_type("not # a heading"), BlockType.PARAGRAPH)

    # code
    def test_code_block(self):
        block = "```\nprint('hi')\nprint('there')\n```"
        self.assertEqual(block_to_block_type(block), BlockType.CODE)

    def test_code_block_single_line_of_code(self):
        self.assertEqual(block_to_block_type("```\ncode\n```"), BlockType.CODE)

    def test_empty_code_block(self):
        self.assertEqual(block_to_block_type("```\n```"), BlockType.CODE)

    def test_code_block_keeps_markdown_looking_lines(self):
        block = "```\n# not a heading\n- not a list\n> not a quote\n```"
        self.assertEqual(block_to_block_type(block), BlockType.CODE)

    def test_code_block_without_closing_fence(self):
        self.assertEqual(block_to_block_type("```\ncode with no end"), BlockType.PARAGRAPH)

    def test_code_block_without_newline_after_opening_fence(self):
        self.assertEqual(block_to_block_type("```code```"), BlockType.PARAGRAPH)

    def test_code_block_with_language_tag_is_not_matched(self):
        self.assertEqual(
            block_to_block_type("```python\nprint('hi')\n```"), BlockType.PARAGRAPH
        )

    def test_lone_backticks_are_a_paragraph(self):
        self.assertEqual(block_to_block_type("```"), BlockType.PARAGRAPH)

    # quotes
    def test_quote_single_line(self):
        self.assertEqual(block_to_block_type("> a quote"), BlockType.QUOTE)

    def test_quote_multiple_lines(self):
        self.assertEqual(
            block_to_block_type("> line one\n> line two\n> line three"),
            BlockType.QUOTE,
        )

    def test_quote_space_after_marker_is_optional(self):
        self.assertEqual(block_to_block_type(">no space"), BlockType.QUOTE)
        self.assertEqual(block_to_block_type(">one\n> two"), BlockType.QUOTE)

    def test_quote_missing_marker_on_one_line(self):
        self.assertEqual(
            block_to_block_type("> line one\nline two\n> line three"),
            BlockType.PARAGRAPH,
        )

    # unordered lists
    def test_unordered_list(self):
        self.assertEqual(
            block_to_block_type("- one\n- two\n- three"), BlockType.UNORDERED_LIST
        )

    def test_unordered_list_single_item(self):
        self.assertEqual(block_to_block_type("- just one"), BlockType.UNORDERED_LIST)

    def test_dash_without_space_is_not_a_list(self):
        self.assertEqual(block_to_block_type("-no space"), BlockType.PARAGRAPH)
        self.assertEqual(block_to_block_type("- one\n-two"), BlockType.PARAGRAPH)

    def test_unordered_list_with_one_bad_line(self):
        self.assertEqual(
            block_to_block_type("- one\ntwo\n- three"), BlockType.PARAGRAPH
        )

    def test_asterisk_bullets_are_not_matched(self):
        self.assertEqual(block_to_block_type("* one\n* two"), BlockType.PARAGRAPH)

    # ordered lists
    def test_ordered_list(self):
        self.assertEqual(
            block_to_block_type("1. one\n2. two\n3. three"), BlockType.ORDERED_LIST
        )

    def test_ordered_list_single_item(self):
        self.assertEqual(block_to_block_type("1. only"), BlockType.ORDERED_LIST)

    def test_ordered_list_with_double_digit_numbers(self):
        block = "\n".join(f"{i}. item {i}" for i in range(1, 13))
        self.assertEqual(block_to_block_type(block), BlockType.ORDERED_LIST)

    def test_ordered_list_must_start_at_one(self):
        self.assertEqual(block_to_block_type("2. two\n3. three"), BlockType.PARAGRAPH)
        self.assertEqual(block_to_block_type("0. zero\n1. one"), BlockType.PARAGRAPH)

    def test_ordered_list_must_increment_by_one(self):
        self.assertEqual(block_to_block_type("1. one\n3. three"), BlockType.PARAGRAPH)
        self.assertEqual(block_to_block_type("1. one\n1. again"), BlockType.PARAGRAPH)
        self.assertEqual(
            block_to_block_type("1. one\n2. two\n2. three"), BlockType.PARAGRAPH
        )

    def test_ordered_list_needs_dot_and_space(self):
        self.assertEqual(block_to_block_type("1.one"), BlockType.PARAGRAPH)
        self.assertEqual(block_to_block_type("1) one\n2) two"), BlockType.PARAGRAPH)

    def test_ordered_list_with_leading_zero(self):
        self.assertEqual(block_to_block_type("01. one"), BlockType.PARAGRAPH)

    def test_ordered_list_with_one_bad_line(self):
        self.assertEqual(
            block_to_block_type("1. one\ntwo\n3. three"), BlockType.PARAGRAPH
        )

    # paragraphs
    def test_plain_paragraph(self):
        self.assertEqual(
            block_to_block_type("Just a normal paragraph of text."), BlockType.PARAGRAPH
        )

    def test_multiline_paragraph(self):
        self.assertEqual(
            block_to_block_type("first line\nsecond line\nthird line"),
            BlockType.PARAGRAPH,
        )

    def test_paragraph_with_inline_markdown(self):
        self.assertEqual(
            block_to_block_type("some **bold** and `code` and [a link](https://x.com)"),
            BlockType.PARAGRAPH,
        )

    def test_empty_block_is_a_paragraph(self):
        self.assertEqual(block_to_block_type(""), BlockType.PARAGRAPH)

    def test_paragraph_that_mentions_a_list_marker_midway(self):
        self.assertEqual(
            block_to_block_type("intro\n- looks like a list item"), BlockType.PARAGRAPH
        )

    # together with markdown_to_blocks
    def test_whole_document(self):
        md = """# Title

A paragraph with **bold** text.

> a quote
> over two lines

- item one
- item two

1. first
2. second

```
code here
```
"""
        types = [block_to_block_type(b) for b in markdown_to_blocks(md)]
        self.assertEqual(
            types,
            [
                BlockType.HEADING,
                BlockType.PARAGRAPH,
                BlockType.QUOTE,
                BlockType.UNORDERED_LIST,
                BlockType.ORDERED_LIST,
                BlockType.CODE,
            ],
        )

class TestMarkdownToHTMLNode(unittest.TestCase):
    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

    def test_returns_a_div_parent_node(self):
        node = markdown_to_html_node("hello")
        self.assertIsInstance(node, ParentNode)
        self.assertEqual(node.tag, "div")
        self.assertEqual(len(node.children), 1)

    def test_empty_markdown(self):
        self.assertEqual(markdown_to_html_node("").to_html(), "<div></div>")
        self.assertEqual(markdown_to_html_node("\n\n  \n\n").to_html(), "<div></div>")

    def test_single_paragraph(self):
        self.assertEqual(
            markdown_to_html_node("Just text.").to_html(), "<div><p>Just text.</p></div>"
        )

    def test_excessive_blank_lines_between_blocks(self):
        md = "one\n\n\n\n\ntwo"
        self.assertEqual(
            markdown_to_html_node(md).to_html(), "<div><p>one</p><p>two</p></div>"
        )

    def test_headings_levels_1_to_6(self):
        for level in range(1, 7):
            md = "#" * level + f" Heading {level}"
            self.assertEqual(
                markdown_to_html_node(md).to_html(),
                f"<div><h{level}>Heading {level}</h{level}></div>",
            )

    def test_heading_with_inline_markdown(self):
        md = "## A **bold** and _italic_ title"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><h2>A <b>bold</b> and <i>italic</i> title</h2></div>",
        )

    def test_seven_hashes_is_a_paragraph(self):
        self.assertEqual(
            markdown_to_html_node("####### too deep").to_html(),
            "<div><p>####### too deep</p></div>",
        )

    def test_quote_single_line(self):
        self.assertEqual(
            markdown_to_html_node("> a quote").to_html(),
            "<div><blockquote>a quote</blockquote></div>",
        )

    def test_quote_multiple_lines_and_optional_space(self):
        md = "> line one\n>line two\n>   line three"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><blockquote>line one line two line three</blockquote></div>",
        )

    def test_quote_with_inline_markdown(self):
        md = "> some **bold** words"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><blockquote>some <b>bold</b> words</blockquote></div>",
        )

    def test_unordered_list(self):
        md = "- one\n- two\n- three"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><ul><li>one</li><li>two</li><li>three</li></ul></div>",
        )

    def test_unordered_list_with_inline_markdown(self):
        md = "- a **bold** item\n- an _italic_ item\n- a `code` item"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><ul><li>a <b>bold</b> item</li><li>an <i>italic</i> item</li><li>a <code>code</code> item</li></ul></div>",
        )

    def test_ordered_list(self):
        md = "1. first\n2. second\n3. third"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><ol><li>first</li><li>second</li><li>third</li></ol></div>",
        )

    def test_ordered_list_with_double_digits(self):
        md = "\n".join(f"{i}. item {i}" for i in range(1, 12))
        html = markdown_to_html_node(md).to_html()
        self.assertTrue(html.startswith("<div><ol><li>item 1</li>"))
        self.assertTrue(html.endswith("<li>item 10</li><li>item 11</li></ol></div>"))

    def test_ordered_list_with_inline_markdown(self):
        md = "1. a [link](https://boot.dev)\n2. some **bold**"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            '<div><ol><li>a <a href="https://boot.dev">link</a></li><li>some <b>bold</b></li></ol></div>',
        )

    def test_code_block_with_no_inline_parsing(self):
        md = "```\n# not a heading\n- not a list\n`not code` and ![x](y)\n```"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><pre><code># not a heading\n- not a list\n`not code` and ![x](y)\n</code></pre></div>",
        )

    def test_empty_code_block(self):
        self.assertEqual(
            markdown_to_html_node("```\n```").to_html(),
            "<div><pre><code></code></pre></div>",
        )

    def test_image_and_link_in_paragraph(self):
        md = "An ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            '<div><p>An <img src="https://i.imgur.com/fJRm4Vk.jpeg" alt="obi wan"></img> and a <a href="https://boot.dev">link</a></p></div>',
        )

    def test_full_document(self):
        md = """# Title

A paragraph with **bold** and _italic_ text.

> a quote
> over two lines

- item one
- item two

1. first
2. second

```
code here
```

Last paragraph.
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div>"
            "<h1>Title</h1>"
            "<p>A paragraph with <b>bold</b> and <i>italic</i> text.</p>"
            "<blockquote>a quote over two lines</blockquote>"
            "<ul><li>item one</li><li>item two</li></ul>"
            "<ol><li>first</li><li>second</li></ol>"
            "<pre><code>code here\n</code></pre>"
            "<p>Last paragraph.</p>"
            "</div>",
        )

    def test_block_order_is_preserved(self):
        md = "para\n\n# head\n\n- list"
        node = markdown_to_html_node(md)
        self.assertEqual([c.tag for c in node.children], ["p", "h1", "ul"])

    def test_unclosed_inline_marker_raises(self):
        with self.assertRaises(ValueError):
            markdown_to_html_node("this is **not closed")

if __name__ == "__main__":
    unittest.main()
