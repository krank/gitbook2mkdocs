from pathlib import Path
from assetman import Assets
from .._remodule import *

# replace gitbook file embeds to mkdocs-compatible format. e.g.
# --------- replace ---------
# {% file src="https://example.com/example.pdf" %}
# {% file src="https://example.com/example2.pdf" %}
#   Caption
# {% endfile %}
# ---------- with -----------
# !!! file
#   [](https://example.com/example.pdf)
# # !!! file
#   [Caption](https://example.com/example 2.pdf)


class Plugin(ReModule):
    name = "file"
    pattern = [
        re.compile(
            r"{% file src=\"(?P<filename>.*)\" %}(?:\n(?P<caption>.*?)\n{% endfile %})?"
        )
    ]

    extensions_dict: dict[str, str] = {
        ".pdf": "pdf",
        ".xls": "excel",
        ".xlsx": "excel",
        ".doc": "word",
        ".docx": "word",
        ".ppt": "powerpoint",
        ".pptx": "powerpoint",
        ".odf": "odf",
        ".csv": "csv",
        ".mp3": "mp3",
        ".gif": "gif",
        ".png": "png",
        ".jpg": "jpg",
        ".jpeg": "jpg",
        ".zip": "zip",
    }

    def handler(self, match: re.Match[str]) -> str:
        file = Path(match.group("filename"))
        file_caption = match.group("caption") if "caption" in match.groupdict() else ""

        Assets.add_asset_file(file, False)
        
        icon = f"fontawesome-regular-file"
        if file.suffix in self.extensions_dict:
            icon = icon + "-" + self.extensions_dict[file.suffix]
            
        
        # TODO: It would be very nice indeed to have some file icon support up in here

        return (
            "!!! file"
            + f"\n    ## :{icon}: [{file.name}]({file})"
            + (
                f"\n\n    **Description:** {file_caption}"
                if file_caption != None
                else ""
            )
        )
