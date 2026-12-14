Expression Language
===================

.. _how-can-the-expression-engine-help-me:

Applications often need to define some logic in places where PHP code can't be
used or is not safe to use: an access rule in the security configuration, the
condition of a validation constraint, a discount rule stored in the database
and editable by non-developers. The ExpressionLanguage component was created
for these use cases. It provides an engine that can compile and evaluate
**expressions**: one-liners that return a value (mostly, but not limited to,
Booleans) using a syntax similar to PHP and Twig.

Symfony itself uses expressions in many features, such as :doc:`security rules
</security/expressions>`, :ref:`route matching conditions
<routing-matching-expressions>`, the :doc:`Expression validation constraint
</reference/constraints/Expression>`, :ref:`service container configuration
<services-expressions>` and :ref:`workflow transition guards
<workflow-blocking-transitions>`.

In your own applications, the ExpressionLanguage component is a perfect
candidate for the foundation of a *business rule engine*. The idea is to let
non-developers of a website configure things in a dynamic way without using
PHP and without introducing security problems:

.. _component-expression-language-examples:

.. code-block:: text

    # Get the special price if
    user.getGroup() in ['good_customers', 'collaborator']

    # Promote article to the homepage when
    article.commentCount > 100 and article.category not in ["misc"]

    # Send an alert when
    product.stock < 15

Expressions can be seen as a very restricted PHP sandbox and are less vulnerable
to external injections because you must explicitly declare which variables and
:ref:`constants <expression-language-constants>` are available in an expression
(but you should still sanitize any data given by end users and passed to
expressions).

Installation
------------

.. code-block:: terminal

    $ composer require symfony/expression-language

.. include:: /components/require_autoload.rst.inc

Usage
-----

The ExpressionLanguage component can compile and evaluate expressions.
Expressions are one-liners that often return a Boolean, which can be used
by the code executing the expression in an ``if`` statement. A simple example
of an expression is ``1 + 2``. You can also use more complicated expressions,
such as ``someArray[3].someMethod('bar')``.

The component provides 2 ways to work with expressions:

* **evaluation**: the expression is evaluated without being compiled to PHP;
* **compile**: the expression is compiled to PHP, so it can be cached and
  evaluated.

The main class of the component is
:class:`Symfony\\Component\\ExpressionLanguage\\ExpressionLanguage`::

    use Symfony\Component\ExpressionLanguage\ExpressionLanguage;

    $expressionLanguage = new ExpressionLanguage();

    var_dump($expressionLanguage->evaluate('1 + 2')); // displays 3

    var_dump($expressionLanguage->compile('1 + 2')); // displays (1 + 2)

.. tip::

    See :doc:`/reference/formats/expression_language` to learn the syntax of
    the ExpressionLanguage component.

Passing in Variables
--------------------

You can also pass variables into the expression, which can be of any valid
PHP type (including objects)::

    use Symfony\Component\ExpressionLanguage\ExpressionLanguage;

    $expressionLanguage = new ExpressionLanguage();

    class Apple
    {
        public string $variety;
    }

    $apple = new Apple();
    $apple->variety = 'Honeycrisp';

    var_dump($expressionLanguage->evaluate(
        'fruit.variety',
        [
            'fruit' => $apple,
        ]
    )); // displays "Honeycrisp"

When using this component inside a Symfony application, certain objects and
variables are automatically injected by Symfony so you can use them in your
expressions (e.g. the request, the current user, etc.):

* :doc:`Variables available in security expressions </security/expressions>`;
* :ref:`Variables available in service container expressions <services-expressions>`;
* :ref:`Variables available in routing expressions <routing-matching-expressions>`.

.. _expression-language-constants:

Limiting Access to Constants
----------------------------

The ``constant()`` and ``enum()`` functions can read any PHP constant and enum
case of your application. When expressions come from end users, this lets them
read sensitive values stored in constants (e.g. passwords or API keys). Register
a :class:`Symfony\\Component\\ExpressionLanguage\\ConstantFunctionProvider` to
list the only constants that these functions can read::

    use Symfony\Component\ExpressionLanguage\ConstantFunctionProvider;
    use Symfony\Component\ExpressionLanguage\ExpressionLanguage;

    $expressionLanguage = new ExpressionLanguage(null, [
        new ConstantFunctionProvider([
            // a single global constant
            'PHP_EOL',
            // the constants of this class whose name starts with ROLE_
            'App\Security\Roles::ROLE_*',
            // the constants and enum cases of all classes and enums defined
            // in this namespace and its sub-namespaces
            'App\Enum\*::*',
        ]),
    ]);

    // returns App\Enum\Suit::Hearts
    $expressionLanguage->evaluate('enum("App\\\\Enum\\\\Suit::Hearts")');

    // throws an exception: Constant "DB_PASSWORD" is not allowed.
    $expressionLanguage->evaluate('constant("DB_PASSWORD")');

