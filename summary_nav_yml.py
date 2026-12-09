#!/usr/bin/python3

import re
import os
from typing import Iterable
import yaml
from pathlib import Path

import ux

type Garthoks = list[str | Iterable[Garthoks]]

Yml_dict_type = dict[str, list[str | dict[str, str]]]

list()

type Yml = str | dict[str, Yml] | list[str | Yml]

type Yml_nav_type = list[str | dict[str, str] | dict[str, Yml_nav_type]]

# Type "dict[str, list[str]]" is not assignable to declared type "Yml_nav_type"

nav_filename = Path(".nav.yml")
summary_filename = Path("SUMMARY.md")
tag_output_file = Path("tags.xml")

# Prepare regexp
name_trim_pattern = re.compile(r"^(##?|\*) ")
re_lineparts = re.compile(r"(?P<indent> *?)\* \[(?P<title>.*)\]\((?P<filepath>.*.md)\)")

# Set flags
flag_tag_write = False
flag_include_star = True
flag_always_use_titles = True


def read_yml_frontmatter(mdfile: Path) -> Yml_dict_type:

    pattern = re.compile(r"^---\n(?P<frontmatter>[\S\s]*?)\n---")

    match = pattern.match(mdfile.read_text())

    if match and match.group("frontmatter"):
        yml: Yml_dict_type = yaml.safe_load(match.group("frontmatter"))
        return yml

    return {}


def tag_print(text: str, indent: int) -> None:
    global flag_tag_write
    global tag_output_file

    line = indent * " " + f"<{text}>"

    if flag_tag_write and tag_output_file:
        if indent == 0 and not text.startswith("/"):
            tag_output_file.unlink()
        with tag_output_file.open("a", encoding="utf-8") as file:
            file.write(line + "\n")


# def parse_recursive(
#     base_dir: Path,
#     yml_dict: Yml_dict_type,
#     lines: list[str],
#     current_line: int,
#     current_indent: int,
# ) -> tuple[Yml_dict_type, int, int]:

#     # --------------------------------------------------------------------------
#     # Title

#     # Preliminary current title
#     current_title = name_trim_pattern.sub("", lines[current_line].strip())

#     # Check if chapter
#     is_in_chapter = lines[current_line].strip().startswith("## ")

#     # If title has a path, use that instead
#     title_data = name_sub_pattern.match(current_title)

#     title_filename = (
#         Path(title_data.group("filename"))
#         if title_data and "filename" in title_data.groupdict()
#         else None
#     )

#     if title_data and title_filename:
#         current_title = (title_filename.parent / nav_filename).as_posix()

#     # If base title ("Table of contents"), just use ".nav.yml"
#     if current_indent == 0:
#         current_title = nav_filename

#     # --------------------------------------------------------------------------
#     # Prep

#     if isinstance(current_title, Path):
#         current_title = current_title.as_posix()

#     # Will contain all entries
#     yml_dict[current_title] = []
#     # Collects the parent folders of all entries; used to calculate chapter base
#     #  folders
#     paths: list[Path] = []

#     # Add a README.md entry at start of every sub-category
#     if title_filename:
#         if title_filename.name == "README.md":
#             yml_dict[current_title].append("README.md")

#     tag_print(current_title, current_indent)

#     current_line += 1

#     # --------------------------------------------------------------------------
#     # Loop through lines

#     while current_line < len(lines):
#         # Remove trailing \n
#         line = lines[current_line].rstrip()

#         # Skip line if empty
#         if len(line.strip()) == 0:
#             current_line += 1
#             continue

#         # Process line, extract usable data
#         line_trimmed = name_trim_pattern.sub("", line.strip())
#         line_indent = int(1 + (len(line) - len(line.strip())) / 2)

#         # ----------------------------------------------------------------------
#         # Handle recursion level & sectioning

#         # If line starts a new chapter (## or ***) and we're at above level 0
#         #  then end the current run
#         if (line.startswith("## ") or line.startswith("***")) and current_indent > 0:
#             tag_print("/" + current_title, current_indent)

#             # We're going to end the current run.
#             #  If we're in a chapter, fix its title by checking common
#             #  path of subnodes
#             if is_in_chapter:
#                 if len(paths) > 0:
#                     common_base_path = os.path.commonpath(paths)
#                     new_key = Path(common_base_path, nav_filename).as_posix()
#                     # Change the key of the current chapter's yml_dict
#                     yml_dict[new_key] = yml_dict.pop(current_title)
#                 else:
#                     # If there are no entries at all, then we'll just pretend this
#                     #  chapter didn't happen
#                     yml_dict.pop(current_title)

