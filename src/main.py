from copystatic import copy_static
from textnode import TextNode, TextType
from generatepage import generate_page, generate_pages_recursive

def main():
    node = TextNode("This is osme anchor text", TextType.LINK, "https://www.boot.dev")
    print(node)

    copy_static("./static", "./public")
    generate_pages_recursive("./content", "./template.html", "./public")

main()
