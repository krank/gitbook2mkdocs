from .._remodule import *
from textwrap import indent
from assetman import Assets
from pathlib import Path

class Plugin(ReModule):
    name = "cards"
    pattern = [
        re.compile(
            r"(?<!\\)<table data-view=\"cards\">(?P<cards_contents>[\s\S]*?)</table>"
        )
    ]
    th_pattern = re.compile(
        r"(?<!\\)<th(?: (?<= )(?P<attributes>[\S\s]+?))?>(?P<text>.*?)</th>"
    )
    tr_pattern = re.compile(r"(?<!\\)<tr>(?P<row_contents>[\s\S]*?)</tr>")
    td_pattern = re.compile(
        r"(?<!\\)<td(?: (?<= )(?P<attributes>[\S\s]+?))?>(?P<content>.*?)</td>"
    )
    a_pattern = re.compile(r"(?<!\\)(?<=href=\")(?P<href>.*?)(?=\")")

    def handler(self, match: re.Match[str]) -> str:
        card_contents = str(match.group("cards_contents"))

        header_matches: list[tuple[str]] = self.th_pattern.findall(card_contents)
        row_matches: list[str] = self.tr_pattern.findall(card_contents)

        col_image = -1
        col_link = -1

        content_lines: list[str] = []

        # Something's gone wrong, abort!
        if len(header_matches) == 0:
            return match.string

        # Check for headers marked for image/cover or link use
        for index, header in enumerate(header_matches):
            if "data-card-cover" in header[0]:
                col_image = index
            if "data-card-target" in header[0]:
                col_link = index

        # Go through all rows
        for row in row_matches:
            row_string = self.row_handler(row, len(header_matches), col_image, col_link);
            if row_string is None: continue

            content_lines.append(row_string)

        return f'<div class="grid cards" markdown>\n\n{"\n\n".join(content_lines)}\n\n</div>'

    def row_handler(
        self, row: str, num_headers: int, col_image: int, col_link: int
    ) -> str | None:
        
        entry_lines: list[str] = []
        cell_matches: list[str] = self.td_pattern.findall(row)

        if len(cell_matches) == 0 or len(cell_matches) != num_headers:
            return None

        image_url = Path()
        link_url = Path()
        
        for index, cell in enumerate(cell_matches):
            if index == col_image:
                # Find the image url; for some reason it's a link
                image_url = self.a_pattern.findall(cell_matches[col_image][1])[0]
                # Add to asset library, get an asset-compatible name
                image_url = Assets.add_asset_file(Path(image_url), True)
            elif index == col_link:
                link_url = self.a_pattern.findall(cell_matches[col_link][1])[0]
            else:
                entry_lines.append(cell[1])

        if col_image >= 0:
            entry_lines.insert(0, f"![{image_url.as_posix()}]({image_url.as_posix()})")
        if col_link >= 0:
            entry_lines.append("---")
            entry_lines.append(f"[:octicons-arrow-right-24:]({link_url}){{ .md-button .md-button--primary }}")

        return (
            indent(entry_lines[0], "-   ")
            + "\n\n"
            + indent("\n\n".join(entry_lines[1:]), "    ")
        )
