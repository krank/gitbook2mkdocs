#!/usr/bin/python3

import re
import yaml
from pathlib import Path
import ux

type Yml = str | dict[str, Yml] | list[str | Yml]

nav_filename = Path(".nav.yml")
summary_filename = Path("SUMMARY.md")
tag_output_file = Path("tags.xml")

# Prepare regexp
re_lineparts = re.compile(r"(?: *?)\* \[(?P<title>.*)\]\((?P<filepath>.*.md)\)")

def read_yml_frontmatter(mdfile: Path) -> dict[str, Yml]:

    pattern = re.compile(r"^---\n(?P<frontmatter>[\S\s]*?)\n---")

    match = pattern.match(mdfile.read_text())

    if match and match.group("frontmatter"):
        yml: dict[str, Yml] = yaml.safe_load(match.group("frontmatter"))
        return yml

    return {}

def parse_recursive(
    base_dir: Path,
    lines: list[str],
    current_line: int = 0,
    current_indent: int = 0,
) -> tuple[list[Yml], int]:  # yml_nav_structure, current_line

    # Local yml structure
    yml_nav_structure: Yml = []

    while current_line < len(lines):
        line = lines[current_line]
        lineparts = re_lineparts.match(line)

        # Check for * (items)
        if lineparts:
            item_title = lineparts.group("title").replace("\\", "")
            item_filepath = lineparts.group("filepath")

            # Check for hiding
            hide = False
            item_full_filepath = base_dir / item_filepath
            if item_full_filepath.exists():
                frontmatter = read_yml_frontmatter(item_full_filepath)
                if "hide" in frontmatter and "navigation" in frontmatter["hide"]:
                    hide = True


            # By default, just add the filepath
            entry: Yml = item_filepath

            # Lookahead for subgroups, if this is not the last line
            if current_line < len(lines) - 1:
                next_line = lines[current_line + 1]
                next_item_indent = (len(next_line) - len(next_line.lstrip())) / 2

                # Add 1 if we're in a chapter
                if current_indent > 0: next_item_indent += 1

                # This is the 'header' of a subgroup if the next item is more indented
                if next_item_indent > current_indent:
                    # Get the subgroup's items recursively
                    subgroup_yml, current_line = parse_recursive(
                        base_dir, lines, current_line + 1, current_indent + 1
                    )
                    # Insert the subgroup's main item, then set the whole shebang to be added
                    subgroup_yml.insert(0, item_filepath)
                    entry = {item_title: subgroup_yml}

                # This is the last item of a subgroup if the next item is less indented
                elif next_item_indent < current_indent:
                    if not hide: yml_nav_structure.append(entry)
                    return (yml_nav_structure, current_line)

            if not hide: yml_nav_structure.append(entry)

        elif line.startswith("## ") or line == "***":
            # If there's a chapter start or a *** divider, and we're already in an indent, exit
            #  so we can run the new chapter separately
            if current_indent > 0:
                return (yml_nav_structure, current_line - 1)

            # If the ## didn't make us exit, then use it to start a new chapter
            elif line.startswith("## "):
                chapter_title = line[3:]
                chapter_yml, current_line = parse_recursive(
                    base_dir, lines, current_line + 1, current_indent + 1
                )
                yml_nav_structure.append({chapter_title: chapter_yml})

        current_line += 1

    return (yml_nav_structure, current_line)


def get_nav_yml(base_dir: Path) -> Yml:
    summary_full_filename = base_dir / summary_filename

    if not summary_full_filename.is_file():
        ux.print("... SUMMARY.md not found")
        return []

    lines = summary_full_filename.read_text(encoding="utf-8").splitlines()

    # Parse and get a tuple where the first item is the yml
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

def generate_nav_ymls(
    base_dir: Path, include_star: bool = False, always_use_titles: bool = False
):
    global flag_include_star
    global flag_always_use_titles

    flag_include_star = include_star
    flag_always_use_titles = always_use_titles

    yml_nav_structure = get_nav_yml(base_dir)
    save_to_file(base_dir, yml_nav_structure)

    ux.print(f"... {len(yml_nav_structure)} nav yml files created")
