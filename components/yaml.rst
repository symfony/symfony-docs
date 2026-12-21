The Yaml Component
==================

The Symfony Yaml component loads and dumps YAML files. It parses YAML strings
into PHP arrays and can also convert PHP arrays back into YAML strings.

`YAML`_, *YAML Ain't Markup Language*, is a human-friendly data serialization
language for all programming languages. It is a popular format for configuration
files, balancing readability with advanced features.

.. tip::

    Learn more about :doc:`YAML specifications </reference/formats/yaml>`.

Installation
------------

.. code-block:: terminal

    $ composer require symfony/yaml

.. include:: /components/require_autoload.rst.inc

Why?
----

Fast
~~~~

One of the goals of Symfony Yaml is to find the right balance between speed and
features. It supports just the needed features to handle configuration files.
Notable lacking features are: document directives, multi-line quoted messages,
compact block collections and multi-document files.

Real Parser
~~~~~~~~~~~

It supports a real parser and is able to parse a large subset of the YAML
specification, for all your configuration needs. It also means that the parser
is pretty robust, easy to understand, and simple enough to extend.

Clear Error Messages
~~~~~~~~~~~~~~~~~~~~

Whenever you have a syntax problem with your YAML files, the library outputs a
helpful message with the filename and the line number where the problem
occurred. This makes debugging a lot easier.

Dump Support
~~~~~~~~~~~~

It is also able to dump PHP arrays to YAML with object support, and inline
level configuration for pretty outputs.

Types Support
~~~~~~~~~~~~~

It supports most of the YAML built-in types like dates, integers, octal numbers,
booleans, and much more...

Full Merge Key Support
~~~~~~~~~~~~~~~~~~~~~~

Full support for references, aliases, and full merge key. Don't repeat
yourself by referencing common configuration bits.

.. _using-the-symfony2-yaml-component:

Using the Symfony YAML Component
--------------------------------

The Symfony Yaml component consists of two main classes:
one parses YAML strings (:class:`Symfony\\Component\\Yaml\\Parser`), and the
other dumps a PHP array to a YAML string
(:class:`Symfony\\Component\\Yaml\\Dumper`).

On top of these two classes, the :class:`Symfony\\Component\\Yaml\\Yaml` class
acts as a thin wrapper that simplifies common uses.

Reading YAML Contents
~~~~~~~~~~~~~~~~~~~~~

The :method:`Symfony\\Component\\Yaml\\Yaml::parse` method parses a YAML
string and converts it to a PHP array::

    use Symfony\Component\Yaml\Yaml;

    $value = Yaml::parse("foo: bar");
    // $value = ['foo' => 'bar']

If an error occurs during parsing, the parser throws a
:class:`Symfony\\Component\\Yaml\\Exception\\ParseException` exception
indicating the error type and the line in the original YAML string where the
error occurred::

    use Symfony\Component\Yaml\Exception\ParseException;

    try {
        $value = Yaml::parse('...');
    } catch (ParseException $exception) {
        printf('Unable to parse the YAML string: %s', $exception->getMessage());
    }

Reading YAML Files
~~~~~~~~~~~~~~~~~~

The :method:`Symfony\\Component\\Yaml\\Yaml::parseFile` method parses the YAML
contents of the given file path and converts them to a PHP value::

    use Symfony\Component\Yaml\Yaml;

    $value = Yaml::parseFile('/path/to/file.yaml');

If an error occurs during parsing, the parser throws a ``ParseException`` exception.

.. _components-yaml-dump:

Writing YAML Files
~~~~~~~~~~~~~~~~~~

The :method:`Symfony\\Component\\Yaml\\Yaml::dump` method dumps any PHP
array to its YAML representation::

    use Symfony\Component\Yaml\Yaml;

    $array = [
        'foo' => 'bar',
        'bar' => ['foo' => 'bar', 'bar' => 'baz'],
    ];

    $yaml = Yaml::dump($array);

    file_put_contents('/path/to/file.yaml', $yaml);

If an error occurs during the dump, the dumper throws a
:class:`Symfony\\Component\\Yaml\\Exception\\DumpException` exception.