In each entry, ``*`` matches any sequence of characters except ``::``. Names
are case-sensitive, and ``self::``, ``static::`` and ``parent::`` are never
allowed because their meaning depends on where the expression runs. Use
``['*', '*::*']`` to allow all global constants, class constants and enum cases.

The expressions evaluated by Symfony itself (security, routing, validation,
service container, etc.) can read all constants.

.. versionadded:: 8.2

    The ``ConstantFunctionProvider`` class was introduced in Symfony 8.2.

.. deprecated:: 8.2

    Using the ``constant()`` and ``enum()`` functions without registering a
    ``ConstantFunctionProvider`` was deprecated in Symfony 8.2.

Parsing Expressions
-------------------

The :method:`Symfony\\Component\\ExpressionLanguage\\ExpressionLanguage::parse`
method returns a :class:`Symfony\\Component\\ExpressionLanguage\\ParsedExpression`
instance that can be used to inspect and manipulate the expression::

    use Symfony\Component\ExpressionLanguage\ExpressionLanguage;

    $expressionLanguage = new ExpressionLanguage();

    var_dump($expressionLanguage->parse('1 + 2', []));
    // displays the AST nodes of the expression which can be
    // inspected and manipulated

Linting Expressions
-------------------

.. versionadded:: 8.2

    The ``lint:expressions`` command was introduced in Symfony 8.2.

