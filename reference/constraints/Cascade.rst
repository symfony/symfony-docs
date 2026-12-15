Cascade
=======

The Cascade constraint is used to validate a whole class, including all the
objects that might be stored in its properties. Thanks to this constraint,
you don't need to add the :doc:`/reference/constraints/Valid` constraint on
every child object that you want to validate in your class.

==========  ===================================================================
Applies to  :ref:`class <validation-class-target>`
Class       :class:`Symfony\\Component\\Validator\\Constraints\\Cascade`
==========  ===================================================================

Basic Usage
-----------

In the following example, the
:class:`Symfony\\Component\\Validator\\Constraints\\Cascade` constraint
will tell the validator to validate all properties of the class, including
constraints that are set in the child classes ``BookMetadata`` and
``Author``:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Model/BookCollection.php
        namespace App\Model;

        use App\Model\Author;
        use App\Model\BookMetadata;
        use Symfony\Component\Validator\Constraints as Assert;

        #[Assert\Cascade]
        class BookCollection
        {
            #[Assert\NotBlank]
            protected string $name = '';

            public BookMetadata $metadata;

            public Author $author;

            // ...
        }

    .. code-block:: yaml

        # config/validator/validation.yaml
        App\Entity\BookCollection:
            constraints:
                - Cascade: ~

    .. code-block:: xml

        <!-- config/validator/validation.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <constraint-mapping xmlns="http://symfony.com/schema/dic/constraint-mapping"
            xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xsi:schemaLocation="http://symfony.com/schema/dic/constraint-mapping https://symfony.com/schema/dic/constraint-mapping/constraint-mapping-1.0.xsd">

            <class name="App\Entity\BookCollection">
                <constraint name="Cascade"/>
            </class>
        </constraint-mapping>

    .. code-block:: php

        // src/Entity/BookCollection.php
        namespace App\Entity;

        use Symfony\Component\Validator\Constraints as Assert;
        use Symfony\Component\Validator\Mapping\ClassMetadata;

        class BookCollection
        {
            // ...

            public static function loadValidatorMetadata(ClassMetadata $metadata): void
            {
                $metadata->addConstraint(new Assert\Cascade());
            }
        }

Which Properties Are Validated
------------------------------

This constraint adds the :doc:`/reference/constraints/Valid` constraint to
every property of the class whose type is one of the following:

* a class or an interface (e.g. ``Author`` or
  ``Doctrine\Common\Collections\Collection``);
* ``array`` or ``iterable``;
* a nullable version of these types (e.g. ``?Author``);
* an intersection type (e.g. ``\Countable&\Traversable``);
* a union type whose types are all included in this list (e.g.
  ``Author|Editor`` is validated but ``Author|string`` isn't).

Properties without a type or with a scalar type (e.g. ``string`` or ``int``)
are ignored. If an untyped property stores an object, add the ``Valid``
constraint to it explicitly.

When a property stores an array or an object that implements ``\Traversable``,
the validator iterates over it and validates each of its items. This can have
side effects, such as initializing lazy Doctrine collections or consuming
generators. Use the `exclude`_ option to skip those properties::

    // src/Entity/BlogPost.php
    namespace App\Entity;

    use Doctrine\Common\Collections\Collection;
    use Symfony\Component\Validator\Constraints as Assert;

    #[Assert\Cascade(exclude: ['comments'])]
    class BlogPost
    {
        // the validator doesn't iterate over this property, so the
        // lazy collection isn't loaded from the database
        public Collection $comments;

        // ...
    }

.. versionadded:: 8.3

    Support for properties typed with an interface or with ``iterable`` was
    introduced in Symfony 8.3.

Options
-------

The ``groups`` option is not available for this constraint.

``exclude``
~~~~~~~~~~~

**type**: ``array`` | ``string`` **default**: ``null``

This option can be used to exclude one or more properties from the
cascade validation.

.. include:: /reference/constraints/_payload-option.rst.inc
