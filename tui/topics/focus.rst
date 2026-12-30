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

**Combine FQCN and state selectors** when you want to target all
instances of a widget type::

    use Symfony\Component\Tui\Style\Style;
    use Symfony\Component\Tui\Widget\InputWidget;

    $stylesheet->addRule(
        InputWidget::class.':focus',
        new Style(bold: true),
    );

Disabling Widgets
-----------------

Disable a focusable widget when it can't be used for now, such as a field that
depends on another one or a prompt while a request is running::

    $input->setDisabled();

    // enable the widget again
    $input->setDisabled(false);

    // check if the widget is disabled
    $input->isDisabled();

A disabled widget is skipped when moving the focus, receives no keyboard input
and shows no cursor. If it had the focus, the next widget that can be focused
gets it on the next render. Your application can still change the widget, for
example to update its value.

Disabling a widget doesn't disable the widgets it contains. For example, when
you disable a :doc:`TabsWidget </tui/widgets/tabs>`, users can no longer switch
tabs, but they can still use the fields of the active tab.

By default, the built-in widgets are dimmed when they are disabled. Use the
``:disabled`` pseudo-class to change their appearance::

    use Symfony\Component\Tui\Style\Style;
    use Symfony\Component\Tui\Widget\InputWidget;

    $stylesheet->addRule(
        InputWidget::class.':disabled',
        new Style()->withColor('gray'),
    );

For ``TabsWidget`` and ``CollapsibleWidget``, target their
:doc:`sub-elements </tui/style/stylesheets>` instead (e.g.
``TabsWidget::class.'::tab-active:disabled'``), because a rule on the widget
itself also applies to its content.

.. warning::

    If there is no other widget to focus, ``getFocus()`` still returns the
    disabled widget, but it receives no input, not even the keys to cancel. If
    your application disables its only focusable widget, listen to
    :doc:`InputEvent </tui/topics/events>` to let users quit.

If you create a widget that implements ``FocusableInterface`` without using
``FocusableTrait``, add the ``setDisabled()`` and ``isDisabled()`` methods to it.

.. versionadded:: 8.3

    The ``setDisabled()`` and ``isDisabled()`` methods and the ``:disabled``
    pseudo-class were introduced in Symfony 8.3.
