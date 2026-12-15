import sys
from copystatic import copy_static
from textnode import TextNode, TextType
from generatepage import generate_page, generate_pages_recursive

def main():
    node = TextNode("This is osme anchor text", TextType.LINK, "https://www.boot.dev")
    print(node)

    basepath = sys.argv[1] if len(sys.argv) > 1 else "/"
    copy_static("./static", "./docs")
    generate_pages_recursive("./content", "./template.html", "./docs", basepath)

main()
