from textnode import TextNode
from textnode import TextType
from block_to_HTML import markdown_to_html_node
import os
import shutil
import pathlib
import sys

basepath = sys.argv[1] if len(sys.argv) > 1 else "/"


def copy_static(src, dst):
    if not os.path.exists(dst):
        os.mkdir(dst)

    contents = os.listdir(src)
    for content in contents:
        src_path = os.path.join(src, content)
        dst_path = os.path.join(dst, content)
        
        if os.path.isfile(src_path):
            print(f"Copying file: {src_path} → {dst_path}")
            shutil.copy(src_path, dst_path)
        else:
            print(f"Creating directory: {dst_path}")
            os.mkdir(dst_path)
            copy_static(src_path, dst_path)

def extract_title(markdown):
    splitted = markdown.split("\n")
    for split in splitted:
        if split.startswith("# "):
            return split[2:].strip()
    raise Exception("not an h1 header")

def generate_page(from_path, template_path, dest_path, basepath):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path , "r") as file:
        markdown_file = file.read()
    with open(template_path, "r") as file:
        template_file = file.read()
    converted_to_html_node = markdown_to_html_node(markdown_file)
    to_html = converted_to_html_node.to_html()
    title = extract_title(markdown_file)
    replaced_title = template_file.replace('{{ Title }}', title)
    replaced_content = replaced_title.replace('{{ Content }}', to_html)
    replaced_href = replaced_content.replace('href="/', f'href="{basepath}')
    replaced_src = replaced_href.replace('src="/', f'src="{basepath}')
    new_content = replaced_src
    directory = os.path.dirname(dest_path)
    if directory != "":
        os.makedirs(directory, exist_ok=True)
    with open(dest_path, "w") as file:
        file.write(new_content)

def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
    contents = os.listdir(dir_path_content)
    for content in contents:
        dir_content = os.path.join(dir_path_content, content)
        dest_path = os.path.join(dest_dir_path, content)

        if os.path.isfile(dir_content):
            dest_path = os.path.join(dest_dir_path, pathlib.Path(content).stem + ".html")
            generate_page(dir_content, template_path, dest_path,basepath)
        else:
            print(f"Creating directory: {dest_path}")
            os.makedirs(dest_path, exist_ok=True) 
            generate_pages_recursive(dir_content, template_path, dest_path, basepath)

def main():
    if os.path.exists("docs"):
        shutil.rmtree("docs")

    
    copy_static("static", "docs")
    generate_pages_recursive("content", "template.html", "docs", "/static-site-generator/")
    

main()
