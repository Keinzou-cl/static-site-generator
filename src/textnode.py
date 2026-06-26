from enum import Enum
from htmlnode import LeafNode
from extract_links import extract_markdown_images
from extract_links import extract_markdown_links
import re

class TextType(Enum):
    TEXT = "text"
    BOLD = "bold"
    ITALIC = "italic"
    CODE = "code"
    LINK = "link"
    IMAGE = "image"

class BlockType(Enum):
    PARAGRAPH ="paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"

class TextNode:
    def __init__(self, text, text_type, url=None):
        self.text = text
        self.text_type = text_type
        self.url = url
    
    def __eq__(self, other):
        if self.text == other.text and self.text_type == other.text_type and self.url == other.url:
            return True
        return False
    
    def __repr__(self):
        return f"TextNode({self.text}, {self.text_type.value}, {self.url})"

def text_node_to_html_node(text_node: TextNode) -> LeafNode:
     if text_node.text_type is TextType.TEXT:
         return LeafNode(tag=None, value=text_node.text, props=None)
     elif text_node.text_type is TextType.BOLD:
         return LeafNode(tag="b", value=text_node.text, props=None)
     elif text_node.text_type is TextType.CODE:
        return LeafNode(tag="code", value=text_node.text, props=None)
     elif text_node.text_type is TextType.ITALIC:
        return LeafNode(tag="i", value=text_node.text, props=None)
     elif text_node.text_type is TextType.LINK:
        return LeafNode(tag="a", value=text_node.text, props={"href": text_node.url})
     elif text_node.text_type is TextType.IMAGE:
        return LeafNode(tag="img", value="", props={"src": text_node.url,
                                                         "alt": text_node.text})
     else: 
        raise Exception

def block_to_block_type(block):
    if re.match(r"^#{1,6} ", block):
        return BlockType.HEADING
    elif block.startswith("```") and block.endswith("```"):
        return BlockType.CODE
    elif all(char.startswith(">") for char in block.split("\n")):
        return BlockType.QUOTE
    elif all(char.startswith("- ") for char in block.split("\n")):
        return BlockType.UNORDERED_LIST
    elif all(char.startswith(f"{index}. ") for index, char in enumerate(block.split("\n"), 1)):
        return BlockType.ORDERED_LIST
    else:
        return BlockType.PARAGRAPH

def split_nodes_delimiter(old_nodes: list[TextNode], delimiter: str, text_type: TextType) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type is not TextType.TEXT:
            new_nodes.append(old_node)
        else:
            splitted = old_node.text.split(delimiter)
            for index, value in enumerate(splitted):
                if index % 2 == 0:
                    node = TextNode(text=value, text_type=TextType.TEXT, url=None)
                    new_nodes.append(node)
                else:
                    node = TextNode(text=value, text_type=text_type, url=None)
                    new_nodes.append(node)
    return new_nodes

def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type is not TextType.TEXT:
            new_nodes.append(old_node)
        else:
            images = extract_markdown_images(old_node.text)
            remaining_text = old_node.text
            for image in images:
                splitted = remaining_text.split(f"![{image[0]}]({image[1]})", 1)
                remaining_text = splitted[1]
                node1 = TextNode(splitted[0], TextType.TEXT)
                node2 = TextNode(text=image[0], text_type=TextType.IMAGE, url=image[1])
                if node1.text != "":       
                    new_nodes.append(node1)
                new_nodes.append(node2)
            if remaining_text != "":
                new_nodes.append(TextNode(remaining_text, TextType.TEXT))
    return new_nodes


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type is not TextType.TEXT:
            new_nodes.append(old_node)
        else:
            links = extract_markdown_links(old_node.text)
            remaining_text = old_node.text
            for link in links:
                splitted = remaining_text.split(f"[{link[0]}]({link[1]})", 1)
                remaining_text = splitted[1]
                node1 = TextNode(splitted[0], TextType.TEXT)
                node2 = TextNode(text=link[0], text_type=TextType.LINK, url=link[1])
                if node1.text != "":       
                    new_nodes.append(node1)
                new_nodes.append(node2)
            if remaining_text != "":
                new_nodes.append(TextNode(remaining_text, TextType.TEXT))
    return new_nodes

def text_to_textnodes(text):
    nodes = [(TextNode(text, TextType.TEXT))]
    nodes = (split_nodes_delimiter(nodes, delimiter="**", text_type=TextType.BOLD))
    nodes = (split_nodes_delimiter(nodes, delimiter="_", text_type=TextType.ITALIC))
    nodes = (split_nodes_delimiter(nodes, delimiter="`", text_type=TextType.CODE))
    nodes = (split_nodes_image(nodes))
    nodes = (split_nodes_link(nodes))
    return nodes