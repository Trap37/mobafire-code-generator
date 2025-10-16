from abc import ABC, abstractmethod
from enum import StrEnum
from typing import TYPE_CHECKING, Self
import typing

INDENT_SIZE = 2


class _ContextStack:
    """Manages nested context for automatic parent-child attachment."""

    stack: list['ContainerElement'] = []

    @classmethod
    def push(cls, element: 'ContainerElement'):
        cls.stack.append(element)

    @classmethod
    def pop(cls) -> 'ContainerElement | None':
        return cls.stack.pop() if cls.stack else None

    @classmethod
    def current(cls) -> 'ContainerElement | None':
        return cls.stack[-1] if cls.stack else None


class ElementAttribute:
    class _AttributeType:
        def __set_name__(self, owner, name) -> None:
            self.public_name = name
            self.private_name = f'_{name}'

        def __set__(self, instance, value) -> None:
            setattr(instance, self.private_name, value)

        def __get__(self, instance, owner) -> str:
            return getattr(instance, self.private_name)

    class Size(_AttributeType): ...

    class Color(_AttributeType): ...


class ElementTag:
    class _TagType:
        def __init__(self, content):
            self.content = content

    class Bold(_TagType): ...


class BCElement(ABC):
    """Base for all elements in the code generator.

    Automatically manages parent-child relationships via a context stack.

    The `_render` method must be implemented by subclasses to define specific rendering logic.
    """

    parent: 'ContainerElement | None'

    def __init__(self):
        self.parent = None
        if (parent := _ContextStack.current()) is not None:
            parent._attach(self)

    @staticmethod
    def wrap_tag(
        tag: str,
        content: str,
        *,
        inline: bool = False,
        needs_closed: bool = True,
    ) -> str:
        """Wrap content in a tag with optional attributes."""

        if tag.find('=') != -1:
            end_tag = f'[/{tag.split("=")[0]}]'
            end_tag = f'[{end_tag[1:-1]}]'
        else:
            end_tag = f'[/{tag[1:-1]}]'

        if not inline:
            tag = f'\n{tag}'
            content = f'{content}\n'
        if not needs_closed:
            end_tag = ''

        return f'{tag}{content}{end_tag}'

    @abstractmethod
    def _render(self, content: str | None = None) -> str: ...

    # NOTE: Defined in PrimitiveElement and ContainerElement classes
    # @abstractmethod
    # def render(self, *, indent_level: int = 0) -> str: ...

    @typing.final
    def render(self, *, indent_level=0):
        indentation = ' ' * INDENT_SIZE * indent_level

        content = ''
        if hasattr(self, '_render_children'):
            content = self._render_children(indent_level=indent_level + 1)
        content = self._render(
            content
        )  #  + '\n' + content if content else self._render()

        return f'{indentation}{content}'

    def __str__(self):
        return self.render()

    # TODO: Add __repr__ method for better debugging output?
    # def __repr__(self):
    #     cls = self.__class__.__name__
    #     return f"<{cls} parent={self.parent.__class__.__name__ if self.parent else None}>"


class PrimitiveElement(BCElement):
    """Base for all primitive elements in the code generator.

    A primitive element is an element that does not have children.
    """

    parent: 'ContainerElement'

    # XXX: I fucked this up, need to fix.
    # @typing.final
    # def render(self, *, indent_level: int = 0) -> str:
    #     """Render the element as a string."""
    #     indentation = ' ' * INDENT_SIZE * indent_level
    #     content = self._render('')
    #     return f'{indentation}{content}'


class ContainerElement(BCElement):
    """Base for all container elements in the code generator.

    A container element is an element that can have children.
    """

    parent: 'ContainerElement | None'
    children: list['BCElement | str']

    def __init__(self):
        # Initialize own state *before* possible attachment
        self.children = []
        super().__init__()

    def _attach(self, child: 'BCElement | str') -> Self:
        """Attach a child element."""
        self.children.append(child)
        if isinstance(child, BCElement):
            child.parent = self
        return self

    def __enter__(self) -> Self:
        _ContextStack.push(self)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        _ContextStack.pop()

    def _render_children(self, indent_level: int = 0) -> str:
        """Render all child elements."""
        rendered = []
        for child in self.children:
            if isinstance(child, BCElement):
                rendered.append(child.render(indent_level=indent_level))
            else:
                indentation = ' ' * INDENT_SIZE * indent_level
                rendered.append(f'{indentation}{child}')
        return '\n'.join(rendered)

    # @typing.final
    # def render(self, *, indent_level=0):
    #     indentation = ' ' * INDENT_SIZE * indent_level

    #     content = self._render_children(indent_level=indent_level + 1)
    #     content = self._render(
    #         content
    #     )  #  + '\n' + content if content else self._render()

    #     return f'{indentation}{content}'

    # XXX: Idk if this works
    # @typing.final
    # def render(self, *, indent_level: int = 0) -> str:
    #     """Render the container and its children."""
    # indentation = ' ' * INDENT_SIZE * indent_level
    # content = self._render(indent_level=indent_level)
    # children_content = self._render_children(
    #     indent=INDENT_SIZE * (indent_level + 1)
    # )
    # if children_content:
    #     return f'{indentation}{content}\n{children_content}\n{indentation}</{self.__class__.__name__.lower()}>'
    # else:
    #     return f'{indentation}{content}</{self.__class__.__name__.lower()}>'