#             # Then return to previous level, but make it repeat this line
#             return (yml_dict, current_line - 1, current_indent - 1)

#         # If line starts a new chapter ("##") and we're at level 0
#         #  then recurse into a new run
#         #  and then add this chapter's directory to main node's list
#         elif line.startswith("## ") and current_indent == 0:

#             yml_dict, current_line, current_indent = parse_recursive(
#                 base_dir, yml_dict, lines, current_line, current_indent + 1
#             )

#             # When the run's ended, the last key added should match
#             #  this chapter, so combine the chapter's title with its path
#             #  e.g. Chapter Title : chapter-title
#             last_added_key = Path(list(yml_dict)[-1])
#             line_to_add = {line_trimmed: last_added_key.parent.as_posix()}

#             yml_dict[current_title].append(line_to_add)

#         # ------------------------------------------------------------------------------
#         # Handle common (non-chapter) lines

#         if line.lstrip().startswith("* "):

#             # If the line is more indented than the current run's level
#             #  recurse into a new run, including the previous line as the first

#             if line_indent > current_indent and current_indent > 0:
#                 yml_dict, current_line, current_indent = parse_recursive(
#                     base_dir, yml_dict, lines, current_line - 1, current_indent + 1
#                 )

#             # If the line is less indented than the current run's level
#             #  return back to previous level

#             elif line_indent < current_indent and current_indent > 0:
#                 tag_print("/" + current_title, current_indent)
#                 return (yml_dict, current_line - 1, current_indent - 1)

#             # Otherwise it should just be a normal line, with a filename
#             #  and a path that we can extract using regex

#             else:
#                 line_data = name_sub_pattern.match(line_trimmed)

#                 # If a filename can be extracted
#                 if line_data and line_data.group("filename"):
#                     entry_filename = (
#                         Path(line_data.group("filename"))
#                         if line_data.group("filename")
#                         else Path("")
#                     )
#                     entry_title = str(line_data.group("title")).replace("\\", "")

#                     # Mainly to calculate common folder parent; the chapter folder
#                     if is_in_chapter:
#                         paths.append(entry_filename.parent)


#                     if ":" in entry_title:
#                         entry_title = '"' + entry_title + '"'

#                     line_to_add = ""

#                     # Read the frontmatter and see if hiding should be done
#                     fullpath = base_dir / entry_filename
#                     if fullpath.exists():
#                         frontmatter: Yml_dict_type = read_yml_frontmatter(fullpath)
#                         if (
#                             len(frontmatter) > 0
#                             and "hide" in frontmatter
#                             and "navigation" in frontmatter["hide"]
#                         ):
#                             current_line += 1
#                             continue

#                     # For subsections, don't add the readme, add the last
#                     #  section of the path instead, with the title
#                     #    Chapter
#                     #    ⌞ Subsection (Uses README entry, should be entered as just the directory)
#                     #      ⌞ Page
#                     if (
#                         entry_filename.name == "README.md"
#                         and entry_filename.parents
#                         and current_indent > 0
#                     ):
#                         line_to_add = {entry_title: entry_filename.parent.name}

#                     elif (
#                         flag_always_use_titles
#                     ):  # TODO: Check what was the point of this
#                         line_to_add = {entry_title: entry_filename.as_posix()}
#                     else:
#                         # Default - just use the file name
#                         line_to_add = entry_filename.name

#                     tag_print(str(line_to_add) + "/", current_indent + 1)

#                     yml_dict[current_title].append(line_to_add)

#                 # If it can't, something is seriously wrong but just add
#                 #  the trimmed line
#                 else:
#                     # Should never happen
#                     yml_dict[current_title].append(line_trimmed)

#         current_line += 1

#     # ------------------------------------------------------------------------------
#     # Final cleanup after last line

#     # If we're in a chapter, close it properly pls
#     if current_indent > 0:
#         common_base_path = os.path.commonpath(paths)
#         new_key = Path(common_base_path, nav_filename).as_posix()
#         yml_dict[new_key] = yml_dict.pop(current_title)

#     tag_print("/" + current_title, current_indent)
#     return (yml_dict, current_line, current_indent - 1)


