FormType Field
==============

The ``FormType`` predefines a couple of options that are then available
on all types for which ``FormType`` is the parent.

+---------------------------+--------------------------------------------------------------------+
| Default invalid message   | This value is not valid.                                           |
+---------------------------+--------------------------------------------------------------------+
| Parent                    | none                                                               |
+---------------------------+--------------------------------------------------------------------+
| Class                     | :class:`Symfony\\Component\\Form\\Extension\\Core\\Type\\FormType` |
+---------------------------+--------------------------------------------------------------------+

.. include:: /reference/forms/types/options/_debug_form.rst.inc

Field Options
-------------

.. _form-option-action:

.. include:: /reference/forms/types/options/action.rst.inc

.. _form-option-allow-array-submission:

``allow_array_submission``
~~~~~~~~~~~~~~~~~~~~~~~~~~

**type**: ``boolean`` **default**: ``false``

.. versionadded:: 8.2

    The ``allow_array_submission`` option was introduced in Symfony 8.2.

When a field that is neither compound nor ``multiple`` receives an array,
the form rejects it before dispatching the ``PRE_SUBMIT`` event: it
discards the submitted data, marks the field as not synchronized and never
calls its listeners.

Set this option to ``true`` to run that check after ``PRE_SUBMIT`` instead,
so your listeners can turn the array into data the field accepts. This is
useful when a JSON payload contains an object or a list for a field that
expects a single value::

    use Symfony\Component\Form\Extension\Core\Type\ColorType;
    use Symfony\Component\Form\FormEvent;
    use Symfony\Component\Form\FormEvents;
    // ...

    $builder->add('brandColor', ColorType::class, [
        'html5' => true,
        'allow_array_submission' => true,
    ]);

    $builder->get('brandColor')->addEventListener(
        FormEvents::PRE_SUBMIT,
        function (FormEvent $event): void {
            // the client submits {"brandColor": {"hex": "#ff0000"}}
            $submittedData = $event->getData();
            if (\is_array($submittedData)) {
                $event->setData($submittedData['hex'] ?? null);
            }
        },
        // a priority higher than 0 runs this listener before the one of
        // ColorType, so the HTML5 color check applies to the final value
        1
    );

Most built-in types register their ``PRE_SUBMIT`` listeners with priority
``0``, but ``ChoiceType`` uses ``256``, so your listener needs a higher
priority to run first.

If the data is still an array after all listeners have run, the form
reports the same error as when this option is disabled. A listener can also
replace the array with an uploaded file, which the field only accepts when
the ``allow_file_upload`` option is ``true``.

.. warning::

    When this option is enabled, every ``PRE_SUBMIT`` listener of the field
    can receive an array controlled by the client. Check the type of the
    submitted data before using it, as in the example above.

.. _form-option-allow-extra-fields:

``allow_extra_fields``
~~~~~~~~~~~~~~~~~~~~~~

**type**: ``boolean`` **default**: ``false``

Usually, if you submit extra fields that aren't configured in your form,
you'll get a "This form should not contain extra fields." validation error.

You can silence this validation error by enabling the ``allow_extra_fields``
option on the form.

.. include:: /reference/forms/types/options/by_reference.rst.inc

.. include:: /reference/forms/types/options/compound.rst.inc

.. _reference-form-option-constraints:

.. include:: /reference/forms/types/options/constraints.rst.inc

``csrf_field_name``
~~~~~~~~~~~~~~~~~~~

**type**: ``string`` **default**: ``_token``

The name of the hidden field that stores the CSRF token. The default value comes
from the :ref:`form.csrf_protection.field_name <reference-framework-form-csrf-protection>`
option of FrameworkBundle.

``csrf_message``
~~~~~~~~~~~~~~~~

**type**: ``string`` **default**: ``The CSRF token is invalid. Please try to resubmit the form.``

The validation error displayed when the submitted CSRF token isn't valid.

``csrf_protection``
~~~~~~~~~~~~~~~~~~~

**type**: ``boolean`` **default**: ``true``

Whether to protect this form against
:ref:`CSRF attacks <csrf-protection-forms>`. The default value comes from
the :ref:`form.csrf_protection.enabled <reference-framework-form-csrf-protection>`
option of FrameworkBundle. Symfony only adds the token to the root form.

``csrf_token_id``
~~~~~~~~~~~~~~~~~

**type**: ``string`` or ``null`` **default**: ``null``

The string used to generate the value of the CSRF token. By default, the
autoconfigured form types of your application use the
:ref:`form.csrf_protection.token_id <reference-framework-form-csrf-protection>`
option of FrameworkBundle when it's set. All other forms use the name of the form
or, if it's empty, the class of the form type.

``csrf_token_manager``
~~~~~~~~~~~~~~~~~~~~~~

**type**: :class:`Symfony\\Component\\Security\\Csrf\\CsrfTokenManagerInterface` **default**: the default CSRF token manager

The service used to generate and validate the CSRF token of this form.

