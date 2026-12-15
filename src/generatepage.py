import os
import re

from inline_markdown import markdown_to_html_node


def extract_title(markdown):
    in_fence = False
    for line in markdown.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if line.startswith("# "):
            title = line[2:].strip()
            if title:
                return title
    raise ValueError("no h1 header found in markdown")


def generate_page(from_path, template_path, dest_path):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path, encoding="utf-8") as f:
        markdown = f.read()
    with open(template_path, encoding="utf-8") as f:
        template = f.read()

    content = markdown_to_html_node(markdown).to_html()
    title = extract_title(markdown)

    values = {"Title": title, "Content": content}
    page = re.sub(r"\{\{ (Title|Content) \}\}", lambda m: values[m.group(1)], template)

    dest_dir = os.path.dirname(dest_path)
    if dest_dir:
        os.makedirs(dest_dir, exist_ok=True)
    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(page)

def generate_pages_recursive(dir_path_content, template_path, dest_dir_path):
    for name in sorted(os.listdir(dir_path_content)):
        from_path = os.path.join(dir_path_content, name)
        if os.path.isdir(from_path):
            generate_pages_recursive(
                from_path, template_path, os.path.join(dest_dir_path, name)
            )
        elif name.endswith(".md"):
            dest_path = os.path.join(dest_dir_path, name[:-3] + ".html")
            generate_page(from_path, template_path, dest_path)