.. _array-expansion-and-inlining:

Expanded and Inlined Arrays
...........................

The YAML format supports two kinds of representation for arrays: the expanded
one and the inline one. By default, the dumper uses the expanded
representation:

.. code-block:: yaml

    foo: bar
    bar:
        foo: bar
        bar: baz

The second argument of the :method:`Symfony\\Component\\Yaml\\Yaml::dump`
method customizes the level at which the output switches from the expanded
representation to the inline one::

    echo Yaml::dump($array, 1);

.. code-block:: yaml

    foo: bar
    bar: { foo: bar, bar: baz }

.. code-block:: php

    echo Yaml::dump($array, 2);

.. code-block:: yaml

    foo: bar
    bar:
        foo: bar
        bar: baz

Indentation
...........

By default, the YAML component will use 4 spaces for indentation. This can be
changed using the third argument as follows::

    // uses 8 spaces for indentation
    echo Yaml::dump($array, 2, 8);

.. code-block:: yaml

    foo: bar
    bar:
            foo: bar
            bar: baz

Numeric Literals
................

Long numeric literals, whether integer, float or hexadecimal, are known for
their poor readability in code and configuration files. That's why YAML files
allow adding underscores to improve their readability:

.. code-block:: yaml

    parameters:
        credit_card_number: 1234_5678_9012_3456
        long_number: 10_000_000_000
        pi: 3.14159_26535_89793
        hex_words: 0x_CAFE_F00D

During the parsing of the YAML contents, all the ``_`` characters are removed
from the numeric literal contents, so there is no limit to the number of
underscores you can include or the way you group contents.

Parsing Untrusted YAML
~~~~~~~~~~~~~~~~~~~~~~

`YAML anchors`_ or aliases let one node reference another (``&anchor`` and ``*anchor``).
When a malicious document chains aliases that point at nested collections,
resolving them produces exponential memory growth and can exhaust the
process. If your application does not rely on aliases or merge keys, reject
them outright with the ``PARSE_EXCEPTION_ON_ALIAS`` flag::

    use Symfony\Component\Yaml\Yaml;

    $yaml = <<<'YAML'
        defaults: &defaults { retries: 3 }
        service: *defaults
        YAML;

    Yaml::parse($yaml, Yaml::PARSE_EXCEPTION_ON_ALIAS); // throws an exception

If your application does rely on aliases, the parser enforces two limits
by default: at most 128 nesting levels and at most 128 collection alias
resolutions per document. You can tune both with the optional arguments
of ``Yaml::parse()`` and ``Yaml::parseFile()``::

    use Symfony\Component\Yaml\Yaml;

    // maxNestingLevel: 200
    // maxAliasesForCollections: 64
    $value = Yaml::parse($yaml, 0, 200, 64);

The same arguments are available on the
:class:`Symfony\\Component\\Yaml\\Parser` constructor when you instantiate
the parser yourself.

.. danger::

    These limits make malicious documents harder to weaponize, but they
    are not a substitute for validating and constraining input received
    from untrusted sources.

.. _yaml-flags:

Advanced Usage: Flags
---------------------

.. _objects-for-mappings:

Object Parsing and Dumping
~~~~~~~~~~~~~~~~~~~~~~~~~~

You can dump objects by using the ``DUMP_OBJECT`` flag::

    $object = new \stdClass();
    $object->foo = 'bar';

    $dumped = Yaml::dump($object, 2, 4, Yaml::DUMP_OBJECT);
    // !php/object 'O:8:"stdClass":1:{s:5:"foo";s:7:"bar";}'

And parse them by using the ``PARSE_OBJECT`` flag::

    $parsed = Yaml::parse($dumped, Yaml::PARSE_OBJECT);
    var_dump(is_object($parsed)); // true
    echo $parsed->foo; // bar

The YAML component uses PHP's ``serialize()`` method to generate a string
representation of the object.

.. danger::

    Object serialization is specific to this implementation; other PHP YAML
    parsers will likely not recognize the ``php/object`` tag and non-PHP
    implementations certainly won't - use with discretion!

