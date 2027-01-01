Focus Management
================

When your application has multiple focusable widgets, you need to
manage which one receives keyboard input. The ``FocusManager``
handles this.

Focus Cycling
-------------

By default, **F6** moves focus to the next focusable widget and
**Shift+F6** moves it to the previous one. This works automatically
when you register widgets with the focus manager.

Registering Focusable Widgets
-----------------------------

Add widgets to the focus manager so they participate in the focus
cycle::

    $focus = $tui->getFocusManager();
    $focus->add($editor1);
    $focus->add($editor2);
    $focus->add($editor3);

    $tui->setFocus($editor1);

The order you add widgets determines the cycling order. Pressing
**F6** moves focus through the list, wrapping from the last widget
back to the first.

Remove a widget from the cycle with ``remove()``::

    $focus->remove($editor2);

Setting Focus Programmatically
------------------------------

Move focus to any widget at any time::

    $tui->setFocus($editor3);

Query the currently focused widget::

    $focused = $tui->getFocus();

Reacting to Focus Changes
-------------------------

Register a callback that fires whenever focus changes::

    use Symfony\Component\Tui\Event\FocusEvent;

    $focus = $tui->getFocusManager();
    $focus->onFocusChanged(function (FocusEvent $event) {
        $now = $event->getTarget();
        $previous = $event->getPrevious();
    });

Focus and Styling
-----------------

Focusable widgets automatically report a ``:focus`` state flag
when they have focus. Use this in stylesheet rules to change
appearance based on focus.

**Highlight the focused widget** with a colored border::

    use Symfony\Component\Tui\Style\Border;
    use Symfony\Component\Tui\Style\Style;

    $stylesheet->addRule('.editor', new Style(
        border: Border::all(1, 'rounded', 'gray'),
    ));
    $stylesheet->addRule('.editor:focus', new Style(
        border: Border::all(1, 'rounded', 'cyan'),
    ));

**Style a sub-element differently when focused**, for example
changing the cursor shape::

    use Symfony\Component\Tui\Style\CursorShape;
    use Symfony\Component\Tui\Style\Style;

    $stylesheet->addRule(
        '.editor::cursor',
        new Style(cursorShape: CursorShape::Bar),
    );

The ``Block``, ``Underline`` and ``Bar`` shapes blink, which can distract some
users or cause accessibility problems. Use ``SteadyBlock``,
``SteadyUnderline`` or ``SteadyBar`` to display a cursor that doesn't blink.

.. versionadded:: 8.3

    The ``SteadyBlock``, ``SteadyUnderline`` and ``SteadyBar`` cursor shapes
    were introduced in Symfony 8.3.

You can also change the color of the cursor in ``InputWidget`` and
``EditorWidget``. Set it in the same rule as the shape, because adding another
rule for the same selector replaces the previous one::

    $stylesheet->addRule(
        '.editor::cursor',
        new Style(color: 'cyan', cursorShape: CursorShape::SteadyBar),
    );

The Tui restores the original cursor color when it stops. Terminals that don't
support changing the cursor color ignore this style.

.. versionadded:: 8.3

    Support for the color of the cursor was introduced in Symfony 8.3.

**Combine FQCN and state selectors** when you want to target all
instances of a widget type::

    use Symfony\Component\Tui\Style\Style;
    use Symfony\Component\Tui\Widget\InputWidget;

    $stylesheet->addRule(
        InputWidget::class.':focus',
        new Style(bold: true),
    );
