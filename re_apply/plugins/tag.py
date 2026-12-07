from .._remodule import *

# Make sure tags are properly escaped
# --------- replace ---------
# \<h1>Heading\</h1>
# ---------- with -----------
# &lt;h1&gt;Heading&lt;/h1&gt;

class Plugin (ReModule):
    name = 'tag'
    pattern = [re.compile(r'\\<(?P<tagname>.*?)>')]
        
    def handler(self, match:re.Match[str]) -> str:
        tag_name = str(match.group('tagname'))
        
        return f'&lt;{tag_name}&gt;'