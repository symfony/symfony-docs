TextWidget
==========

``TextWidget`` displays static text in the terminal. It is the most
basic widget and the one you will use most often for labels, paragraphs
and decorative headings.

When to Use
-----------

Use ``TextWidget`` whenever you need to display a read-only piece of
text: a title, a status message, a paragraph of instructions, etc.
For user-editable text, use :doc:`/tui/widgets/input` or
:doc:`/tui/widgets/editor` instead.

Basic Usage
-----------

Create a ``TextWidget`` with a string and add it to the Tui::

    use Symfony\Component\Tui\Widget\TextWidget;

    $text = new TextWidget('Hello, terminal!');
    $tui->add($text);

Update the text at any time with ``setText()``::

    $text->setText('New content');

Word Wrapping and Truncation
----------------------------

By default, text wraps to multiple lines when it exceeds the available
width. Words longer than the available width are cut at any character. To
choose where a word can break, add zero-width spaces (``U+200B``) or soft
hyphens (``U+00AD``) to it. Soft hyphens display a hyphen when the line
breaks there and are removed otherwise::

    // in a 25-column widget, this displays "src/Controller/" and
    // "CheckoutController.php" on separate lines
    $text = new TextWidget("src/\u{200B}Controller/\u{200B}CheckoutController.php");

    // in an 8-column widget, this displays "hyphen-" and "ation"
    $text = new TextWidget("hy\u{AD}phen\u{AD}ation");

Other widgets that wrap text, such as :doc:`/tui/widgets/markdown`, support
these characters too. :doc:`/tui/widgets/editor` doesn't use them to break
lines, because it displays every character of the text.

.. versionadded:: 8.3

    Breaking lines at zero-width spaces and soft hyphens was introduced in
    Symfony 8.3.

If you prefer to truncate long lines with an ellipsis instead, pass
``truncate: true`` to the constructor::

    $text = new TextWidget('A very long line...', truncate: true);

FIGlet Fonts
------------

When a FIGlet font is set via the Style system, the text is rendered as
large ASCII art. Five fonts are bundled: ``big``, ``small``, ``slant``,
``standard`` and ``mini``.

Apply a font with a Tailwind utility class::

    $title = new TextWidget('Welcome');
    $title->addStyleClass('font-big');

Or through a stylesheet rule::

    use Symfony\Component\Tui\Style\Style;

    $stylesheet->addRule('.title', new Style(font: 'big'));
    $title->addStyleClass('title');

Custom FIGlet fonts can be registered via the ``FontRegistry``
passed to the ``Renderer``::

    use Symfony\Component\Tui\Render\Renderer;
    use Symfony\Component\Tui\Widget\Figlet\FontRegistry;

    $fontRegistry = new FontRegistry();
    $fontRegistry->register('brand', '/path/to/font.flf');

    $renderer = new Renderer(fontRegistry: $fontRegistry);
    $tui = new Tui(renderer: $renderer);

Events
------

``TextWidget`` does not emit any events. It is a pure display widget
with no focus or input handling.