.. danger::

    Parsing ``!php/object`` tags uses PHP deserialization internally. Never
    enable ``PARSE_OBJECT`` for untrusted YAML contents.

Parsing and Dumping Objects as Maps
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

You can dump objects as Yaml maps by using the ``DUMP_OBJECT_AS_MAP`` flag::

    $object = new \stdClass();
    $object->foo = 'bar';

    $dumped = Yaml::dump(['data' => $object], 2, 4, Yaml::DUMP_OBJECT_AS_MAP);
    // $dumped = "data:\n    foo: bar"

And parse them by using the ``PARSE_OBJECT_FOR_MAP`` flag::

    $parsed = Yaml::parse($dumped, Yaml::PARSE_OBJECT_FOR_MAP);
    var_dump(is_object($parsed)); // true
    var_dump(is_object($parsed->data)); // true
    echo $parsed->data->foo; // bar

The YAML component uses PHP's ``(array)`` casting to generate a string
representation of the object as a map.

.. _invalid-types-and-object-serialization:

Handling Invalid Types
~~~~~~~~~~~~~~~~~~~~~~

By default, the parser will encode invalid types as ``null``. You can make the
parser throw exceptions by using the ``PARSE_EXCEPTION_ON_INVALID_TYPE``
flag::

    $yaml = '!php/object \'O:8:"stdClass":1:{s:5:"foo";s:7:"bar";}\'';
    Yaml::parse($yaml, Yaml::PARSE_EXCEPTION_ON_INVALID_TYPE); // throws an exception

Similarly you can use ``DUMP_EXCEPTION_ON_INVALID_TYPE`` when dumping::

    $data = new \stdClass(); // by default objects are invalid.
    Yaml::dump($data, 2, 4, Yaml::DUMP_EXCEPTION_ON_INVALID_TYPE); // throws an exception

Date Handling
~~~~~~~~~~~~~

By default, the YAML parser will convert unquoted strings which look like a
date or a date-time into a Unix timestamp; for example ``2016-05-27`` or
``2016-05-27T02:59:43.1Z`` (`ISO-8601`_)::

    Yaml::parse('2016-05-27'); // 1464307200

You can make it convert to a ``DateTime`` instance by using the ``PARSE_DATETIME``
flag::

    $date = Yaml::parse('2016-05-27', Yaml::PARSE_DATETIME);
    var_dump($date::class); // DateTime

To keep these values exactly as they are written, use the
``PARSE_DATETIME_AS_STRING`` flag. This is useful when parsing documents that
you don't control and whose dates must be treated as strings (e.g. OpenAPI
documents)::

    $yaml = <<<'YAML'
    published_at: 2016-05-27
    updated_at: 2016-05-27 02:59:43
    2016-05-28: Release day
    YAML;

    Yaml::parse($yaml);
    // [
    //     'published_at' => 1464307200,
    //     'updated_at' => 1464317983,
    //     1464393600 => 'Release day',
    // ]

    // the flag applies to both mapping keys and values
    Yaml::parse($yaml, Yaml::PARSE_DATETIME_AS_STRING);
    // [
    //     'published_at' => '2016-05-27',
    //     'updated_at' => '2016-05-27 02:59:43',
    //     '2016-05-28' => 'Release day',
    // ]

This flag doesn't validate the values as dates (e.g. ``2016-02-30`` is returned
as ``'2016-02-30'``) and it can't be combined with the ``PARSE_DATETIME`` flag.

.. versionadded:: 8.3

    The ``PARSE_DATETIME_AS_STRING`` flag was introduced in Symfony 8.3.

Dumping Multi-line Literal Blocks
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

In YAML, multiple lines can be represented as literal blocks. By default, the
dumper will encode multiple lines as an inline string::

    $string = ["string" => "Multiple\nLine\nString"];
    $yaml = Yaml::dump($string);
    echo $yaml; // string: "Multiple\nLine\nString"

