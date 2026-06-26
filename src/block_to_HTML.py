from textnode import BlockType
from htmlnode import ParentNode
from textnode import TextNode
from textnode import TextType
from textnode import text_node_to_html_node
from textnode import text_to_textnodes
from textnode import block_to_block_type



def markdown_to_blocks(markdown):
    result = []
    splitted = markdown.split("\n\n")
    for split in splitted:
        block = split.strip()
        if block != "":
            result.append(block)
    return result

def markdown_to_html_node(markdown):
    blocks = markdown_to_blocks(markdown)
    children = []
    for block in blocks:
        specific_block = block_to_block_type(block)
        if specific_block is BlockType.HEADING:
            count = 0 
            for char in block:
                if char == "#":
                    count += 1
                else:
                    break
            sliced = block[count:].strip()
            child = text_to_children(sliced)
            heading_node = ParentNode(tag=f"h{count}", children=child)
            children.append(heading_node)

        elif specific_block is BlockType.CODE:
            html_nodes = []
            sliced = block[3:-3]
            text_code = TextNode(text=sliced.lstrip(), text_type=TextType.CODE, url=None)
            html_nodes.append(text_node_to_html_node(text_code))
            code_node = ParentNode(tag="pre", children=html_nodes, props=None)
            children.append(code_node)
        
        elif specific_block is BlockType.QUOTE:
            no_greater_than = []
            splitted = block.split("\n")
            for split in splitted:
                sliced = split[1:].lstrip()
                no_greater_than.append(sliced)
            joined = "\n".join(no_greater_than)
            child = text_to_children(joined)
            quote_node = ParentNode(tag="blockquote", children=child)
            children.append(quote_node)

        elif specific_block is BlockType.UNORDERED_LIST:
            li_items = []
            splitted = block.split("\n")
            for split in splitted:
                sliced = split[1:].lstrip()
                child = text_to_children(sliced)
                li_node = ParentNode(tag="li", children=child)
                li_items.append(li_node)
            ul_node = ParentNode(tag="ul", children=li_items)
            children.append(ul_node)
        
        elif specific_block is BlockType.ORDERED_LIST:
            li_items = []
            splitted = block.split("\n")
            for split in splitted:
                dot_index = split.index(".")
                sliced = split[dot_index + 2:].lstrip()
                child = text_to_children(sliced)
                li_node = ParentNode(tag="li", children=child)
                li_items.append(li_node)
            ol_node = ParentNode(tag="ol", children=li_items)
            children.append(ol_node)
        
        elif specific_block is BlockType.PARAGRAPH:
            child = text_to_children(block.replace("\n", " "))
            p_node = ParentNode(tag="p", children=child)
            children.append(p_node)
        
        else:
            raise Exception
        
    return ParentNode(tag="div", children=children)

def text_to_children(test):
    new_nodes = []
    text_nodes = text_to_textnodes(test)
    for text_node in text_nodes:
        new_nodes.append(text_node_to_html_node(text_node))
    return new_nodes