FileType Field
==============

The ``FileType`` represents a file input in your form.

+---------------------------+--------------------------------------------------------------------+
| Rendered as               | ``input`` ``file`` field                                           |
+---------------------------+--------------------------------------------------------------------+
| Default invalid message   | Please select a valid file.                                        |
+---------------------------+--------------------------------------------------------------------+
| Parent type               | :doc:`FormType </reference/forms/types/form>`                      |
+---------------------------+--------------------------------------------------------------------+
| Class                     | :class:`Symfony\\Component\\Form\\Extension\\Core\\Type\\FileType` |
+---------------------------+--------------------------------------------------------------------+

.. include:: /reference/forms/types/options/_debug_form.rst.inc

Basic Usage
-----------

Say you have this form definition::

    use Symfony\Component\Form\Extension\Core\Type\FileType;
    // ...

    $builder->add('attachment', FileType::class);

When the form is submitted, the ``attachment`` field will be an instance
of :class:`Symfony\\Component\\HttpFoundation\\File\\UploadedFile`. It can
be used to move the ``attachment`` file to a permanent location::

    use Symfony\Component\HttpFoundation\File\UploadedFile;

    public function upload(): Response
    {
        // ...

        if ($form->isSubmitted() && $form->isValid()) {
            $someNewFilename = ...

            $file = $form['attachment']->getData();
            $file->move($directory, $someNewFilename);

            // ...
        }

        // ...
    }

The ``move()`` method takes a directory and a file name as its arguments.
You might calculate the filename in one of the following ways::

    // use the original file name
    $file->move($directory, $file->getClientOriginalName());

    // when "webkitdirectory" upload was used
    // otherwise the value will be the same as getClientOriginalName
    // $file->move($directory, $file->getClientOriginalPath());

    // compute a random name and try to guess the extension (more secure)
    $extension = $file->guessExtension();
    if (!$extension) {
        // extension cannot be guessed
        $extension = 'bin';
    }
    $file->move($directory, rand(1, 99999).'.'.$extension);

Using the original name via ``getClientOriginalName()`` or ``getClientOriginalPath``
is not safe as it could have been manipulated by the end-user. Also, it can contain
characters that are not allowed in file names. You should sanitize the value
before using it directly.

Read :doc:`/controller/upload_file` for an example of how to manage a file
upload associated with a Doctrine entity. To validate the uploaded file, use
the :doc:`File </reference/constraints/File>` or
:doc:`Image </reference/constraints/Image>` constraints.

.. _form-file-type-guessing:

Guessing the Field from the Validation Constraints
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When the :ref:`form type guessing <form-type-guessing>` is used, a property
with a ``File`` or ``Image`` constraint is guessed as a ``FileType`` field.
Its ``accept`` HTML attribute is filled with the ``extensions`` of the
constraint (each prefixed with a dot) followed by its ``mimeTypes``, so the
browser offers the matching files first. A property with an ``All``
constraint that contains a ``File`` or ``Image`` constraint is guessed as a
``FileType`` field with the `multiple`_ option enabled::

    // src/Entity/Application.php
    use Symfony\Component\Validator\Constraints as Assert;

    class Application
    {
        #[Assert\File(extensions: ['pdf', 'docx'])]
        public mixed $resume = null;

        #[Assert\Count(max: 5)]
        #[Assert\All([new Assert\Image(extensions: ['jpg', 'png'])])]
        public array $photos = [];
    }

    // src/Form/Type/ApplicationType.php
    $builder
        ->add('resume') // <input type="file" accept=".pdf,.docx">
        ->add('photos') // <input type="file" multiple accept=".jpg,.png">
    ;

The ``accept`` attribute only helps users pick a file: the browser doesn't
enforce it, so the constraints still validate the uploaded files.

.. warning::

    Before Symfony 8.3, a property like ``$photos`` above was guessed as a
    ``CollectionType`` because of its ``Count`` constraint. If you add such a
    field with ``->add('photos', null, ['entry_type' => FileType::class])``,
    the guessed ``FileType`` doesn't define the ``entry_type`` option and an
    error is thrown. Pass ``CollectionType::class`` as the second argument
    to keep a collection of file fields.

.. versionadded:: 8.3

    Guessing the ``accept`` attribute from the ``extensions`` option and
    guessing a ``FileType`` field with the ``multiple`` option from the
    ``All`` constraint were introduced in Symfony 8.3.

Field Options
-------------

``multiple``
~~~~~~~~~~~~

**type**: ``Boolean`` **default**: ``false``

When set to true, the user will be able to upload multiple files at the same time.

Overridden Options
------------------

.. include:: /reference/forms/types/options/compound_type.rst.inc

``data_class``
~~~~~~~~~~~~~~

**type**: ``string`` **default**: :class:`Symfony\\Component\\HttpFoundation\\File\\File`

This option sets the appropriate file-related data mapper to be used by the type.

``empty_data``
~~~~~~~~~~~~~~

**type**: ``mixed`` **default**: ``null``

This option determines what value the field will return when the submitted
value is empty.

.. include:: /reference/forms/types/options/invalid_message.rst.inc

Inherited Options
-----------------

These options inherit from the :doc:`FormType </reference/forms/types/form>`:

.. include:: /reference/forms/types/options/attr.rst.inc

.. include:: /reference/forms/types/options/disabled.rst.inc

.. include:: /reference/forms/types/options/error_bubbling.rst.inc

.. include:: /reference/forms/types/options/error_mapping.rst.inc

.. include:: /reference/forms/types/options/help.rst.inc

.. include:: /reference/forms/types/options/help_attr.rst.inc

.. include:: /reference/forms/types/options/help_html.rst.inc

.. include:: /reference/forms/types/options/label.rst.inc

.. include:: /reference/forms/types/options/label_attr.rst.inc

.. include:: /reference/forms/types/options/label_html.rst.inc

.. include:: /reference/forms/types/options/label_format.rst.inc

.. include:: /reference/forms/types/options/mapped.rst.inc

.. include:: /reference/forms/types/options/required.rst.inc

.. include:: /reference/forms/types/options/row_attr.rst.inc

Form Variables
--------------

========  ==========  ===============================================================================
Variable  Type        Usage
========  ==========  ===============================================================================
``type``  ``string``  The type variable is set to ``file``, in order to render as a file input field.
========  ==========  ===============================================================================
