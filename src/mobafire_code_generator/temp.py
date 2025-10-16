from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Self, Optional, Union

INDENT_SIZE = 2


class _ContextStack:
    """Manages nested context for automatic parent-child attachment."""

    stack: list['ContainerElement'] = []

    @classmethod
    def push(cls, element: 'ContainerElement'):
        cls.stack.append(element)

    @classmethod
    def pop(cls) -> Optional['ContainerElement']:
        # ✅ Yes — keep this safety check.
        if cls.stack:
            return cls.stack.pop()
        return None

    @classmethod
    def current(cls) -> Optional['ContainerElement']:
        return cls.stack[-1] if cls.stack else None


class BCElement(ABC):
    """Base for all elements in the code generator.

    Automatically manages parent-child relationships via a context stack.
    """

    parent: Optional['ContainerElement']

    def __init__(self):
        self.parent = None
        parent = _ContextStack.current()
        if parent is not None:
            parent._attach(self)

    @abstractmethod
    def _render(self, *, indent_level: int) -> str:
        """Must be implemented by subclasses."""
        raise NotImplementedError

    def render(self, indent_level: int = 0) -> str:
        """Render the element as a string."""
        indentation = ' ' * INDENT_SIZE * indent_level
        content = self._render(indent_level=indent_level)
        return f'{indentation}{content}'

    def __str__(self):
        return self.render()

    def __repr__(self):
        cls = self.__class__.__name__
        return (
            f'<{cls} parent={self.parent.__class__.__name__ if self.parent else None}>'
        )


class PrimitiveElement(BCElement):
    """A primitive element that does not have children."""

    parent: 'ContainerElement'

    def _render(self, *, indent_level: int) -> str:
        raise NotImplementedError('Primitive elements must implement _render().')


class ContainerElement(BCElement):
    """An element that can have children."""

    parent: Optional['ContainerElement']
    children: list[Union['BCElement', str]]

    def __init__(self):
        # Initialize own state *before* possible attachment
        self.children = []
        super().__init__()

    def _attach(self, child: Union['BCElement', str]) -> Self:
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
                rendered.append(child.render(indent_level))
            else:
                indentation = ' ' * INDENT_SIZE * indent_level
                rendered.append(f'{indentation}{child}')
        return '\n'.join(rendered)


# ------------------------

# Optional Refinement

# If you want to apply your TODO:

# Only do this in primitives and not containers?

# You can move the auto-attach logic into PrimitiveElement instead:


class BCElement(ABC):
    def __init__(self):
        self.parent = None


class PrimitiveElement(BCElement):
    def __init__(self):
        super().__init__()
        parent = _ContextStack.current()
        if parent is not None:
            parent._attach(self)