Expressions are stored as strings, so their errors only show up when they are
evaluated. In a Symfony application, run the ``lint:expressions`` command to
find these errors in advance. It checks the expressions defined in controller
attributes (e.g. ``#[IsGranted]``, ``#[IsCsrfTokenValid]`` and ``#[Cache]``)
and in the configuration (e.g. the :ref:`allow_if <security-allow-if>` option
of ``access_control`` and the ``guard`` option of workflow transitions):

.. code-block:: terminal

    $ php bin/console lint:expressions
      ERROR  in security.access_control
      >> Variable "usr" is not valid around position 1 for expression `usr.id == 1`. Did you mean "user"?

     [ERROR] Found 1 error while linting 2 expressions.

Each expression is linted with the same expression language that evaluates it.
That's why the command always reports unknown functions, but it only reports
unknown variables when that expression language knows which variables are
available.

The command requires the debug mode to be enabled. It returns a non-zero exit
code when some expression is not valid, so you can run it in your continuous
integration pipeline along with the other ``lint:*`` commands.

Use the ``--format`` option to change the output of the command:

.. code-block:: terminal

    # outputs the results as JSON, so you can process them in a script
    $ php bin/console lint:expressions --format=json

    # adds GitHub annotations for the errors to the default text output
    $ php bin/console lint:expressions --format=github

When running the command inside `GitHub Actions`_, the ``github`` format is used
by default. Use ``--format=txt`` to disable the annotations.

.. versionadded:: 8.3

    The ``--format`` option was introduced in Symfony 8.3.

When using the ExpressionLanguage component as a standalone library, call the
:method:`Symfony\\Component\\ExpressionLanguage\\ExpressionLanguage::lint`
method instead. It throws a :class:`Symfony\\Component\\ExpressionLanguage\\SyntaxError`
if the expression is not valid::

    use Symfony\Component\ExpressionLanguage\ExpressionLanguage;

    $expressionLanguage = new ExpressionLanguage();

    $expressionLanguage->lint('1 + 2', []); // doesn't throw anything

    $expressionLanguage->lint('1 + a', []);
    // throws a SyntaxError exception:
    // "Variable "a" is not valid around position 5 for expression `1 + a`."

The behavior of the ``parse()`` and ``lint()`` methods can be configured with
some flags defined in the
:class:`Symfony\\Component\\ExpressionLanguage\\Parser` class:

* ``IGNORE_UNKNOWN_VARIABLES``: don't throw an exception if a variable is not
  defined in the expression;
* ``IGNORE_UNKNOWN_FUNCTIONS``: don't throw an exception if a function is not
  defined in the expression.

This is how you can use these flags::

    use Symfony\Component\ExpressionLanguage\ExpressionLanguage;
    use Symfony\Component\ExpressionLanguage\Parser;

    $expressionLanguage = new ExpressionLanguage();

    // does not throw a SyntaxError because the unknown variables and functions are ignored
    $expressionLanguage->lint('unknown_var + unknown_function()', [], Parser::IGNORE_UNKNOWN_VARIABLES | Parser::IGNORE_UNKNOWN_FUNCTIONS);

.. _expression-language-caching:

Caching
-------

The ExpressionLanguage component provides a
:method:`Symfony\\Component\\ExpressionLanguage\\ExpressionLanguage::compile`
method to be able to cache the expressions in plain PHP. But internally, the
component also caches the parsed expressions, so duplicated expressions can be
compiled/evaluated faster.

The Workflow
~~~~~~~~~~~~

Both :method:`Symfony\\Component\\ExpressionLanguage\\ExpressionLanguage::evaluate`
and ``compile()`` need to do some things before each can provide the return
values. For ``evaluate()``, this overhead is even bigger.

Both methods need to tokenize and parse the expression. This is done by the
:method:`Symfony\\Component\\ExpressionLanguage\\ExpressionLanguage::parse`
method. It returns a :class:`Symfony\\Component\\ExpressionLanguage\\ParsedExpression`.
Now, the ``compile()`` method only returns the string conversion of this object.
The ``evaluate()`` method needs to loop through the "nodes" (pieces of an
expression saved in the ``ParsedExpression``) and evaluate them dynamically.

To save time, the ``ExpressionLanguage`` caches the ``ParsedExpression`` so
it can skip the tokenization and parsing steps with duplicate expressions. The
caching is done by a PSR-6 `CacheItemPoolInterface`_ instance (by default, it
uses an :class:`Symfony\\Component\\Cache\\Adapter\\ArrayAdapter`). You can
customize this by creating a custom cache pool or using one of the available
ones and injecting this using the constructor::

    use Symfony\Component\Cache\Adapter\RedisAdapter;
    use Symfony\Component\ExpressionLanguage\ExpressionLanguage;

    $cache = new RedisAdapter(...);
    $expressionLanguage = new ExpressionLanguage($cache);

.. seealso::

    See the :doc:`/cache` documentation for more information about
    available cache adapters.

Using Parsed and Serialized Expressions
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Both ``evaluate()`` and ``compile()`` can handle ``ParsedExpression`` and
``SerializedParsedExpression``::

    // ...

    // the parse() method returns a ParsedExpression
    $expression = $expressionLanguage->parse('1 + 4', []);

    var_dump($expressionLanguage->evaluate($expression)); // prints 5

.. code-block:: php

    use Symfony\Component\ExpressionLanguage\SerializedParsedExpression;
    // ...

    $expression = new SerializedParsedExpression(
        '1 + 4',
        serialize($expressionLanguage->parse('1 + 4', [])->getNodes())
    );

    var_dump($expressionLanguage->evaluate($expression)); // prints 5

.. _expression-language-ast:

AST Dumping and Editing
-----------------------

It's difficult to manipulate or inspect the expressions created with the ExpressionLanguage
component, because the expressions are plain strings. A better approach is to
turn those expressions into an AST. In computer science, `AST`_ (*Abstract
Syntax Tree*) is *"a tree representation of the structure of source code written
in a programming language"*. In Symfony, an ExpressionLanguage AST is a set of
nodes that contain PHP classes representing the given expression.

Dumping the AST
~~~~~~~~~~~~~~~

Call the :method:`Symfony\\Component\\ExpressionLanguage\\ExpressionLanguage::getNodes`
method after parsing any expression to get its AST::

    use Symfony\Component\ExpressionLanguage\ExpressionLanguage;

    $ast = new ExpressionLanguage()
        ->parse('1 + 2', [])
        ->getNodes()
    ;

    // dump the AST nodes for inspection
    var_dump($ast);

    // dump the AST nodes as a string representation
    $astAsString = $ast->dump();

Manipulating the AST
~~~~~~~~~~~~~~~~~~~~

The nodes of the AST can also be dumped into a PHP array of nodes to allow
manipulating them. Call the :method:`Symfony\\Component\\ExpressionLanguage\\ExpressionLanguage::toArray`
method to turn the AST into an array::

    // ...

    $astAsArray = new ExpressionLanguage()
        ->parse('1 + 2', [])
        ->getNodes()
        ->toArray()
    ;

.. _expression-language-extending:

Extending the ExpressionLanguage
--------------------------------

The ExpressionLanguage can be extended by adding custom functions. For
instance, in the Symfony Framework, the security system has custom functions to check
the user's role.

.. note::

    If you want to learn how to use functions in an expression, read
    ":ref:`component-expression-functions`".

Registering Functions
~~~~~~~~~~~~~~~~~~~~~

Functions are registered on each specific ``ExpressionLanguage`` instance.
That means the functions can be used in any expression executed by that
instance.

To register a function, use
:method:`Symfony\\Component\\ExpressionLanguage\\ExpressionLanguage::register`.
This method has 3 arguments:

* **name** - The name of the function in an expression;
* **compiler** - A function executed when compiling an expression using the
  function;
* **evaluator** - A function executed when the expression is evaluated.

Example::

    use Symfony\Component\ExpressionLanguage\ExpressionLanguage;

    $expressionLanguage = new ExpressionLanguage();
    $expressionLanguage->register('lowercase', function ($str): string {
        return sprintf('(is_string(%1$s) ? strtolower(%1$s) : %1$s)', $str);
    }, function ($arguments, $str): string {
        if (!is_string($str)) {
            return $str;
        }

        return strtolower($str);
    });

    var_dump($expressionLanguage->evaluate('lowercase("HELLO")'));
    // this will print: hello

In addition to the custom function arguments, the **evaluator** is passed an
``arguments`` variable as its first argument, which is equal to the second
argument of ``evaluate()`` (e.g. the "values" when evaluating an expression).

.. _components-expression-language-provider:

Using Expression Providers
~~~~~~~~~~~~~~~~~~~~~~~~~~

When you use the ``ExpressionLanguage`` class in your library, you often want
to add custom functions. To do so, you can create a new expression provider by
creating a class that implements
:class:`Symfony\\Component\\ExpressionLanguage\\ExpressionFunctionProviderInterface`.

This interface requires one method:
:method:`Symfony\\Component\\ExpressionLanguage\\ExpressionFunctionProviderInterface::getFunctions`,
which returns an array of expression functions (instances of
:class:`Symfony\\Component\\ExpressionLanguage\\ExpressionFunction`) to
register::

    use Symfony\Component\ExpressionLanguage\ExpressionFunction;
    use Symfony\Component\ExpressionLanguage\ExpressionFunctionProviderInterface;

    class StringExpressionLanguageProvider implements ExpressionFunctionProviderInterface
    {
        public function getFunctions(): array
        {
            return [
                new ExpressionFunction('lowercase', function ($str): string {
                    return sprintf('(is_string(%1$s) ? strtolower(%1$s) : %1$s)', $str);
                }, function ($arguments, $str): string {
                    if (!is_string($str)) {
                        return $str;
                    }

                    return strtolower($str);
                }),
            ];
        }
    }

.. tip::

    Use the :method:`Symfony\\Component\\ExpressionLanguage\\ExpressionFunction::fromPhp`
    static method to create an expression function from a PHP function::

        ExpressionFunction::fromPhp('strtoupper');

    Namespaced functions are supported, but they require a second argument to
    define the name of the expression::

        ExpressionFunction::fromPhp('My\strtoupper', 'my_strtoupper');

You can register providers using
:method:`Symfony\\Component\\ExpressionLanguage\\ExpressionLanguage::registerProvider`
or by using the second argument of the constructor::

    use Symfony\Component\ExpressionLanguage\ExpressionLanguage;

    // using the constructor
    $expressionLanguage = new ExpressionLanguage(null, [
        new StringExpressionLanguageProvider(),
        // ...
    ]);

    // using registerProvider()
    $expressionLanguage->registerProvider(new StringExpressionLanguageProvider());

In a Symfony application, you can also add the functions of a provider to the
routing and security expressions by tagging its service with one of the
:doc:`expression language provider tags </reference/dic_tags>`.

.. tip::

    It is recommended to create your own ``ExpressionLanguage`` class in your
    library. Now you can add the extension by overriding the constructor::

        use Psr\Cache\CacheItemPoolInterface;
        use Symfony\Component\ExpressionLanguage\ExpressionLanguage as BaseExpressionLanguage;

        class ExpressionLanguage extends BaseExpressionLanguage
        {
            public function __construct(?CacheItemPoolInterface $cache = null, array $providers = [])
            {
                // prepends the default provider to let users override it
                array_unshift($providers, new StringExpressionLanguageProvider());

                parent::__construct($cache, $providers);
            }
        }

.. _`AST`: https://en.wikipedia.org/wiki/Abstract_syntax_tree
.. _`CacheItemPoolInterface`: https://github.com/php-fig/cache/blob/master/src/CacheItemPoolInterface.php
.. _`GitHub Actions`: https://docs.github.com/en/free-pro-team@latest/actions
