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

Locating Child Widgets on the Screen
....................................

``Tui::getWidgetRect()`` returns the position of a widget on the screen, for
example to display a popup next to it. It returns ``null`` for the widgets
rendered with ``renderWidget()``, because only their parent knows where it
draws them.

To make them available, implement
:class:`Symfony\\Component\\Tui\\Widget\\ParentInterface` in the parent widget
and render its children with ``renderWidgetAt()``. Pass the row and column of
the child in the lines returned by the parent, both starting at ``0``::

    public function all(): array
    {
        return [$this->content];
    }

    public function render(RenderContext $context): array
    {
        if (null === $widgetContext = $this->getContext()) {
            return [];
        }

        // the content is drawn below the title: second row, first column
        return [
            'Details',
            ...$widgetContext->renderWidgetAt($this->content, $context, 1, 0),
        ];
    }

.. versionadded:: 8.3

    The ``renderWidgetAt()`` method was introduced in Symfony 8.3.
