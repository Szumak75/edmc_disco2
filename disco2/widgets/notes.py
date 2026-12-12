# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-12

Purpose: Read-only multiline Markdown note presentation widget.
"""

# #[MODULES]###################################################################
from inspect import currentframe
import re
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from typing import List, Optional, Pattern, Tuple

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase


_MARKDOWN_HEADING_PATTERN: Pattern[str] = re.compile(
    r"^(#{1,3})[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$"
)
_MARKDOWN_UNORDERED_LIST_PATTERN: Pattern[str] = re.compile(r"^[-+*][ \t]+(.*)$")
_MARKDOWN_ORDERED_LIST_PATTERN: Pattern[str] = re.compile(r"^(\d+)[.)][ \t]+(.*)$")
_MARKDOWN_INLINE_PATTERN: Pattern[str] = re.compile(
    r"(`[^`\n]+`|\*\*[^*\n]+\*\*|__[^_\n]+__|"
    r"(?<!\*)\*[^*\n]+\*(?!\*)|(?<![\w])_[^_\n]+_(?![\w]))"
)


# #[CLASSES]###################################################################
class NotesDisplay(tk.Frame, TkBase, BData):
    """Display basic Markdown notes in a read-only, auto-sizing text widget."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for NotesDisplay storage."""

        SOURCE_TEXT: str = "__source_text__"
        TEXT_WIDGET: str = "__text_widget__"

    # #[CONSTRUCTOR]###############################################################
    def __init__(self, parent: tk.Widget, text: str = "", *args, **kwargs) -> None:
        """Initialize the note display.

        ### Arguments:
        * parent: tk.Widget - The parent widget.
        * text: str - Initial note text.
        * args, **kwargs: Additional arguments passed to tk.Frame.
        """
        if "background" not in kwargs and "bg" not in kwargs:
            if isinstance(parent, ttk.Widget):
                background: str = ttk.Style(parent).lookup(
                    parent.winfo_class(), "background"
                )
                if not background:
                    background = str(parent.winfo_toplevel().cget("background"))
            else:
                background = str(parent.cget("background"))
            kwargs["background"] = background

        tk.Frame.__init__(self, parent, *args, **kwargs)

        text_widget = tk.Text(
            self,
            wrap=tk.WORD,
            width=1,
            height=1,
            padx=6,
            pady=4,
            borderwidth=0,
            highlightthickness=0,
            takefocus=False,
            cursor="arrow",
            background=self.cget("background"),
        )
        self._set_data(
            key=self.__Keys.TEXT_WIDGET,
            value=text_widget,
            set_default_type=tk.Text,
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.bind("<Configure>", self.__update_height)
        self.__configure_tags()
        self.set(text)

    # #[PUBLIC METHODS]############################################################
    def get(self) -> str:
        """Get the original note text, including Markdown syntax.

        ### Returns:
        str - The original note text.
        """
        return self.__source_text

    def set(self, text: str) -> None:
        """Replace the displayed note text and render basic Markdown.

        ### Arguments:
        * text: str - The note text to display.
        """
        self._set_data(
            key=self.__Keys.SOURCE_TEXT,
            value=text,
            set_default_type=str,
        )
        self.__text_widget.configure(state=tk.NORMAL)
        self.__text_widget.delete("1.0", tk.END)
        self.__render_markdown(text)
        self.__text_widget.configure(state=tk.DISABLED)
        self.__update_height()

    # #[PRIVATE PROPERTIES]########################################################
    @property
    def __source_text(self) -> str:
        """Get the original note text.

        ### Returns:
        str - The original note text, including Markdown syntax.

        ### Raises:
        * RuntimeError: If the source text has not been initialized.
        """
        text: Optional[str] = self._get_data(
            key=self.__Keys.SOURCE_TEXT,
            default_value=None,
        )
        if text is None:
            raise Raise.error(
                "NotesDisplay source text is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return text

    @property
    def __text_widget(self) -> tk.Text:
        """Get the internal text widget.

        ### Returns:
        tk.Text - The read-only multiline text widget.

        ### Raises:
        * RuntimeError: If the widget has not been initialized.
        """
        widget: Optional[tk.Text] = self._get_data(
            key=self.__Keys.TEXT_WIDGET, default_value=None
        )
        if widget is None:
            raise Raise.error(
                "NotesDisplay text widget is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return widget

    # #[PRIVATE METHODS]###########################################################
    def __configure_tags(self) -> None:
        """Configure text styles for Markdown elements."""
        widget: tk.Text = self.__text_widget
        base_font = tkfont.nametofont("TkDefaultFont")
        family: str = str(base_font.actual("family"))
        size: int = int(base_font.actual("size"))

        widget.tag_configure("left", justify=tk.LEFT)
        widget.tag_configure("bold", font=(family, size, "bold"))
        widget.tag_configure("italic", font=(family, size, "italic"))
        widget.tag_configure("bold_italic", font=(family, size, "bold", "italic"))
        widget.tag_configure("inline_code", font="TkFixedFont")
        widget.tag_configure(
            "code_block",
            font="TkFixedFont",
            lmargin1=10,
            lmargin2=10,
            rmargin=6,
        )
        widget.tag_configure(
            "heading1",
            font=(family, size + 4, "bold"),
            spacing1=5,
            spacing3=3,
        )
        widget.tag_configure(
            "heading2",
            font=(family, size + 2, "bold"),
            spacing1=4,
            spacing3=2,
        )
        widget.tag_configure(
            "heading3",
            font=(family, size + 1, "bold"),
            spacing1=3,
            spacing3=2,
        )
        widget.tag_configure("unordered_list", lmargin1=8, lmargin2=20)
        widget.tag_configure("ordered_list", lmargin1=8, lmargin2=20)

    def __insert_inline(
        self,
        text: str,
        inherited_tags: Tuple[str, ...] = (),
    ) -> None:
        """Insert inline Markdown with the corresponding text tags.

        ### Arguments:
        * text: str - The text to parse and insert.
        * inherited_tags: Tuple[str, ...] - Tags inherited from a block element.
        """
        cursor: int = 0
        for match in _MARKDOWN_INLINE_PATTERN.finditer(text):
            start, end = match.span()
            if start > cursor:
                self.__text_widget.insert(
                    tk.END,
                    text[cursor:start],
                    inherited_tags + ("left",),
                )

            token: str = match.group()
            if token.startswith("`"):
                content: str = token[1:-1]
                tags: Tuple[str, ...] = inherited_tags + ("inline_code",)
                self.__text_widget.insert(
                    tk.END,
                    content,
                    tags + ("left",),
                )
            elif token.startswith(("**", "__")):
                content = token[2:-2]
                tags = inherited_tags + ("bold",)
                if "italic" in tags:
                    tags = inherited_tags + ("bold_italic",)
                self.__insert_inline(content, tags)
            else:
                content = token[1:-1]
                tags = inherited_tags + ("italic",)
                if "bold" in tags:
                    tags = inherited_tags + ("bold_italic",)
                self.__insert_inline(content, tags)
            cursor = end

        if cursor < len(text):
            self.__text_widget.insert(
                tk.END,
                text[cursor:],
                inherited_tags + ("left",),
            )

    def __render_markdown(self, text: str) -> None:
        """Render the supported Markdown subset into the text widget.

        ### Arguments:
        * text: str - Raw Markdown note text.
        """
        in_code_block: bool = False
        lines: List[str] = text.split("\n")

        for index, line in enumerate(lines):
            stripped_line: str = line.lstrip()
            if stripped_line.startswith("```"):
                in_code_block = not in_code_block
            elif in_code_block:
                self.__text_widget.insert(tk.END, line, ("code_block", "left"))
            else:
                heading_match = _MARKDOWN_HEADING_PATTERN.match(line)
                unordered_match = _MARKDOWN_UNORDERED_LIST_PATTERN.match(line)
                ordered_match = _MARKDOWN_ORDERED_LIST_PATTERN.match(line)

                if heading_match:
                    heading_tag: str = f"heading{len(heading_match.group(1))}"
                    self.__insert_inline(
                        heading_match.group(2),
                        (heading_tag,),
                    )
                elif unordered_match:
                    self.__text_widget.insert(
                        tk.END,
                        "\u2022 ",
                        ("unordered_list", "left"),
                    )
                    self.__insert_inline(
                        unordered_match.group(1),
                        ("unordered_list",),
                    )
                elif ordered_match:
                    self.__text_widget.insert(
                        tk.END,
                        f"{ordered_match.group(1)}. ",
                        ("ordered_list", "left"),
                    )
                    self.__insert_inline(
                        ordered_match.group(2),
                        ("ordered_list",),
                    )
                else:
                    self.__insert_inline(line)

            if index < len(lines) - 1:
                self.__text_widget.insert(tk.END, "\n", ("left",))

    def __update_height(self, event: Optional[tk.Event] = None) -> None:
        """Resize the text widget to show all wrapped lines.

        ### Arguments:
        * event: Optional[tk.Event] - Text widget configure event, if provided.
        """
        display_lines: Optional[Tuple[int, ...]] = self.__text_widget.count(
            "1.0", "end-1c", "displaylines"
        )
        line_count: int = (
            display_lines[0] + 1 if display_lines and display_lines[0] else 1
        )
        vertical_pixels: Optional[Tuple[int, ...]] = self.__text_widget.count(
            "1.0", "end", "ypixels"
        )
        if vertical_pixels and vertical_pixels[0] > 0:
            current_height: int = int(self.__text_widget.cget("height"))
            vertical_padding: int = (
                2 * int(self.__text_widget.cget("pady"))
                + 2 * int(self.__text_widget.cget("borderwidth"))
                + 2 * int(self.__text_widget.cget("highlightthickness"))
            )
            line_height: int = max(
                1,
                (int(self.__text_widget.winfo_reqheight()) - vertical_padding)
                // max(current_height, 1),
            )
            pixel_line_count: int = (
                vertical_pixels[0] + line_height - 1
            ) // line_height
            line_count = max(line_count, pixel_line_count)

        if int(self.__text_widget.cget("height")) != line_count:
            self.__text_widget.configure(height=line_count)


# #[EOF]#######################################################################
