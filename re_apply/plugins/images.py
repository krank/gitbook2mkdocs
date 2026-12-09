from pathlib import Path
from assetman import Assets
from .._remodule import *

# TODO Fix this comment
# replace gitbook code blocks to mkdocs-compatible format. e.g.
# --------- replace ---------
# {% code title="filename.cs" lineNumbers="true" %}
# ``` csharp
#  some code
# ```
# {% endcode %}
# ---------- with -----------
# ``` csharp title="filename.cs" linenums="1"
# some code
# ```


class Plugin (ReModule):
    name = 'code'

    # Order is important here!
    pattern = [
        # Markdown images ![]()
        re.compile(r'\!\[(?P<alt>.*)\]\((?P<filename>[^<].*[^>])\)'),
        re.compile(r'\!\[(?P<alt>.*)\]\(<(?P<filename>.*)>\)'),
        
        # figures <figure><img><figcaption></figcaption></figure>
        re.compile(
            r'<figure>\s*?<img src=\"(?:<?)(?P<filename>.*?)(?:>?)\" alt=\"(?P<alt>.*?)\">\s*?(?:<figcaption>(?P<caption>[\S\s]*?)</figcaption>)?\s*?</figure>'),
        
        # pure img-tags
        re.compile(
            r'<img src=\"(?P<filename>.*?)\" alt=\"(?P<alt>.*?)\".*?>'),
    ]

    def handler(self, match: re.Match[str]) -> str:
        img_filename = Path(
            str(match.group("filename"))
        )

        img_alt = match.group("alt")
        img_caption = match.group(
            "caption") if "caption" in match.groupdict() else ""

        # Get or set filename from/in Assets dictionary
        img_new_filename = Assets.add_asset_file(img_filename, True)

        # TODO: Take a good look at the folder here. Are we sure it's correct?
        return f'![{img_alt}]({img_new_filename.as_posix()})\n' \
            + (f'/// caption\n{img_caption}\n///\n' if img_caption != "" else '')