def parse_recursive(
    base_dir: Path,
    lines: list[str],
    current_line: int = 0,
    current_indent: int = 0,
) -> tuple[Yml, int]:  # yml_nav, current_line

    # Local yml structure
    yml_nav: Yml = []

    while current_line < len(lines):
        line = lines[current_line]

        lineparts = re_lineparts.match(line)

        # Check for *
        if lineparts:
            item_indent = lineparts.group("indent")
            item_title = lineparts.group("title")
            item_filepath = lineparts.group("filepath")

            # TODO: Check for hiding
            # TODO: Check for subgroups

            yml_nav.append(item_filepath)
        elif line.startswith("## "):
            # If there's a chapter start and we're already in an indent, exit
            #  so we can run the new chapter separately
            if current_indent > 0:
                return (yml_nav, current_line - 1)
            else:
                chapter_title = line[3:]
                chapter_yml, current_line = parse_recursive(
                    base_dir, lines, current_line + 1, current_indent + 1
                )
                yml_nav.append({chapter_title: chapter_yml})

        current_line += 1

    # Base functionality
    # - Go through all lines
    # - Identify those starting with *
    #   - Get title & filepath
    #   - Insert filepath into yml

    # Chapters
    # - If a line starts with ##
    #   - And we're already in a ## (1+ indentation depth)
    #     - return, and do this line again
    #       + EXIT CHAPTER
    #   - otherwise...
    #     - don't get title & filepath
    #     - Instead, just get the line as the title
    #     - Also, instead of the filepath, use recursion to get the following *'s
    #       + ENTER CHAPTER
    #     - And add those together with the title

    # Subfolders (nested)
    # - Peek the next line, if it exists, and check it's indentation
    # - If it's HIGHER, then enter recursion with current_indent + 1
    #   - When exiting recursion, add title + this one's filepath & the parse-result
    #     + ENTER
    # - If it's LOWER, then exit recursion
    #     + returning the local yml_nav

    return (yml_nav, current_line)


def make_nav_yml(base_dir: Path) -> Yml:
    summary_full_filename = base_dir / summary_filename

    if not summary_full_filename.is_file():
        ux.print("... SUMMARY.md not found")
        return []

    lines = summary_full_filename.read_text(encoding="utf-8").splitlines()

    # yml_dict = parse_recursive(base_dir, yml_dict, lines, 0, 0)[0]
    result = parse_recursive(base_dir, lines)

    return result[0]


def save_to_file(base_dir: Path, yml_nav_structure: Yml) -> None:
    full_nav_filename = base_dir / nav_filename
    yml_structure: Yml = {"ignore": ["SUMMARY.md"]}

    yml_structure["nav"] = yml_nav_structure

    yml_str = yaml.safe_dump(yml_structure)
    yml_str = yml_str.replace("'*'", '"*"')

    try:
        with full_nav_filename.open("w", encoding="utf-8") as file:
            file.write(yml_str)
        ux.print(f" Created {full_nav_filename}")
    except:
        ux.print(f" Failed to create {full_nav_filename}")


def create_files(base_dir: Path, yml_dict: Yml_dict_type) -> None:
    # Go through all .nav.yml files that should be created,
    # create them one by one
    for filename, nav_content in yml_dict.items():
        full_filename = base_dir / filename
        yml_structure: Yml_dict_type = {"ignore": []}

        if full_filename.parent == base_dir:
            yml_structure["ignore"].append("SUMMARY.md")

        yml_structure["nav"] = nav_content

        if flag_include_star:  # TODO: Consider removing wildcards altogether
            yml_structure["nav"].append("*")

        # Serialize dictionary to yml format, and fix all 's to "s
        yml_str = yaml.safe_dump(yml_structure)
        yml_str = yml_str.replace("'*'", '"*"')

        try:
            with full_filename.open("w", encoding="utf-8") as file:
                file.write(yml_str)
            ux.print(f" Created {full_filename}")
        except:
            ux.print(f" Failed to create {full_filename}")


def generate_nav_ymls(
    base_dir: Path, include_star: bool = False, always_use_titles: bool = False
):
    global flag_include_star
    global flag_always_use_titles

    flag_include_star = include_star
    flag_always_use_titles = always_use_titles

    yml_nav_structure = make_nav_yml(base_dir)
    save_to_file(base_dir, yml_nav_structure)

    # create_files(base_dir, yml_dict)
    ux.print(f"... {len(yml_nav_structure)} nav yml files created")