.. include:: /reference/forms/types/options/data.rst.inc

.. include:: /reference/forms/types/options/data_class.rst.inc

.. _reference-form-option-empty-data:

.. include:: /reference/forms/types/options/empty_data_declaration.rst.inc

The actual default value of this option depends on other field options:

* If ``data_class`` is set and ``required`` is ``true``, then ``new $data_class()``;
* If ``data_class`` is set and ``required`` is ``false``, then ``null``;
* If ``data_class`` is not set and ``compound`` is ``true``, then ``[]``
  (empty array);
* If ``data_class`` is not set and ``compound`` is ``false``, then ``''``
  (empty string).

.. include:: /reference/forms/types/options/empty_data_description.rst.inc

``is_empty_callback``
~~~~~~~~~~~~~~~~~~~~~

**type**: ``callable`` **default**: ``null``

This callable takes form data and returns whether the value is considered empty.

.. _reference-form-option-error-bubbling:

.. include:: /reference/forms/types/options/error_bubbling.rst.inc

.. include:: /reference/forms/types/options/error_mapping.rst.inc

.. _reference-form-option-error-translation-locale:

``error_translation_locale``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**type**: ``string`` or ``null`` **default**: ``null``

The locale used to translate the error messages of the form. By default, they
use the current locale of the translator. Set this option when the form is
displayed in a different language than the rest of the page::

    // the current locale is 'en', but the survey is in German
    $form = $this->createForm(SurveyAnswerType::class, $answer, [
        'error_translation_locale' => $survey->getLocale(), // 'de'
    ]);

This option only works in the root form, so all the errors of a form use the same
language. It doesn't change the language of labels, help messages and placeholders.

.. note::

    The dates and numbers included in error messages are still formatted using
    the default locale of PHP.

.. versionadded:: 8.3

    The ``error_translation_locale`` option was introduced in Symfony 8.3.

.. include:: /reference/forms/types/options/extra_fields_message.rst.inc

.. _reference-form-option-form-attr:

.. include:: /reference/forms/types/options/form_attr.rst.inc

``getter``
~~~~~~~~~~

**type**: ``callable`` **default**: ``null``

When provided, this callable will be invoked to read the value from
the underlying object that will be used to populate the form field.

More details are available in the section on :doc:`/form/data_mappers`.

.. include:: /reference/forms/types/options/help.rst.inc

.. include:: /reference/forms/types/options/help_attr.rst.inc

.. include:: /reference/forms/types/options/help_html.rst.inc

.. include:: /reference/forms/types/options/help_translation_parameters.rst.inc

.. include:: /reference/forms/types/options/inherit_data.rst.inc

.. include:: /reference/forms/types/options/invalid_message.rst.inc

.. include:: /reference/forms/types/options/invalid_message_parameters.rst.inc

.. include:: /reference/forms/types/options/label_attr.rst.inc

.. include:: /reference/forms/types/options/label_format.rst.inc

.. _reference-form-option-mapped:

.. include:: /reference/forms/types/options/mapped.rst.inc

.. _form-option-method:

.. include:: /reference/forms/types/options/method.rst.inc

.. include:: /reference/forms/types/options/post_max_size_message.rst.inc

.. _reference-form-option-property-path:

.. include:: /reference/forms/types/options/property_path.rst.inc

.. _reference-form-option-required:

.. include:: /reference/forms/types/options/required.rst.inc

``setter``
~~~~~~~~~~

**type**: ``callable`` **default**: ``null``

When provided, this callable will be invoked to map the form value
back to the underlying object.

More details are available in the section on :doc:`/form/data_mappers`.

.. include:: /reference/forms/types/options/trim.rst.inc

.. include:: /reference/forms/types/options/validation_groups.rst.inc

Inherited Options
-----------------

The following options are defined in the
:class:`Symfony\\Component\\Form\\Extension\\Core\\Type\\BaseType` class.
The ``BaseType`` class is the parent class for both the ``form`` type and
the :doc:`ButtonType </reference/forms/types/button>`, but it is not part
of the form type tree (i.e. it cannot be used as a form type on its own).

.. include:: /reference/forms/types/options/attr.rst.inc

.. include:: /reference/forms/types/options/auto_initialize.rst.inc

.. include:: /reference/forms/types/options/block_name.rst.inc

.. include:: /reference/forms/types/options/block_prefix.rst.inc

.. include:: /reference/forms/types/options/disabled.rst.inc

.. _reference-form-option-label:

.. include:: /reference/forms/types/options/label.rst.inc

.. _reference-form-option-label-html:

.. include:: /reference/forms/types/options/label_html.rst.inc

.. include:: /reference/forms/types/options/row_attr.rst.inc

.. include:: /reference/forms/types/options/translation_domain.rst.inc

.. include:: /reference/forms/types/options/label_translation_parameters.rst.inc

.. include:: /reference/forms/types/options/attr_translation_parameters.rst.inc

.. include:: /reference/forms/types/options/priority.rst.inc
