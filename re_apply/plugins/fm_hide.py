from .._remodule import *
from textwrap import indent, dedent


class Plugin(ReModule):
    name = "fm_hide"
    pattern = [re.compile(r"hidden:[ ?](?P<value>true|false)")]

    def handler(self, match: re.Match[str]) -> str:
        value = match.group("value")
        if value == "true":
            options = "  - navigation"
            return "hide:" + indent(
                dedent(f"""
                  - navigation
                  - toc
                  - path
                  - footer
                  - feedback
                  - page"""),
                " ",
            )

        return ""
