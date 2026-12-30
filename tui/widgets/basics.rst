Widget Basics
=============

All widgets extend ``AbstractWidget``, which provides a set of
common APIs. This page documents the features shared by every
widget.

Widget ID
---------

Assign an id to any widget so you can retrieve it later from
anywhere in the tree::

    $input->setId('search');
    $tui->add($input);

    // Later, from anywhere
    $widget = $tui->getById('search');

IDs can also be used to find widgets within a subtree::

    $found = $container->findById('search');

Style Classes
-------------

Style classes connect widgets to stylesheet rules. Add and remove
them at any time::

    $widget->addStyleClass('sidebar');
    $widget->addStyleClass('highlighted');
    $widget->removeStyleClass('highlighted');

A widget can have multiple style classes. The stylesheet resolves
all matching rules and merges them (see :doc:`/tui/style/stylesheets`).

Tailwind-style utility classes work the same way::

    $widget->addStyleClass('p-2');
    $widget->addStyleClass('bold');
    $widget->addStyleClass('bg-red-500');

See :doc:`/tui/style/tailwind` for the full list of utility classes.

Inline Styles
-------------

Set a style directly on a widget. This has the highest priority in
the cascade and overrides all stylesheet rules::

    use Symfony\Component\Tui\Style\Style;

    $widget->setStyle(new Style(bold: true, color: 'cyan'));

Pass ``null`` to remove the inline style and fall back to the
stylesheet::

    $widget->setStyle(null);

See :doc:`/tui/style/style` for all available style properties.

Per-Widget Event Listeners
--------------------------

Register event listeners on a specific widget using the typed
shortcut methods (``onSubmit()``, ``onCancel()``, etc.) or the
generic ``on()`` method::

    use Symfony\Component\Tui\Event\SubmitEvent;

    // Typed shortcut
    $input->onSubmit(function (SubmitEvent $event) {
        // ...
    });

    // Generic form (works for any event type)
    $input->on(SubmitEvent::class, function (SubmitEvent $event) {
        // ...
    });

Per-widget listeners are automatically scoped to the target widget and
are kept when the widget is removed from the tree. See
:doc:`/tui/topics/events` to remove listeners, register global listeners
and learn about the full event system.

Vertical Expansion
------------------

By default, widgets only occupy the rows they need. Some widgets
can fill all remaining vertical space by enabling vertical
expansion::

    $container->expandVertically(true);
    $editor->expandVertically(true);

The following widgets support vertical expansion:

* ``ContainerWidget``: fills remaining height. Expansion propagates
  automatically; if any child is vertically expanded, the container
  reports itself as expanded too.
* ``EditorWidget``: grows the editing area to fill available space.

This is useful for layouts where one section should grow to fill
the terminal height while others stay at their natural size.

Keeping Finished Output in Terminal Scrollback
----------------------------------------------

A long-running command can keep completed steps in the terminal's scrollback
while updating a status line in place. To enable committed regions, set the
``committedRegions`` constructor argument of ``Tui`` to ``true``.
Call ``finalize()`` on the last widget that has finished updating::

    use Symfony\Component\Tui\Tui;
    use Symfony\Component\Tui\Widget\TextWidget;

    $tui = new Tui(null, null, null, null, null, null, true);
    $tui->add((new TextWidget('Dependencies installed'))->finalize());
    $tui->add(new TextWidget('Running tests...'));

Calling ``finalize()`` commits the widget and all rendered rows above it.
The widgets stay in the tree. If you change or remove committed rows, call
``$tui->requestRender(true)`` before the next render to redraw the full frame.
A full redraw clears the screen and the terminal's scrollback. This can erase
shell output from before the application started.

For temporary output, such as a list of suggestions, call ``transient()`` on
the widget. Its rows can cover committed rows without pushing them into
scrollback. When you remove the temporary widget and render again, the covered
rows reappear.

Committed regions are disabled by default. Virtual terminals ignore this
option.

.. versionadded:: 8.3

    Support for committed regions was introduced in Symfony 8.3.

Labels
------

Widgets have an optional human-readable label. No built-in widget
displays it, but your own parent widgets can read it with
``getLabel()`` (e.g. to display a title)::

    $widget->setLabel('Overview');

Widget Tree
-----------

Widgets form a tree. ``ContainerWidget`` holds the widgets added to
it, and ``SettingsListWidget`` holds its open submenu. You can walk
up the tree with ``getParent()``::

    $parent = $widget->getParent();

Adding Child Widgets to Custom Widgets
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When a custom widget holds other widgets, it must make each of them its
child so they become part of the widget tree. Call ``attachChild()``
after storing the child widget and ``detachChild()`` when removing it::

    use Symfony\Component\Tui\Render\RenderContext;
    use Symfony\Component\Tui\Widget\AbstractWidget;

    class FramedWidget extends AbstractWidget
    {
        public function __construct(
            private AbstractWidget $content,
        ) {
            $this->attachChild($content);
        }

        public function setContent(AbstractWidget $content): static
        {
            $this->detachChild($this->content);
            $this->content = $content;
            // this also invalidates the render cache of the parent widget
            $this->attachChild($content);

            return $this;
        }

        public function render(RenderContext $context): array
        {
            if (null === $widgetContext = $this->getContext()) {
                return [];
            }

            return $widgetContext->renderWidget($this->content, $context);
        }
    }

You can call both methods before the parent widget is added to the
tree (e.g. in its constructor). Its child widgets join the tree
together with it.

.. versionadded:: 8.2

    The ``attachChild()`` and ``detachChild()`` methods were introduced
    in Symfony 8.2.
