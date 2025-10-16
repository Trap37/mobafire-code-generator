from mobafire_code_generator.core import ContainerElement


class Column(ContainerElement):
    """A column container element."""

    def __init__(self, width: int | None = None, center: bool = False):
        super().__init__()
        self.width = width
        self.center = center

    def _render(self, content: str | None = None) -> str:
        content = content or ''

        if self.center:
            content = self.wrap_tag('[center]', content, inline=True)

        width_part = f' width={self.width}' if self.width else ''
        content = self.wrap_tag(
            f'[nextcol{width_part}]', content, needs_closed=False
        )  # if self.center inline=True else False
        return content


class Columns(ContainerElement):
    """A columns container element."""

    def _render(self, content: str | None = None) -> str:
        content = content or ''
        content = self.wrap_tag('[columns]', content)
        return content