You can make it use a literal block with the ``DUMP_MULTI_LINE_LITERAL_BLOCK``
flag::

    $string = ["string" => "Multiple\nLine\nString"];
    $yaml = Yaml::dump($string, 2, 4, Yaml::DUMP_MULTI_LINE_LITERAL_BLOCK);
    echo $yaml;
    //  string: |
    //       Multiple
    //       Line
    //       String

Parsing PHP Constants
~~~~~~~~~~~~~~~~~~~~~

By default, the YAML parser treats the PHP constants included in the contents as
regular strings. Use the ``PARSE_CONSTANT`` flag and the special ``!php/const``
syntax to parse them as proper PHP constants::

    $yaml = '{ foo: PHP_INT_SIZE, bar: !php/const PHP_INT_SIZE }';
    $parameters = Yaml::parse($yaml, Yaml::PARSE_CONSTANT);
    // $parameters = ['foo' => 'PHP_INT_SIZE', 'bar' => 8];

.. warning::

    Enabling ``PARSE_CONSTANT`` allows YAML contents to resolve arbitrary PHP
    constants and enum cases. Only enable it for trusted input.

Parsing PHP Enumerations
~~~~~~~~~~~~~~~~~~~~~~~~

The YAML parser supports `PHP enumerations`_, both unit and backed enums.
By default, they are parsed as regular strings. Use the ``PARSE_CONSTANT`` flag
and the special ``!php/enum`` syntax to parse them as proper PHP enums::

    enum FooEnum: string
    {
        case Foo = 'foo';
        case Bar = 'bar';
    }

    // ...

    $yaml = '{ foo: FooEnum::Foo, bar: !php/enum FooEnum::Foo }';
    $parameters = Yaml::parse($yaml, Yaml::PARSE_CONSTANT);
    // the value of the 'foo' key is a string because it missed the `!php/enum` syntax
    // $parameters = ['foo' => 'FooEnum::Foo', 'bar' => FooEnum::Foo];

    $yaml = '{ foo: FooEnum::Foo, bar: !php/enum FooEnum::Foo->value }';
    $parameters = Yaml::parse($yaml, Yaml::PARSE_CONSTANT);
    // the value of the 'foo' key is a string because it missed the `!php/enum` syntax
    // $parameters = ['foo' => 'FooEnum::Foo', 'bar' => 'foo'];

You can also use ``!php/enum`` to get all the enumeration cases by only
giving the enumeration FQCN::

    enum FooEnum: string
    {
        case Foo = 'foo';
        case Bar = 'bar';
    }

    // ...

    $yaml = '{ bar: !php/enum FooEnum }';
    $parameters = Yaml::parse($yaml, Yaml::PARSE_CONSTANT);
    // $parameters = ['bar' => ['foo', 'bar']];

Parsing and Dumping of Binary Data
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Non-UTF-8 encoded strings are dumped as base64 encoded data::

    $imageContents = file_get_contents(__DIR__.'/images/logo.png');

    $dumped = Yaml::dump(['logo' => $imageContents]);
    // logo: !!binary iVBORw0KGgoAAAANSUhEUgAAA6oAAADqCAY...

Binary data is automatically parsed if it includes the ``!!binary`` YAML tag::

    $dumped = 'logo: !!binary iVBORw0KGgoAAAANSUhEUgAAA6oAAADqCAY...';
    $parsed = Yaml::parse($dumped);
    $imageContents = $parsed['logo'];

Parsing and Dumping Custom Tags
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

In addition to the built-in support for tags like ``!php/const`` and
``!!binary``, you can define your own custom YAML tags and parse them with the
``PARSE_CUSTOM_TAGS`` flag::

    $data = "!my_tag { foo: bar }";
    $parsed = Yaml::parse($data, Yaml::PARSE_CUSTOM_TAGS);
    // $parsed = Symfony\Component\Yaml\Tag\TaggedValue('my_tag', ['foo' => 'bar']);
    $tagName = $parsed->getTag();    // $tagName = 'my_tag'
    $tagValue = $parsed->getValue(); // $tagValue = ['foo' => 'bar']

