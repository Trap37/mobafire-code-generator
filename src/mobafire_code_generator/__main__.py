from mobafire_code_generator.containers import Column, Columns
from mobafire_code_generator.primatives import Icon, Text

icon = Icon('ashe', size=24)
print(icon)
text = Text('Hello, World!', color='red', size=16, bold=True)
print(text)
column = Column(width=200, center=True)
print(column)
with Columns() as section:
    with Column(width=100) as col1:
        Icon('ashe', size=24)
        Text('Column 1', color='blue', size=14)
print(section.render())
