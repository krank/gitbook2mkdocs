from textwrap import indent, dedent
from .._remodule import *

# replace gitbook code blocks to mkdocs-compatible format. e.g.
# --------- replace ---------
# {% code title="filename.cs" lineNumbers="true" expandable="true"%}
# ``` csharp
#  some code
# ```
# {% endcode %}
# ---------- with -----------
# ``` csharp title="filename.cs" linenums="1"
# some code
# ```


class Plugin(ReModule):
    name = "code"
    pattern = [
        re.compile(
            r"{% code (?P<params>.*?) %}\n```(?P<language>.*?)?\n(?P<code>.*|[\s\S]+?)```\n{% endcode %}"
        )
    ]

    re_param = re.compile(r"(?P<param_name>\S*?)=\"(?P<param_value>.*?)\"")

    def handler(self, match: re.Match[str]) -> str:
        codeblock_language = match.group("language") if match.group("language") else ""
        codeblock_code = match.group("code")
        codeblock_title = ""

        codeblock_headers = [codeblock_language]

        # TODO: Check if the following exists and how they work in gitbook:
        #  starting at line x:: Nope
        #  highlighting lines:: Makes everything shit (using html tags)

        codeblock_parameters = str(match.group("params"))
        expandable = False
        for match in self.re_param.findall(codeblock_parameters):
            match match[0].lower():
                case "title":
                    codeblock_title = match[1]
                    codeblock_headers.append(f'title="{match[1]}"')
                case "linenumbers":
                    if match[1].lower() == "true":
                        codeblock_headers.append('linenums="1"')
                case "expandable":
                    if match[1].lower() == "true":
                        expandable = True
                case _:
                    pass

        codeblock_string = f"``` {' '.join(codeblock_headers)}\n{codeblock_code}```"

                # f'??? "{codeblock_title}"\n{indent(codeblock_string, "    ")}'
        if expandable:
            codeblock_string = (
                f'??? "{codeblock_title}"\n{indent(codeblock_string, "    ")}'
            )

        return codeblock_string