If the contents to dump contain :class:`Symfony\\Component\\Yaml\\Tag\\TaggedValue`
objects, they are automatically transformed into YAML tags::

    use Symfony\Component\Yaml\Tag\TaggedValue;

    $data = new TaggedValue('my_tag', ['foo' => 'bar']);
    $dumped = Yaml::dump($data);
    // $dumped = '!my_tag { foo: bar }'

The parser also accepts documents whose root node is a block scalar, tagged or
not. This lets you parse back a tagged multi-line string dumped with the
``DUMP_MULTI_LINE_LITERAL_BLOCK`` flag::

    $data = new TaggedValue('my_tag', "first line\nsecond line\n");
    $dumped = Yaml::dump($data, 2, 4, Yaml::DUMP_MULTI_LINE_LITERAL_BLOCK);
    // $dumped = "!my_tag |\n    first line\n    second line\n"

    $parsed = Yaml::parse($dumped, Yaml::PARSE_CUSTOM_TAGS);
    // $parsed = TaggedValue('my_tag', "first line\nsecond line\n")

.. versionadded:: 8.2

    Support for parsing a block scalar as the root node of a document was
    introduced in Symfony 8.2.

Dumping Null Values
~~~~~~~~~~~~~~~~~~~

The official YAML specification uses both ``null`` and ``~`` to represent null
values. This component uses ``null`` by default when dumping null values but
you can dump them as ``~`` with the ``DUMP_NULL_AS_TILDE`` flag::

    $dumped = Yaml::dump(['foo' => null]);
    // foo: null

    $dumped = Yaml::dump(['foo' => null], 2, 4, Yaml::DUMP_NULL_AS_TILDE);
    // foo: ~

Another valid representation of the ``null`` value is an empty string. You can
use the ``DUMP_NULL_AS_EMPTY`` flag to dump null values as empty strings::

    $dumped = Yaml::dump(['foo' => null], 2, 4, Yaml::DUMP_NULL_AS_EMPTY);
    // foo:

Dumping Numeric Keys as Strings
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

By default, digit-only array keys are dumped as integers. You can use the
``DUMP_NUMERIC_KEY_AS_STRING`` flag if you want to dump them as strings::

    $dumped = Yaml::dump([200 => 'foo']);
    // 200: foo

    $dumped = Yaml::dump([200 => 'foo'], 2, 4, Yaml::DUMP_NUMERIC_KEY_AS_STRING);
    // '200': foo

Dumping Double Quotes on Values
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

By default, only unsafe string values are enclosed in double quotes (for example,
if they are reserved words or contain newlines and spaces). Use the
``DUMP_FORCE_DOUBLE_QUOTES_ON_VALUES`` flag to add double quotes to all string values::

    $dumped = Yaml::dump([
        'foo' => 'bar', 'some foo' => 'some bar', 'x' => 3.14, 'y' => true, 'z' => null,
    ]);
    // foo: bar, 'some foo': 'some bar', x: 3.14, 'y': true, z: null

    $dumped = Yaml::dump([
        'foo' => 'bar', 'some foo' => 'some bar', 'x' => 3.14, 'y' => true, 'z' => null,
    ], 2, 4, Yaml::DUMP_FORCE_DOUBLE_QUOTES_ON_VALUES);
    // "foo": "bar", "some foo": "some bar", "x": 3.14, "y": true, "z": null

Dumping Collections of Maps
~~~~~~~~~~~~~~~~~~~~~~~~~~~

When the YAML component dumps collections of maps, it uses a hyphen on a separate
line as a delimiter:

.. code-block:: yaml

    planets:
      -
        name: Mercury
        distance: 57910000
      -
        name: Jupiter
        distance: 778500000

To produce a more compact output where the delimiter is included within the map,
use the ``Yaml::DUMP_COMPACT_NESTED_MAPPING`` flag:

.. code-block:: yaml

    planets:
      - name: Mercury
        distance: 57910000
      - name: Jupiter
        distance: 778500000

Syntax Validation
~~~~~~~~~~~~~~~~~

The syntax of YAML contents can be validated through the CLI using the
:class:`Symfony\\Component\\Yaml\\Command\\LintCommand` command.

First, install the Console component:

.. code-block:: terminal

    $ composer require symfony/console

