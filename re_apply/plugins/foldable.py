from .._remodule import *
from textwrap import indent

# remove unnecessary <mark> tags around inline `code`
# --------- replace ---------
#   Type <mark style="color:orange;">`print()`</mark> to print
# ---------- with -----------
#   Type `print()` to print


class Plugin (ReModule):
    name = 'foldable'
    pattern = [re.compile(r'<details>\n\n<summary>(?P<title>.*?)<\/summary>\n\n(?P<content>[\s\S]*?)\n\n</details>')]

    def handler(self, match: re.Match[str]) -> str:
        foldable_title = match.group("title")
        foldable_content = indent(str(match.group("content")), '    ')

        return f"??? \"{foldable_title}\"\n{foldable_content}"

        # return f"!!! {hint_style}\n{hint_content}"