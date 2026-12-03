Cron
====

Validates that a value is a valid cron expression. By default, it accepts
standard five-field expressions (e.g. ``0 6 * * 1-5``) and predefined
scheduling aliases (e.g. ``@daily``).

.. note::

    Using this constraint requires having the ``dragonmantank/cron-expression``
    package installed in your application (e.g. by running
    ``composer require dragonmantank/cron-expression``).

==========  ===================================================================
Applies to  :ref:`property or method <validation-property-target>`
Class       :class:`Symfony\\Component\\Validator\\Constraints\\Cron`
Validator   :class:`Symfony\\Component\\Validator\\Constraints\\CronValidator`
==========  ===================================================================

.. versionadded:: 8.2

    The ``Cron`` constraint was introduced in Symfony 8.2.

Basic Usage
-----------

The following example ensures that the ``schedule`` property holds a valid
cron expression:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Entity/ReportTask.php
        namespace App\Entity;

        use Symfony\Component\Validator\Constraints as Assert;

        class ReportTask
        {
            #[Assert\Cron]
            public string $schedule;
        }

    .. code-block:: yaml

        # config/validator/validation.yaml
        App\Entity\ReportTask:
            properties:
                schedule:
                    - Cron: ~

    .. code-block:: xml

        <!-- config/validator/validation.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <constraint-mapping xmlns="http://symfony.com/schema/dic/constraint-mapping"
            xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xsi:schemaLocation="http://symfony.com/schema/dic/constraint-mapping
                https://symfony.com/schema/dic/constraint-mapping/constraint-mapping-1.0.xsd">

            <class name="App\Entity\ReportTask">
                <property name="schedule">
                    <constraint name="Cron"/>
                </property>
            </class>
        </constraint-mapping>

    .. code-block:: php

        // src/Entity/ReportTask.php
        namespace App\Entity;

        use Symfony\Component\Validator\Constraints as Assert;
        use Symfony\Component\Validator\Mapping\ClassMetadata;

        class ReportTask
        {
            // ...

            public static function loadValidatorMetadata(ClassMetadata $metadata): void
            {
                $metadata->addPropertyConstraint('schedule', new Assert\Cron());
            }
        }

.. include:: /reference/constraints/_empty-values-are-valid.rst.inc

Options
-------

.. include:: /reference/constraints/_groups-option.rst.inc

``message``
~~~~~~~~~~~

**type**: ``string`` **default**: ``This value is not a valid cron expression.``

This message is shown if the value is not a valid cron expression.

You can use the following parameters in this message:

===============  ==============================================================
Parameter        Description
===============  ==============================================================
``{{ value }}``  The current (invalid) value
===============  ==============================================================

``mode``
~~~~~~~~

**type**: ``string`` **default**: ``Cron::MODE_ALIASES``

This option defines which cron expression formats are valid. The possible
values are available as constants in the
:class:`Symfony\\Component\\Validator\\Constraints\\Cron` class:

* ``Cron::MODE_ALIASES`` accepts standard five-field expressions and
  predefined scheduling aliases such as ``@yearly``, ``@monthly``,
  ``@weekly``, ``@daily`` and ``@hourly``;
* ``Cron::MODE_STANDARD`` accepts only standard five-field expressions and
  rejects predefined aliases;
* ``Cron::MODE_HASHED`` accepts the same values as ``Cron::MODE_ALIASES`` and
  the :ref:`hashed cron expressions <scheduler-hashed-cron-expressions>`
  used by the :doc:`Scheduler component </scheduler>` (e.g. ``# # * * *`` or
  ``#daily``).

.. include:: /reference/constraints/_payload-option.rst.inc