Create a console application with ``lint:yaml`` as its only command::

    // lint.php
    use Symfony\Component\Console\Application;
    use Symfony\Component\Yaml\Command\LintCommand;

    new Application('yaml/lint')
        ->addCommand(new LintCommand())
        ->getApplication()
        ->setDefaultCommand('lint:yaml', true)
        ->run();

Then, execute the script for validating contents:

.. code-block:: terminal

    # validates a single file
    $ php lint.php path/to/file.yaml

    # or validates multiple files
    $ php lint.php path/to/file1.yaml path/to/file2.yaml

    # or all the files in a directory
    $ php lint.php path/to/directory

    # or all the files in multiple directories
    $ php lint.php path/to/directory1 path/to/directory2

    # or contents passed to STDIN
    $ cat path/to/file.yaml | php lint.php

    # you can also exclude one or more files from linting
    $ php lint.php path/to/directory --exclude=path/to/directory/foo.yaml --exclude=path/to/directory/bar.yaml

The result is written to STDOUT and uses a plain text format by default.
Add the ``--format`` option to get the output in JSON format:

.. code-block:: terminal

    $ php lint.php path/to/file.yaml --format=json

.. tip::

    The linting command will also report any deprecations in the checked
    YAML files. This may for example be useful for recognizing deprecations of
    contents of YAML files during automated tests.

Schema Validation
~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The validation of YAML files against a JSON Schema was introduced in
    Symfony 8.2.

Besides checking the syntax, the linter validates the contents of the files
against a `JSON Schema`_. This validation requires the ``opis/json-schema``
library. If it's not installed, the linter only checks the syntax:

.. code-block:: terminal

    $ composer require opis/json-schema

By default, the linter validates each file against the schema declared in the
file itself:

.. code-block:: terminal

    # validate each file against the schema declared in the file itself
    $ php lint.php path/to/directory

    # validate all files against the given schema
    $ php lint.php path/to/directory --schema=path/to/schema.json

    # only check the syntax, without validating the contents
    $ php lint.php path/to/directory --no-check-schema

    # add the -v option to display the schema used for each file
    $ php lint.php path/to/directory -v

A file declares its schema in a comment placed before any YAML content. This is
the same header used by editors that support the `YAML language server`_:

.. code-block:: yaml

    # yaml-language-server: $schema=path/to/schema.json

    some_config:
        # ...

The shorter ``# $schema: path/to/schema.json`` header also works. Relative paths
are resolved from the directory of the linted file and remote schemas (URLs) are
not supported. Encode spaces in paths as ``%20`` (e.g.
``path/to/my%20schema.json``). Set the schema to ``none`` (e.g.
``# $schema: none``) to skip the validation of a file. Files that don't declare
a schema are reported as valid.

The linter skips the schemas that it can't load (e.g. missing files or remote
URLs). Add the ``--check-schema`` option to make the validation mandatory. Then,
the command fails if the ``opis/json-schema`` library is not installed or if a
schema can't be loaded. The ``--schema`` option also makes the validation
mandatory, so you can't combine it with the ``--no-check-schema`` option.

In Symfony applications, the ``lint:yaml`` command also knows the schemas of the
config files that follow the Symfony conventions, so they don't need a header:

.. code-block:: terminal

    $ php bin/console lint:yaml config/

Files in ``config/packages/`` are validated against ``config/schema.json``, a
file that Symfony generates in debug mode with the config options of all
installed bundles. Routing, service, serializer and validator config files are
validated against the schema of their component, even when they are stored
inside bundles. The rest of the files are reported as valid. Files that only
contain comments are not validated.

.. _`YAML`: https://yaml.org/
.. _`ISO-8601`: https://www.iso.org/iso-8601-date-and-time-format.html
.. _`PHP enumerations`: https://www.php.net/manual/en/language.types.enumerations.php
.. _`YAML anchors`: https://yaml.org/spec/1.2.2/#692-node-anchors
.. _`JSON Schema`: https://json-schema.org/
.. _`YAML language server`: https://github.com/redhat-developer/yaml-language-server
