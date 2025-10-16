# TODO:: Rename inner to content
from cgitb import text
from enum import StrEnum
from mobafire_code_generator.core import PrimitiveElement


class Icon(PrimitiveElement):
    def __init__(self, icon: str, *, size: int | None = None):
        super().__init__()
        self.icon = icon
        self.size = size

    def _render(self, content: str | None = None) -> str:
        return f'[icon={self.icon} size={self.size}]'


class Text(PrimitiveElement):
    def __init__(
        self,
        *text: str,
        color: str | None = None,
        size: int | None = None,
        bold: bool | None = None,
    ):
        super().__init__()
        self.text = ''.join(text)
        self.color = color
        self.size = size
        self.bold = bold

    def _render(self, content: str | None = None) -> str:
        content = self.text

        # TODO: size and color can't currently use wrap_tag
        if self.bold:
            content = self.wrap_tag('[b]', content, inline=True)
        if self.size:
            content = self.wrap_tag(f'[size={self.size}]', content, inline=True)
        if self.color:
            content = self.wrap_tag(f'[color={self.color}]', content, inline=True)

        return content

    class DatabaseLink(StrEnum):
        ASHE = '[[ashe]]'

        # TODO: Does this work as intended?
        def __str__(self) -> str:
            return self.value
