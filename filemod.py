import re
from pathlib import Path
from textwrap import indent
import uuid

import ux

import re_apply

# Local globals
code_block_dict: dict[str, str] = {}


# region Declare regexp patterns & result handlers #############################
################################################################################


gb_codeblock_pattern = re.compile(r"(?P<indent> *?)```(?P<content>[\S\s]*?)```")


def code_block_to_uuid(match: re.Match[str]) -> str:
    block_content = str(match.group("content"))
    block_indent = str(match.group("indent"))
    block_uuid = str(uuid.uuid4())
    code_block_dict[block_uuid] = block_content

    return f"{block_indent}```{block_uuid}```"


def code_uuid_to_block(match: re.Match[str]) -> str:
    block_uuid = str(match.group("content"))
    block_indent = str(match.group("indent"))
    if block_uuid in code_block_dict:
        block_content = code_block_dict[block_uuid]
    else:
        block_content = block_uuid

    # Take the opportunity to match indent of all lines
    return f"{block_indent}```{block_content}```"


# endregion ####################################################################
# ===============================================================================

# ##############################################################################

# Now I really wish I'd documented this better. Why are these here? Especially the div one?
gb_removals = re.compile(r"{% tabs %}|{% endtabs %}|{% endembed %}")
# gb_removals = re.compile(r"{% tabs %}|{% endtabs %}|{% endembed %}|<\/?div>")


def make_replacements_in_file(
    file_contents: str, asset_source_dir: Path, asset_target_dir: Path
) -> str:

    # Front matter
    fm_pattern = re.compile(r"(?<=^---\n)(?P<frontmatter>[\s\S]*?)(?=\n---)")
    file_contents = fm_pattern.sub(lambda match: re_apply.apply(match.group("frontmatter"), inc=["fm_hide"]), file_contents)

    # TODO: Does this even do anything?
    # Images, figures and files
    file_contents = file_contents.replace(
        asset_source_dir.as_posix(), asset_target_dir.as_posix()
    )

    # Symbol replacements
    file_contents = file_contents.replace("&#x20;", " ")

    # Reset dict of uuids and code block contents
    global code_block_dict
    code_block_dict = {}

    # Fix code blocks
    file_contents = re_apply.apply(file_contents, inc=["code"])

    # Replace all code blocks' contents with uuids
    file_contents = gb_codeblock_pattern.sub(code_block_to_uuid, file_contents)

    # Apply a bunch of replacements (code, tags, etc)
    file_contents = re_apply.apply(file_contents, exc=["code", "fm_hide"])

    # Replace uuids within code blocks with their contents
    file_contents = gb_codeblock_pattern.sub(code_uuid_to_block, file_contents)

    # Stuff to remove
    file_contents = gb_removals.sub("", file_contents)

    # https://www.markdownguide.org/basic-syntax/#line-break-best-practices
    file_contents = file_contents.replace("\\\n", "  \n")

    return file_contents


def modify_files(
    docs_target_dir: Path, asset_source_dir: Path, asset_target_dir: Path
):

    ux.print(f"\nStarting to modify md-pages in {docs_target_dir} ...")

    f_count = 0

    for md_file in docs_target_dir.glob("**/*.md"):
        # Skip summary file
        if md_file.name == "SUMMARY.md":
            continue
        ux.print(f" parsing: {md_file}")
        re_apply.set_local("link", "file", md_file)

        file_contents = md_file.read_text(encoding="utf-8")

        file_contents = make_replacements_in_file(file_contents, asset_source_dir, asset_target_dir)

        md_file.write_text(file_contents, encoding="utf-8")
        f_count += 1

    ux.print(f"... done modifying md-pages tree ({f_count} pages)")
