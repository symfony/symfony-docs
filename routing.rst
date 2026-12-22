Routing
=======

When your application receives a request, it calls a
:doc:`controller action </controller>` to generate the response. The routing
configuration defines which action to run for each incoming URL. It also
provides other useful features, like generating SEO-friendly URLs (e.g.
``/read/intro-to-symfony`` instead of ``index.php?article_id=57``).

.. _routing-creating-routes:

Creating Routes
---------------

Routes can be configured in YAML, PHP or using attributes. All formats
provide the same features and performance, so choose your favorite.
:ref:`Symfony recommends attributes <best-practice-controller-attributes>`
because it's convenient to put the route and controller in the same place.

.. _routing-route-attributes:

Creating Routes as Attributes
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

PHP attributes allow you to define routes next to the code of the
:doc:`controllers </controller>` associated with those routes. Attributes are
enabled by default in Symfony applications that use :ref:`Symfony Flex <symfony-flex>`,
so you can start using them right away.

.. note::

    If your project does not use Symfony Flex, you must enable attribute
    routing manually by creating the following configuration file:

    .. code-block:: yaml

        # config/routes.yaml
        controllers:
            resource: routing.controllers

    This tells Symfony to look for ``#[Route]`` attributes across your
    application and register both the routes and their associated controllers.

Suppose you want to define a route for the ``/blog`` URL in your application. To
do so, create a :doc:`controller class </controller>` like the following:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/BlogController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class BlogController extends AbstractController
        {
            #[Route('/blog', name: 'blog_list')]
            public function list(): Response
            {
                // ...
            }
        }

This configuration defines a route called ``blog_list`` that matches when the
user requests the ``/blog`` URL. When the match occurs, the application runs
the ``list()`` method of the ``BlogController`` class.

.. note::

    The query string of a URL is not considered when matching routes. In this
    example, URLs like ``/blog?foo=bar`` and ``/blog?foo=bar&bar=foo`` will
    also match the ``blog_list`` route. To get query string parameters as
    controller arguments, see
    :ref:`automatic mapping of the request <controller_map-request>`.

.. warning::

    If you define multiple PHP classes in the same file, Symfony only loads the
    routes of the first class, ignoring all the other routes. The route attribute
    always wins over routes defined in YAML or PHP files and Symfony will always
    load the route attribute.

The route name (``blog_list``) is not important for now, but it will be
essential later when :ref:`generating URLs <routing-generating-urls>`. You only
have to remember that each route name must be unique in the application.

Creating Routes in YAML or PHP Files
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Instead of defining routes in the controller classes, you can define them in a
separate YAML or PHP file. The main advantage is that they don't require
any extra dependency. The main drawback is that you have to work with multiple
files when checking the routing of some controller action.

The following example shows how to define in YAML or PHP a route called
``blog_list`` that associates the ``/blog`` URL with the ``list()`` action of
the ``BlogController``:

.. configuration-block::

    .. code-block:: yaml

        # config/routes.yaml
        blog_list:
            path: /blog
            # the controller value has the format 'controller_class::method_name'
            controller: App\Controller\BlogController::list

            # if the action is implemented as the __invoke() method of the
            # controller class, you can skip the '::method_name' part:
            # controller: App\Controller\BlogController

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\BlogController;

        return Routes::config([
            'blog_list' => [
                'path' => '/blog',
                // the controller value has the format [controller_class, method_name]
                'controller' => [BlogController::class, 'list'],

                // if the action is implemented as the __invoke() method of the
                // controller class, you can skip the 'method_name' part:
                // 'controller' => BlogController::class,
            ],
        ]);

.. _routing-matching-http-methods:

Matching HTTP Methods
~~~~~~~~~~~~~~~~~~~~~

By default, routes match any HTTP verb (``GET``, ``POST``, ``PUT``, etc.).
Use the ``methods`` option to restrict the verbs each route should respond to:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/BlogApiController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class BlogApiController extends AbstractController
        {
            #[Route('/api/posts/{id}', methods: ['GET', 'HEAD'])]
            public function show(int $id): Response
            {
                // ... return a JSON response with the post
            }

            #[Route('/api/posts/{id}', methods: ['PUT'])]
            public function edit(int $id): Response
            {
                // ... edit a post
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        api_post_show:
            path:       /api/posts/{id}
            controller: App\Controller\BlogApiController::show
            methods:    GET|HEAD

        api_post_edit:
            path:       /api/posts/{id}
            controller: App\Controller\BlogApiController::edit
            methods:    PUT

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\BlogApiController;

        return Routes::config([
            'api_post_show' => [
                'path' => '/api/posts/{id}',
                'controller' => [BlogApiController::class, 'show'],
                'methods' => ['GET', 'HEAD'],
            ],
            'api_post_edit' => [
                'path' => '/api/posts/{id}',
                'controller' => [BlogApiController::class, 'edit'],
                'methods' => ['PUT'],
            ],
        ]);

.. tip::

    HTML forms only support ``GET`` and ``POST`` methods. If you're calling a
    route with a different method from an HTML form, add a hidden field called
    ``_method`` with the method to use (e.g. ``<input type="hidden" name="_method" value="PUT">``).
    If you create your forms with :doc:`Symfony Forms </forms>` this is done
    automatically for you when the :ref:`framework.http_method_override <configuration-framework-http_method_override>`
    option is ``true``.

    For security, you can restrict which HTTP methods can be overridden using the
    :ref:`framework.allowed_http_method_override <configuration-framework-allowed_http_method_override>`
    option.

Matching Environments
~~~~~~~~~~~~~~~~~~~~~

Use the ``env`` option to register a route only when the current
:ref:`configuration environment <configuration-environments>` matches the
given value:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/DefaultController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class DefaultController extends AbstractController
        {
            #[Route('/tools', name: 'tools', env: 'dev')]
            public function developerTools(): Response
            {
                // ...
            }

            // You can also pass an array of environments
            #[Route('/tools', name: 'tools', env: ['dev', 'test'])]
            public function developerTools(): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        when@dev:
            tools:
                path: /tools
                controller: App\Controller\DefaultController::developerTools

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\DefaultController;

        return Routes::config([
            'when@dev' => [
                'tools' => [
                    'path' => '/tools',
                    'controller' => [DefaultController::class, 'developerTools'],
                ],
            ],
        ]);

.. _routing-matching-expressions:

Matching Expressions
~~~~~~~~~~~~~~~~~~~~

Use the ``condition`` option if you need some route to match based on some
arbitrary matching logic:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/DefaultController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class DefaultController extends AbstractController
        {
            #[Route(
                '/contact',
                name: 'contact',
                condition: "context.getMethod() in ['GET', 'HEAD'] and request.headers.get('User-Agent') matches '/firefox/i'",
                // expressions can also include config parameters:
                // condition: "request.headers.get('User-Agent') matches '%app.allowed_browsers%'"
            )]
            public function contact(): Response
            {
                // ...
            }

            #[Route(
                '/posts/{id}',
                name: 'post_show',
                // expressions can retrieve route parameter values using the "params" variable
                condition: "params['id'] < 1000"
            )]
            public function showPost(int $id): Response
            {
                // ... return a JSON response with the post
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        contact:
            path:       /contact
            controller: App\Controller\DefaultController::contact
            condition:  "context.getMethod() in ['GET', 'HEAD'] and request.headers.get('User-Agent') matches '/firefox/i'"
            # expressions can also include configuration parameters:
            # condition: "request.headers.get('User-Agent') matches '%app.allowed_browsers%'"
            # expressions can even use environment variables:
            # condition: "context.getHost() == env('APP_MAIN_HOST')"

        post_show:
            path:       /posts/{id}
            controller: App\Controller\DefaultController::showPost
            # expressions can retrieve route parameter values using the "params" variable
            condition:  "params['id'] < 1000"

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\DefaultController;

        return Routes::config([
            'contact' => [
                'path' => '/contact',
                'controller' => [DefaultController::class, 'contact'],
                'condition' => 'context.getMethod() in ["GET", "HEAD"] and request.headers.get("User-Agent") matches "/firefox/i"',
                // expressions can also include configuration parameters:
                // 'condition' => 'request.headers.get("User-Agent") matches "%app.allowed_browsers%"',
                // expressions can even use environment variables:
                // 'condition' => 'context.getHost() == env("APP_MAIN_HOST")',
            ],
            'post_show' => [
                'path' => '/posts/{id}',
                'controller' => [DefaultController::class, 'showPost'],
                // expressions can retrieve route parameter values using the "params" variable
                'condition' => 'params["id"] < 1000',
            ],
        ]);

To add a condition to imported routes without replacing their own conditions,
use the :ref:`add_condition option <routing-import-add-condition>`.

The value of the ``condition`` option is an expression using any valid
:doc:`expression language syntax </reference/formats/expression_language>` and
can use any of these variables created by Symfony:

``context``
    An instance of :class:`Symfony\\Component\\Routing\\RequestContext`,
    which holds the most fundamental information about the route being matched.

``request``
    The :ref:`Symfony Request <component-http-foundation-request>` object that
    represents the current request.

``params``
    An array of matched :ref:`route parameters <routing-route-parameters>` for
    the current route.

You can also use these functions:

``env(string $name)``
    Returns the value of a variable using :doc:`Environment Variable Processors </configuration/env_var_processors>`

``service(string $alias)``
    Returns a routing condition service.

    First, add the ``#[AsRoutingConditionService]`` attribute or ``routing.condition_service``
    tag to the services that you want to use in route conditions::

        use Symfony\Component\HttpFoundation\Request;
        use Symfony\Component\Routing\Attribute\AsRoutingConditionService;

        #[AsRoutingConditionService(alias: 'route_checker')]
        class RouteChecker
        {
            public function check(Request $request): bool
            {
                // ...
            }
        }

    Then, use the ``service()`` function to refer to that service inside conditions::

        // Controller (using an alias):
        #[Route(condition: "service('route_checker').check(request)")]
        // Or without alias:
        #[Route(condition: "service('App\\\Service\\\RouteChecker').check(request)")]

Internally, expressions are compiled down to raw PHP. Because of this,
using the ``condition`` key causes no extra overhead beyond the time it takes
for the underlying PHP to execute.

.. warning::

    Conditions are *not* taken into account when generating URLs (which is
    explained later in this article).

Debugging Routes
~~~~~~~~~~~~~~~~

As your application grows, you'll eventually have a *lot* of routes. Symfony
includes some commands to help you debug routing issues. First, the ``debug:router``
command lists all your application routes in the same order in which Symfony
evaluates them:

.. code-block:: terminal

    $ php bin/console debug:router

    ----------------  -------  --------------------------------------------
    Name              Method   Path
    ----------------  -------  --------------------------------------------
    homepage          ANY      /
    contact           GET      /contact
    contact_process   POST     /contact
    article_show      ANY      /articles/{_locale}/{year}/{title}.{_format}
    blog              ANY      /blog/{page}
    blog_show         ANY      /blog/{slug}
    ----------------  -------  --------------------------------------------

    # pass this option to also display all the defined route aliases
    $ php bin/console debug:router --show-aliases

    # pass this option to also display the associated controllers with the routes
    $ php bin/console debug:router --show-controllers

    # pass this option to only display routes that match the given HTTP method
    # (you can use the special value ANY to see routes that match any method)
    $ php bin/console debug:router --method=GET
    $ php bin/console debug:router --method=ANY

    # pass this option to sort the route list by a given column
    $ php bin/console debug:router --sort=path
    $ php bin/console debug:router --sort=name

.. versionadded:: 8.1

    The ``--sort`` option of ``debug:router`` was introduced in Symfony 8.1.

Pass the name (or part of the name) of some route as the argument of this
command to print the route details:

.. code-block:: terminal

    $ php bin/console debug:router app_lucky_number

    +-------------+---------------------------------------------------------+
    | Property    | Value                                                   |
    +-------------+---------------------------------------------------------+
    | Route Name  | app_lucky_number                                        |
    | Path        | /lucky/number/{max}                                     |
    | ...         | ...                                                     |
    | Options     | compiler_class: Symfony\Component\Routing\RouteCompiler |
    |             | utf8: true                                              |
    +-------------+---------------------------------------------------------+

The other command is called ``router:match`` and it shows which route will match
the given URL. It's useful to find out why some URL is not executing the
controller action that you expect:

.. code-block:: terminal

    $ php bin/console router:match /lucky/number/8

      [OK] Route "app_lucky_number" matches

    # the argument is the URL path without the query string; if some route
    # checks the query string, pass it with this option
    $ php bin/console router:match /blog --query="page=2"

.. versionadded:: 8.3

    The ``--query`` option of ``router:match`` was introduced in Symfony 8.3.

.. _routing-route-parameters:

Route Parameters
----------------

The previous examples defined routes where the URL never changes (e.g. ``/blog``).
However, it's common to define routes where some parts are variable. For example,
the URL to display some blog post will probably include the title or slug
(e.g. ``/blog/my-first-post`` or ``/blog/all-about-symfony``).

In Symfony routes, variable parts are wrapped in ``{ }``.
For example, the route to display the blog post contents is defined as ``/blog/{slug}``:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/BlogController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class BlogController extends AbstractController
        {
            // ...

            #[Route('/blog/{slug}', name: 'blog_show')]
            public function show(string $slug): Response
            {
                // $slug will equal the dynamic part of the URL
                // e.g. at /blog/yay-routing, then $slug='yay-routing'

                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        blog_show:
            path:       /blog/{slug}
            controller: App\Controller\BlogController::show

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\BlogController;

        return Routes::config([
            'blog_show' => [
                'path' => '/blog/{slug}',
                'controller' => [BlogController::class, 'show'],
            ],
        ]);

The name of the variable part (``{slug}`` in this example) is used to create a
PHP variable where that route content is stored and passed to the controller.
If a user visits the ``/blog/my-first-post`` URL, Symfony executes the ``show()``
method in the ``BlogController`` class and passes a ``$slug = 'my-first-post'``
argument to the ``show()`` method.

Routes can define any number of parameters, but each of them can only be used
once on each route (e.g. ``/blog/posts-about-{category}/page/{pageNumber}``).

.. _routing-requirements:

Parameters Validation
~~~~~~~~~~~~~~~~~~~~~

Imagine that your application has a ``blog_show`` route (URL: ``/blog/{slug}``)
and a ``blog_list`` route (URL: ``/blog/{page}``). Given that route parameters
accept any value, there's no way to tell the two routes apart.

If the user requests ``/blog/my-first-post``, both routes will match and Symfony
will use the route which was defined first. To fix this, add some validation to
the ``{page}`` parameter using the ``requirements`` option:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/BlogController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class BlogController extends AbstractController
        {
            #[Route('/blog/{page}', name: 'blog_list', requirements: ['page' => '[0-9]+'])]
            public function list(int $page): Response
            {
                // ...
            }

            #[Route('/blog/{slug}', name: 'blog_show')]
            public function show(string $slug): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        blog_list:
            path:       /blog/{page}
            controller: App\Controller\BlogController::list
            requirements:
                page: '[0-9]+'

        blog_show:
            path:       /blog/{slug}
            controller: App\Controller\BlogController::show

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\BlogController;

        return Routes::config([
            'blog_list' => [
                'path' => '/blog/{page}',
                'controller' => [BlogController::class, 'list'],
                'requirements' => ['page' => '[0-9]+'],
            ],
            'blog_show' => [
                'path' => '/blog/{slug}',
                'controller' => [BlogController::class, 'show'],
            ],
        ]);

The ``requirements`` option defines the `PHP regular expressions`_ that route
parameters must match for the entire route to match. In this example, ``[0-9]+`` is
a regular expression that matches a *digit* of any length. Now:

========================  =============  ===============================
URL                       Route          Parameters
========================  =============  ===============================
``/blog/2``               ``blog_list``  ``$page`` = ``2``
``/blog/my-first-post``   ``blog_show``  ``$slug`` = ``my-first-post``
========================  =============  ===============================

.. tip::

    The :class:`Symfony\\Component\\Routing\\Requirement\\Requirement` enum
    contains a collection of commonly used regular-expression constants such as
    digits, dates and UUIDs which can be used as route parameter requirements.

    .. configuration-block::

        .. code-block:: php-attributes

            // src/Controller/BlogController.php
            namespace App\Controller;

            use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
            use Symfony\Component\HttpFoundation\Response;
            use Symfony\Component\Routing\Attribute\Route;
            use Symfony\Component\Routing\Requirement\Requirement;

            class BlogController extends AbstractController
            {
                #[Route('/blog/{page}', name: 'blog_list', requirements: ['page' => Requirement::DIGITS])]
                public function list(int $page): Response
                {
                    // ...
                }
            }

        .. code-block:: yaml

            # config/routes.yaml
            blog_list:
                path:       /blog/{page}
                controller: App\Controller\BlogController::list
                requirements:
                    page: !php/const Symfony\Component\Routing\Requirement\Requirement::DIGITS

        .. code-block:: php

            // config/routes.php
            namespace Symfony\Component\Routing\Loader\Configurator;

            use App\Controller\BlogController;
            use Symfony\Component\Routing\Requirement\Requirement;

            return Routes::config([
                'blog_list' => [
                    'path' => '/blog/{page}',
                    'controller' => [BlogController::class, 'list'],
                    'requirements' => ['page' => Requirement::DIGITS],
                ],
            ]);

    If the parameter holds the ID of a database record stored in a signed
    32-bit integer column, use ``Requirement::POSITIVE_INT32``. It only matches
    values from ``1`` to ``2147483647`` without leading zeros (e.g. ``42``
    matches, but ``0``, ``042`` and ``2147483648`` don't), so out-of-range IDs
    don't match the route instead of reaching the database.

    .. versionadded:: 8.3

        The ``Requirement::POSITIVE_INT32`` constant was introduced in
        Symfony 8.3.

.. tip::

    Route requirements (and route paths too) can include
    :ref:`configuration parameters <configuration-parameters>`, which is useful to
    define complex regular expressions once and reuse them in multiple routes.

.. tip::

    Parameters also support `PCRE Unicode properties`_, which are escape
    sequences that match generic character types. For example, ``\p{Lu}``
    matches any uppercase character in any language, ``\p{Greek}`` matches any
    Greek characters, etc.

If you prefer, requirements can be inlined in each parameter using the syntax
``{parameter_name<requirements>}``. This feature makes configuration more
concise, but it can decrease route readability when requirements are complex:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/BlogController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class BlogController extends AbstractController
        {
            #[Route('/blog/{page<[0-9]+>}', name: 'blog_list')]
            public function list(int $page): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        blog_list:
            path:       /blog/{page<[0-9]+>}
            controller: App\Controller\BlogController::list

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\BlogController;

        return Routes::config([
            'blog_list' => [
                'path' => '/blog/{page<[0-9]+>}',
                'controller' => [BlogController::class, 'list'],
            ],
        ]);

Optional Parameters
~~~~~~~~~~~~~~~~~~~

In the previous example, the URL of ``blog_list`` is ``/blog/{page}``. If users
visit ``/blog/1``, it will match. But if they visit ``/blog``, it will **not**
match. As soon as you add a parameter to a route, it must have a value.

You can make ``blog_list`` once again match when the user visits ``/blog`` by
adding a default value for the ``{page}`` parameter. When using attributes,
default values are defined in the arguments of the controller action. In the
other configuration formats they are defined with the ``defaults`` option:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/BlogController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class BlogController extends AbstractController
        {
            #[Route('/blog/{page}', name: 'blog_list', requirements: ['page' => '[0-9]+'])]
            public function list(int $page = 1): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        blog_list:
            path:       /blog/{page}
            controller: App\Controller\BlogController::list
            defaults:
                page: 1
            requirements:
                page: '[0-9]+'

        blog_show:
            # ...

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\BlogController;

        return Routes::config([
            'blog_list' => [
                'path' => '/blog/{page}',
                'controller' => [BlogController::class, 'list'],
                'defaults' => ['page' => 1],
                'requirements' => ['page' => '[0-9]+'],
            ],
            'blog_show' => [
                // ...
            ],
        ]);

Now, when the user visits ``/blog``, the ``blog_list`` route will match and
``$page`` will default to a value of ``1``.

.. tip::

    The default value is allowed to not match the requirement.

.. warning::

    You can have more than one optional parameter (e.g. ``/blog/{slug}/{page}``),
    but everything after an optional parameter must be optional. For example,
    ``/{page}/blog`` is a valid path, but ``page`` will always be required
    (i.e. ``/blog`` will not match this route).

If you want to always include some default value in the generated URL (for
example to force the generation of ``/blog/1`` instead of ``/blog`` in the
previous example), add the ``!`` character before the parameter name: ``/blog/{!page}``.

As it happens with requirements, default values can also be inlined in each
parameter using the syntax ``{parameter_name?default_value}``. This feature
is compatible with inlined requirements, so you can inline both in a single
parameter:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/BlogController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class BlogController extends AbstractController
        {
            #[Route('/blog/{page<[0-9]+>?1}', name: 'blog_list')]
            public function list(int $page): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        blog_list:
            path:       /blog/{page<[0-9]+>?1}
            controller: App\Controller\BlogController::list

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\BlogController;

        return Routes::config([
            'blog_list' => [
                'path' => '/blog/{page<[0-9]+>?1}',
                'controller' => [BlogController::class, 'list'],
            ],
        ]);

.. tip::

    To give a ``null`` default value to any parameter, add nothing after the
    ``?`` character (e.g. ``/blog/{page?}``). If you do this, make sure to
    update the types of the related controller arguments to allow passing
    ``null`` values (e.g. replace ``int $page`` with ``?int $page``).

Priority Parameter
~~~~~~~~~~~~~~~~~~

Symfony evaluates routes in the order they are defined. If the path of a route
matches many different patterns, it might prevent other routes from being
matched. In YAML or PHP config files you can move the route definitions up or
down in the configuration file to control their priority. In routes defined as
PHP attributes this is much harder to do, so you can set the optional
``priority`` parameter in those routes to control their priority:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/BlogController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class BlogController extends AbstractController
        {
            /**
             * This route has a greedy pattern and is defined first.
             */
            #[Route('/blog/{slug}', name: 'blog_show')]
            public function show(string $slug): Response
            {
                // ...
            }

            /**
             * This route could not be matched without defining a higher priority than 0.
             */
            #[Route('/blog/list', name: 'blog_list', priority: 2)]
            public function list(): Response
            {
                // ...
            }
        }

The priority parameter expects an integer value. Routes with higher priority
are sorted before routes with lower priority. The default value when it is not
defined is ``0``.

Parameter Conversion
~~~~~~~~~~~~~~~~~~~~

A common routing need is to convert the value stored in some parameter (e.g. an
integer acting as the user ID) into another value (e.g. the object that
represents the user). This feature is called a "param converter".

Now, keep the previous route configuration, but change the arguments of the
controller action. Instead of ``string $slug``, add ``BlogPost $post``::

    // src/Controller/BlogController.php
    namespace App\Controller;

    use App\Entity\BlogPost;
    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Routing\Attribute\Route;

    class BlogController extends AbstractController
    {
        // ...

        #[Route('/blog/{slug:post}', name: 'blog_show')]
        public function show(BlogPost $post): Response
        {
            // $post is the object whose slug matches the routing parameter

            // ...
        }
    }

If your controller arguments include type-hints for objects (``BlogPost`` in
this case), the "param converter" makes a database request to find the object
using the request parameters (``slug`` in this case). If no object is found,
Symfony generates a 404 response automatically.

The ``{slug:post}`` syntax maps the route parameter named ``slug`` to the controller
argument named ``$post``. It also hints the "param converter" to look up the
corresponding ``BlogPost`` object from the database using the slug.

When mapping multiple entities from route parameters, name collisions can occur.
In this example, the route tries to define two mappings: one for an author and one
for a category, both using the same ``name`` parameter. This isn't allowed because
the route ends up declaring ``name`` twice::

    #[Route('/search-book/{name:author}/{name:category}')]

Such routes should instead be defined using the following syntax::

    #[Route('/search-book/{authorName:author.name}/{categoryName:category.name}')]

This way, the route parameter names are unique (``authorName`` and ``categoryName``),
and the "param converter" can correctly map them to controller arguments (``$author``
and ``$category``), loading them both by their name.

More advanced mappings can be achieved using the ``#[MapEntity]`` attribute.
Check out the :ref:`Doctrine param conversion documentation <doctrine-entity-value-resolver>`
to learn how to customize the database queries used to fetch the object from the route
parameter.

Backed Enum Parameters
~~~~~~~~~~~~~~~~~~~~~~

You can use PHP `backed enumerations`_ as route parameters because Symfony will
convert them automatically to their scalar values.

.. code-block:: php-attributes

    // src/Controller/OrderController.php
    namespace App\Controller;

    use App\Enum\OrderStatusEnum;
    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Routing\Attribute\Route;

    class OrderController extends AbstractController
    {
        #[Route('/orders/list/{status}', name: 'list_orders_by_status')]
        public function list(OrderStatusEnum $status = OrderStatusEnum::Paid): Response
        {
            // ...
        }
    }

Special Parameters
~~~~~~~~~~~~~~~~~~

In addition to your own parameters, routes can include any of the following
special parameters created by Symfony:

.. _routing-format-parameter:
.. _routing-locale-parameter:

``_controller``
    This parameter is used to determine which controller and action is executed
    when the route is matched.

``_format``
    The matched value is used to set the "request format" of the ``Request`` object.
    This is used for such things as setting the ``Content-Type`` of the response
    (e.g. a ``json`` format translates into a ``Content-Type`` of ``application/json``).

``_fragment``
    Used to set the URL fragment identifier (also called "hash" or "anchor"),
    which is the optional last part of a URL that starts with a ``#`` character
    and is used to identify a portion of a document.

``_locale``
    Used to set the :ref:`locale <translation-locale-url>` on the request.

``_query``
    An array of query parameters to add to the generated URL. When defined as a
    route default, it also sets the :ref:`default query parameters <routing-default-query-parameters>`
    of that route. When defined as a route requirement, it lists the
    :ref:`query parameters that the route requires <routing-query-requirements>`.

You can include these attributes (except ``_fragment``) both in individual routes
and in route imports. Symfony defines some special attributes with the same name
(except for the leading underscore) so you can define them more easily:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/ArticleController.php
        namespace App\Controller;

        // ...
        class ArticleController extends AbstractController
        {
            #[Route(
                path: '/articles/{_locale}/search.{_format}',
                locale: 'en',
                format: 'html',
                requirements: [
                    '_locale' => 'en|fr',
                    '_format' => 'html|xml',
                ],
            )]
            public function search(): Response
            {
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        article_search:
          path:        /articles/{_locale}/search.{_format}
          controller:  App\Controller\ArticleController::search
          locale:      en
          format:      html
          requirements:
              _locale: en|fr
              _format: html|xml

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\ArticleController;

        return Routes::config([
            'article_show' => [
                'path' => '/articles/{_locale}/search.{_format}',
                'controller' => [ArticleController::class, 'search'],
                'locale' => 'en',
                'format' => 'html',
                'requirements' => ['_locale' => 'en|fr', '_format' => 'html|xml'],
            ],
        ]);

Extra Parameters
~~~~~~~~~~~~~~~~

In the ``defaults`` option of a route you can optionally define parameters not
included in the route configuration. This is useful to pass extra arguments to
the controllers of the routes:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/BlogController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class BlogController extends AbstractController
        {
            #[Route('/blog/{page}', name: 'blog_index', defaults: ['page' => 1, 'title' => 'Hello world!'])]
            public function index(int $page, string $title): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        blog_index:
            path:       /blog/{page}
            controller: App\Controller\BlogController::index
            defaults:
                page: 1
                title: "Hello world!"

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\BlogController;

        return Routes::config([
            'blog_index' => [
                'path' => '/blog/{page}',
                'controller' => [BlogController::class, 'index'],
                'defaults' => ['page' => 1, 'title' => 'Hello world!'],
            ],
        ]);

.. _routing-default-query-parameters:

Default Query Parameters
~~~~~~~~~~~~~~~~~~~~~~~~

Use the ``_query`` special parameter in the ``defaults`` option to define the
query parameters that a route always carries:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/BlogController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Request;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class BlogController extends AbstractController
        {
            #[Route('/blog', name: 'blog_list', defaults: [
                '_query' => ['page' => 1, 'sort' => 'date'],
            ])]
            public function list(Request $request): Response
            {
                // for the /blog?sort=title URL, this returns 1 and 'title': the
                // query string of the request always wins over the defaults
                $page = $request->query->getInt('page');
                $sort = $request->query->getString('sort');

                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        blog_list:
            path:       /blog
            controller: App\Controller\BlogController::list
            defaults:
                _query:
                    page: 1
                    sort: date

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\BlogController;

        return Routes::config([
            'blog_list' => [
                'path' => '/blog',
                'controller' => [BlogController::class, 'list'],
                'defaults' => ['_query' => ['page' => 1, 'sort' => 'date']],
            ],
        ]);

The URLs generated for the route include those parameters too, unless you
override them::

    // /blog?page=1&sort=date
    $url = $this->generateUrl('blog_list');
    // /blog?page=2&sort=date
    $url = $this->generateUrl('blog_list', ['page' => 2]);
    // /blog?page=1 (a null value removes the parameter from the URL)
    $url = $this->generateUrl('blog_list', ['sort' => null]);

.. versionadded:: 8.2

    Defining ``_query`` as a route default was introduced in Symfony 8.2.

.. _routing-query-requirements:

Query Parameter Requirements
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.3

    The ``_query`` requirement was introduced in Symfony 8.3.

Some routes share the same path and differ only by their query string, such as
a list and its exports (``/orders`` and ``/orders?format=csv``) or the variants
of an A/B test (``/pricing?variant=b``). Use the ``_query`` key of the
``requirements`` option to define the regular expressions that some query
parameters must match. When a parameter is missing or doesn't match, Symfony
tries the next routes:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/OrderController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class OrderController extends AbstractController
        {
            #[Route(
                '/orders',
                name: 'order_export',
                requirements: ['_query' => ['format' => 'csv|xlsx']],
                defaults: ['_query' => ['format' => 'csv']],
            )]
            public function export(): Response
            {
                // ...
            }

            // this route matches /orders with any query string, so it
            // must be defined after the routes that require query parameters
            #[Route('/orders', name: 'order_list')]
            public function list(): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        order_export:
            path:       /orders
            controller: App\Controller\OrderController::export
            requirements:
                _query:
                    format: 'csv|xlsx'
            defaults:
                _query:
                    format: csv

        # this route matches /orders with any query string, so it
        # must be defined after the routes that require query parameters
        order_list:
            path:       /orders
            controller: App\Controller\OrderController::list

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\OrderController;

        return Routes::config([
            'order_export' => [
                'path' => '/orders',
                'controller' => [OrderController::class, 'export'],
                'requirements' => ['_query' => ['format' => 'csv|xlsx']],
                'defaults' => ['_query' => ['format' => 'csv']],
            ],
            // this route matches /orders with any query string, so it
            // must be defined after the routes that require query parameters
            'order_list' => [
                'path' => '/orders',
                'controller' => [OrderController::class, 'list'],
            ],
        ]);

=====================================  ================
URL                                    Route
=====================================  ================
``/orders?format=csv``                 ``order_export``
``/orders?status=paid&format=xlsx``    ``order_export``
``/orders?format=pdf``                 ``order_list``
``/orders?format=csv.gz``              ``order_list``
``/orders``                            ``order_list``
=====================================  ================

The route matches when the query string contains each required parameter and
its whole value matches the regular expression. Other query parameters don't
matter. In addition:

* the ``_query`` :ref:`default <routing-default-query-parameters>` doesn't make
  the parameter optional: the query string must still contain it;
* a parameter with an array value (e.g. ``?format[]=csv``) never matches;
* Symfony matches the values as UTF-8 characters, even when the
  :ref:`utf8 option <reference-routing-utf8>` of the route is disabled:
  ``\w`` matches ``é`` and a value that isn't valid UTF-8 never matches;
* like the path, Symfony reads the query string from the URL. Changing the
  query parameters of the ``Request`` object (e.g. in an event listener)
  doesn't change the matched route.

Pass the query string to the ``router:match`` command to check which route
matches a URL:

.. code-block:: terminal

    $ php bin/console router:match /orders --query="format=pdf"

     Route "order_export" almost matches but query parameter "format" does not match the requirement ("csv|xlsx")

     [OK] Route "order_list" matches

The URL generator needs a value for each required query parameter. It checks
that value like the value of a path parameter, according to the
:ref:`strict_requirements <reference-framework-router-strict-requirements>`
option::

    // /orders?format=csv (without the '_query' default, the 'format'
    // parameter would be missing and this would throw an exception)
    $url = $this->generateUrl('order_export');

    // /orders?format=xlsx
    $url = $this->generateUrl('order_export', ['format' => 'xlsx']);

    // 'pdf' doesn't match the requirement: in debug mode, this throws
    // an exception
    $url = $this->generateUrl('order_export', ['format' => 'pdf']);

A path parameter with the same name as a required query parameter only fills
the path. Pass the value of the query parameter in the ``_query`` parameter::

    // for an /orders/{format} route that requires a 'format' query
    // parameter, this generates /orders/html?format=csv
    $url = $this->generateUrl('order_format', [
        'format' => 'html',
        '_query' => ['format' => 'csv'],
    ]);

The ``_query`` requirements of a controller class apply to all its routes. Each
method can add more of them, or redefine the ones of the class::

    // src/Controller/ExportController.php
    namespace App\Controller;

    // ...

    #[Route(requirements: ['_query' => ['format' => 'csv|xlsx']])]
    class ExportController extends AbstractController
    {
        // this route requires both the 'format' and the 'status' query parameters
        #[Route(
            '/invoices',
            name: 'invoice_export',
            requirements: ['_query' => ['status' => 'paid|unpaid']],
        )]
        public function invoices(): Response
        {
            // ...
        }
    }

The ``_query`` requirements of a :ref:`route import <routing-route-groups>` are
merged in the same way, but they replace the ones of the imported routes for
the same query parameter.

Query parameters with a name that PHP changes when parsing the query string
(e.g. ``a.b``, which becomes ``a_b``) can't have a requirement. Neither can
``_fragment``, which the generator turns into the fragment of the URL.

A :ref:`condition <routing-matching-expressions>` can also check query
parameters, but the URL generator ignores conditions. Use the ``_query``
requirement when a regular expression is enough, and a condition for other
checks (e.g. a parameter that must be absent).

.. _routing-slash-in-parameters:

Slash Characters in Route Parameters
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Route parameters can contain any values except the ``/`` slash character,
because that's the character used to separate the different parts of the URLs.
For example, if the ``token`` value in the ``/share/{token}`` route contains a
``/`` character, this route won't match.

A possible solution is to change the parameter requirements to be more permissive:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/DefaultController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class DefaultController extends AbstractController
        {
            #[Route('/share/{token}', name: 'share', requirements: ['token' => '.+'])]
            public function share($token): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        share:
            path:       /share/{token}
            controller: App\Controller\DefaultController::share
            requirements:
                token: .+

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\DefaultController;

        return Routes::config([
            'share' => [
                'path' => '/share/{token}',
                'controller' => [DefaultController::class, 'share'],
                'requirements' => ['token' => '.+'],
            ],
        ]);

.. note::

    If the route defines several parameters and you apply this permissive
    regular expression to all of them, you might get unexpected results. For
    example, if the route definition is ``/share/{path}/{token}`` and both
    ``path`` and ``token`` accept ``/``, then ``token`` will only get the last part
    and the rest is matched by ``path``.

.. note::

    If the route includes the special ``{_format}`` parameter, you shouldn't
    use the ``.+`` requirement for the parameters that allow slashes. For example,
    if the pattern is ``/share/{token}.{_format}`` and ``{token}`` allows any
    character, the ``/share/foo/bar.json`` URL will consider ``foo/bar.json``
    as the token and the format will be empty. This can be solved by replacing
    the ``.+`` requirement with ``[^.]+`` to allow any character except dots.

.. _routing-alias:

Route Aliasing
--------------

Route aliases allow you to have multiple names for the same route
and can be used to provide backward compatibility for routes that
have been renamed. Let's say you have a route called ``product_show``:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/ProductController.php
        namespace App\Controller;

        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class ProductController
        {
            #[Route('/product/{id}', name: 'product_show')]
            public function show(): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        product_show:
            path: /product/{id}
            controller: App\Controller\ProductController::show

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return Routes::config([
            'product_show' => [
                'path' => '/product/{id}',
                'controller' => [ProductController::class, 'show'],
            ],
        ]);

Now, let's say you want to create a new route called ``product_details``
that acts exactly the same as ``product_show``.

Instead of duplicating the original route, you can create an alias for it.

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/ProductController.php
        namespace App\Controller;

        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class ProductController
        {
            // the "alias" argument assigns an alternate name to this route;
            // the alias will point to the actual route "product_show"
            #[Route('/product/{id}', name: 'product_show', alias: ['product_details'])]
            public function show(): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        product_show:
            path: /product/{id}
            controller: App\Controller\ProductController::show

        product_details:
            # "alias" option refers to the name of the route declared above
            alias: product_show

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return Routes::config([
            'product_show' => [
                'path' => '/product/{id}',
                'controller' => [ProductController::class, 'show'],
            ],
            'product_details' => [
                // "alias" option refers to the name of the route declared above
                'alias' => ['product_show'],
            ],
        ]);

In this example, both ``product_show`` and ``product_details`` routes can
be used in the application and will produce the same result.

.. note::

    YAML and PHP configuration formats are the only ways to define an alias
    for a route that you do not own. You can't do this when using PHP attributes.

    This allows you for example to use your own route name for URL generation,
    while still targeting a route defined by a third-party bundle. The alias and
    the original route do not need to be declared in the same file or format.

.. _routing-alias-deprecation:

Deprecating Route Aliases
~~~~~~~~~~~~~~~~~~~~~~~~~

Route aliases can be used to provide backward compatibility for routes that
have been renamed.

Now, let's say you want to replace the ``product_show`` route with
``product_details`` and mark the old one as deprecated.

In the previous example, the alias ``product_details`` was pointing to
the ``product_show`` route.

To mark the ``product_show`` route as deprecated, you need to "switch" the alias.
The ``product_show`` becomes the alias, and will now point to the ``product_details`` route.
This way, the ``product_show`` alias could be deprecated.

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/ProductController.php
        namespace App\Controller;

        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\DeprecatedAlias;
        use Symfony\Component\Routing\Attribute\Route;

        class ProductController
        {
            // this outputs the following generic deprecation message:
            // Since acme/package 1.2: The "product_show" route alias is deprecated. You should stop using it, as it will be removed in the future.
            #[Route('/product/{id}',
                name: 'product_details',
                alias: new DeprecatedAlias(
                    aliasName: 'product_show',
                    package: 'acme/package',
                    version: '1.2',
                ),
            )]
            // Or, you can also define a custom deprecation message (%alias_id% placeholder is available)
            #[Route('/product/{id}',
                name: 'product_details',
                alias: new DeprecatedAlias(
                    aliasName: 'product_show',
                    package: 'acme/package',
                    version: '1.2',
                    message: 'The "%alias_id%" route alias is deprecated. Please use "product_details" instead.',
                ),
            )]
            public function show(): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        # Move the concrete route definition under ``product_details``
        product_details:
            path: /product/{id}
            controller: App\Controller\ProductController::show

        # Define the alias and the deprecation under the ``product_show`` definition
        product_show:
            alias: product_details

            # this outputs the following generic deprecation message:
            # Since acme/package 1.2: The "product_show" route alias is deprecated. You should stop using it, as it will be removed in the future.
            deprecated:
                package: 'acme/package'
                version: '1.2'

            # or

            # you can define a custom deprecation message (%alias_id% placeholder is available)
            deprecated:
                package: 'acme/package'
                version: '1.2'
                message: 'The "%alias_id%" route alias is deprecated. Please use "product_details" instead.'

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\ProductController;

        return Routes::config([
            // Move the concrete route definition under ``product_details``
            'product_details' => [
                'path' => '/product/{id}',
                'controller' => [ProductController::class, 'show'],
            ],
            // Define the alias and the deprecation under the ``product_show`` definition
            'product_show' => [
                'alias' => 'product_details',

                // this outputs the following generic deprecation message:
                // Since acme/package 1.2: The "product_show" route alias is deprecated. You should stop using it, as it will be removed in the future.
                'deprecated' => [
                    'package' => 'acme/package',
                    'version' => '1.2',
                ],

                // or

                // you can define a custom deprecation message (%alias_id% placeholder is available)
                'deprecated' => [
                    'package' => 'acme/package',
                    'version' => '1.2',
                    'message' => 'The "%alias_id%" route alias is deprecated. Please use "product_details" instead.',
                ],
            ],
        ]);

In this example, every time the ``product_show`` alias is used, a deprecation
warning is triggered, advising you to stop using this route and prefer using ``product_details``.

The message is actually a message template, which replaces occurrences of the
``%alias_id%`` placeholder with the route alias name. You **must** have
at least one occurrence of the ``%alias_id%`` placeholder in your template.

.. _routing-route-groups:

Route Groups and Prefixes
-------------------------

It's common for a group of routes to share some options (e.g. all routes related
to the blog start with ``/blog``). That's why Symfony includes a feature to share
route configuration.

When defining routes as attributes, put the common configuration
in the ``#[Route]`` attribute of the controller class.
In other routing formats, define the common configuration using options
when importing the routes.

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/BlogController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        #[Route('/blog', requirements: ['_locale' => 'en|es|fr'], name: 'blog_')]
        class BlogController extends AbstractController
        {
            #[Route('/{_locale}', name: 'index')]
            public function index(): Response
            {
                // ...
            }

            #[Route('/{_locale}/posts/{slug}', name: 'show')]
            public function show(string $slug): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        controllers:
            resource: routing.controllers
            # this is added to the beginning of all imported route URLs
            prefix: '/blog'
            # this is added to the beginning of all imported route names
            name_prefix: 'blog_'
            # these requirements are added to all imported routes
            requirements:
                _locale: 'en|es|fr'

            # An imported route with an empty URL will become "/blog/"
            # Uncomment this option to make that URL "/blog" instead
            # trailing_slash_on_root: false

            # you can optionally exclude some files/subdirectories when loading attributes
            # (the value must be a string or an array of PHP glob patterns)
            # exclude: '../src/Controller/{Debug*Controller.php}'

    .. code-block:: php

        // config/routes/attributes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return Routes::config([
            'controllers' => [
                'resource' => '../../src/Controller/',
                'type' => 'attribute',
                // this is added to the beginning of all imported route URLs
                'prefix' => '/blog',
                // this is added to the beginning of all imported route names
                'name_prefix' => 'blog_',
                // these requirements are added to all imported routes
                'requirements' => ['_locale' => 'en|es|fr'],

                // An imported route with an empty URL will become "/blog/"
                // Uncomment this option to make that URL "/blog" instead
                // 'trailing_slash_on_root' => false,

                // you can optionally exclude some files/subdirectories when loading attributes
                // (the value must be a string or an array of PHP glob patterns)
                // 'exclude' => '../../src/Controller/{Debug*Controller.php}',
            ],
        ]);

.. warning::

    The ``exclude`` option only works when the ``resource`` value is a glob string.
    If you use a regular string (e.g. ``'../src/Controller'``) the ``exclude``
    value will be ignored.

In this example, the route of the ``index()`` action will be called ``blog_index``
and its URL will be ``/blog/{_locale}``. The route of the ``show()`` action will be called
``blog_show`` and its URL will be ``/blog/{_locale}/posts/{slug}``. Both routes
will also validate that the ``_locale`` parameter matches the regular expression
defined in the class attribute.

.. note::

    If any of the prefixed routes defines an empty path, Symfony adds a trailing
    slash to it. In the previous example, an empty path prefixed with ``/blog``
    will result in the ``/blog/`` URL. If you want to avoid this behavior, set
    the ``trailing_slash_on_root`` option to ``false`` (this option is not
    available when using PHP attributes):

    .. configuration-block::

        .. code-block:: yaml

            # config/routes.yaml
            controllers:
                resource: routing.controllers
                prefix:   '/blog'
                trailing_slash_on_root: false
                # ...

        .. code-block:: php

            // config/routes/attributes.php
            namespace Symfony\Component\Routing\Loader\Configurator;

            return Routes::config([
                'controllers' => [
                    'resource' => '../../src/Controller/',
                    'type' => 'attribute',
                    'prefix' => '/blog',
                    'trailing_slash_on_root' => false,
                ],
            ]);

            // this option is also available when prefixing route collections:

            // config/routes.php
            use Symfony\Component\Routing\Loader\Configurator\RoutingConfigurator;

            return function (RoutingConfigurator $routes) {
                $routes->collection('...')
                    ->prefix('/categories', trailingSlashOnRoot: false)
                    // ...
                ;
            };

    .. versionadded:: 8.1

        The ``trailingSlashOnRoot`` argument of ``CollectionConfigurator::prefix()``
        was introduced in Symfony 8.1.

.. _routing-import-add-condition:

When importing routes, the ``condition`` option *replaces* the
:ref:`conditions <routing-matching-expressions>` defined by the imported routes.
Use the ``add_condition`` option instead to combine the new condition with the
existing ones using the ``and`` operator:

.. configuration-block::

    .. code-block:: yaml

        # config/routes.yaml
        controllers:
            resource: routing.controllers
            # a route without condition ends up with "request.isSecure()"
            # a route with the "request.isXmlHttpRequest()" condition ends up with
            # "(request.isXmlHttpRequest()) and (request.isSecure())"
            add_condition: 'request.isSecure()'

    .. code-block:: php

        // config/routes/attributes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return Routes::config([
            'controllers' => [
                'resource' => '../../src/Controller/',
                'type' => 'attribute',
                // a route without condition ends up with "request.isSecure()"
                // a route with the "request.isXmlHttpRequest()" condition ends up with
                // "(request.isXmlHttpRequest()) and (request.isSecure())"
                'add_condition' => 'request.isSecure()',
            ],
        ]);

If an import defines both options, Symfony first replaces the route conditions
with ``condition`` and then combines the result with ``add_condition``.

.. versionadded:: 8.2

    The ``add_condition`` option (and the ``addCondition()`` method of the PHP
    routing configurator) were introduced in Symfony 8.2.

.. seealso::

    Symfony can :doc:`import routes from different sources </routing/custom_route_loader>`
    and you can even create your own route loader.

Getting the Route Name and Parameters
-------------------------------------

The ``Request`` object created by Symfony stores all the route configuration
(such as the name and parameters) in the "request attributes". You can get this
information in a controller via the ``Request`` object::

    // src/Controller/BlogController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Routing\Attribute\Route;

    class BlogController extends AbstractController
    {
        #[Route('/blog', name: 'blog_list')]
        public function list(Request $request): Response
        {
            $routeName = $request->attributes->get('_route');
            $routeParameters = $request->attributes->get('_route_params');

            // use this to get all the available attributes (not only routing ones):
            $allAttributes = $request->attributes->all();

            // ...
        }
    }

In services, you can get this information by
:ref:`injecting the RequestStack service <service-container-request>`.
In templates, use the :ref:`Twig global app variable <twig-app-variable>`
to get the current route name (``app.current_route``) and its parameters
(``app.current_route_parameters``).

Special Routes
--------------

Symfony provides some route options to render templates and redirect to other
routes or URLs, so you don't have to create a controller action.

Rendering a Template Directly from a Route
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Read the section about :ref:`rendering a template from a route <templates-render-from-route>`
in the main article about Symfony templates.

Redirecting to URLs and Routes Directly from a Route
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When you change the path of a route, define redirect routes from the old paths
so that links and bookmarks pointing to the old URLs keep working. With
attributes, add ``#[RedirectFrom]`` next to the ``#[Route]`` attribute that
defines the new URL. In YAML and PHP, define a route with the
``redirect_to_route`` option:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/BlogController.php
        namespace App\Controller;

        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\RedirectFrom;
        use Symfony\Component\Routing\Attribute\Route;

        #[Route('/blog', name: 'blog_')]
        class BlogController
        {
            #[Route('/{slug}', name: 'show')]
            #[RedirectFrom('/articles/{slug}', permanent: true, keepQueryParams: true)]
            #[RedirectFrom('/posts/{slug}')]
            public function show(string $slug): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        blog_show:
            path: /blog/{slug}
            controller: App\Controller\BlogController::show

        blog_show_redirect:
            path: /articles/{slug}
            # the name of the route to redirect to
            redirect_to_route: 'blog_show'
            defaults:
                # redirections are temporary by default (code 302) but you can make them permanent (code 301)
                permanent: true
                # add this to keep the original query string parameters when redirecting
                keepQueryParams: true

        blog_show_redirect_1:
            path: /posts/{slug}
            redirect_to_route: 'blog_show'

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\BlogController;

        return Routes::config([
            'blog_show' => [
                'path' => '/blog/{slug}',
                'controller' => [BlogController::class, 'show'],
            ],
            'blog_show_redirect' => [
                'path' => '/articles/{slug}',
                // the name of the route to redirect to
                'redirect_to_route' => 'blog_show',
                'defaults' => [
                    // redirections are temporary by default (code 302) but you can make them permanent (code 301)
                    'permanent' => true,
                    // add this to keep the original query string parameters when redirecting
                    'keepQueryParams' => true,
                ],
            ],
            'blog_show_redirect_1' => [
                'path' => '/posts/{slug}',
                'redirect_to_route' => 'blog_show',
            ],
        ]);

A request to ``/articles/hello?ref=newsletter`` redirects permanently (301) to
``/blog/hello?ref=newsletter``. The second redirect uses the default options,
so ``/posts/hello?ref=newsletter`` redirects temporarily (302) to
``/blog/hello``, without the query string. The path prefix of the class-level
``#[Route]`` applies only to the new URL, not to the old paths.

You can repeat ``#[RedirectFrom]`` to redirect several old paths, but the
method must define exactly one ``#[Route]``. In this example, Symfony names the
redirect routes ``blog_show_redirect`` and ``blog_show_redirect_1``. Use the
``name`` argument to choose a different name; the name prefix of the
class-level ``#[Route]`` is also added to custom names.

When the route :ref:`requires query parameters <routing-query-requirements>`,
the old path can provide them with placeholders of the same name. For example,
if ``/orders`` requires the ``format`` query parameter,
``#[RedirectFrom('/old-orders/{format}')]`` redirects ``/old-orders/csv`` to
``/orders?format=csv``. If the old path doesn't provide all the required
parameters, set ``keepQueryParams`` to ``true`` to take the others from the query
string. Otherwise, Symfony throws an exception when loading the routes.

.. versionadded:: 8.3

    The ``#[RedirectFrom]`` attribute was introduced in Symfony 8.3.

In YAML and PHP, redirect routes support more options, and the ``redirect_to``
option redirects to an absolute path or URL instead of a route:

.. configuration-block::

    .. code-block:: yaml

        # config/routes.yaml
        doc_shortcut:
            path: /doc
            # the name of the route to redirect to
            redirect_to_route: 'doc_page'
            defaults:
                # optionally you can define some arguments passed to the route
                page: 'index'
                version: 'current'
                # add this to keep the HTTP method when redirecting. The redirect status changes
                # * for temporary redirects, it uses the 307 status code instead of 302
                # * for permanent redirects, it uses the 308 status code instead of 301
                keepRequestMethod: true
                # add this to remove all original route attributes when redirecting
                ignoreAttributes: true
                # or specify which attributes to ignore:
                # ignoreAttributes: ['offset', 'limit']

        legacy_doc:
            path: /legacy/doc
            # this value can be an absolute path or an absolute URL
            redirect_to: 'https://legacy.example.com/doc'
            defaults:
                permanent: true

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return Routes::config([
            'doc_shortcut' => [
                'path' => '/doc',
                // the name of the route to redirect to
                'redirect_to_route' => 'doc_page',
                'defaults' => [
                    // optionally you can define some arguments passed to the route
                    'page' => 'index',
                    'version' => 'current',
                    // add this to keep the HTTP method when redirecting. The redirect status changes
                    // * for temporary redirects, it uses the 307 status code instead of 302
                    // * for permanent redirects, it uses the 308 status code instead of 301
                    'keepRequestMethod' => true,
                    // add this to remove all original route attributes when redirecting
                    'ignoreAttributes' => true,
                    // or specify which attributes to ignore:
                    // 'ignoreAttributes' => ['offset', 'limit'],
                ],
            ],
            'legacy_doc' => [
                'path' => '/legacy/doc',
                // this value can be an absolute path or an absolute URL
                'redirect_to' => 'https://legacy.example.com/doc',
                'defaults' => [
                    'permanent' => true,
                ],
            ],
        ]);

When using the fluent PHP routing configurator, call the ``redirectToRoute()``
and ``redirectTo()`` methods::

    // config/routes.php
    use Symfony\Component\Routing\Loader\Configurator\RoutingConfigurator;

    return static function (RoutingConfigurator $routes): void {
        $routes->add('doc_shortcut', '/doc')
            // the name of the route to redirect to
            ->redirectToRoute('doc_page')
            ->defaults(['page' => 'index', 'version' => 'current'])
        ;

        $routes->add('legacy_doc', '/legacy/doc')
            // this value can be an absolute path or an absolute URL
            ->redirectTo('https://legacy.example.com/doc')
            ->defaults(['permanent' => true])
        ;
    };

.. versionadded:: 8.2

    The ``redirect_to_route`` and ``redirect_to`` options (and the
    ``redirectToRoute()`` and ``redirectTo()`` methods of the PHP routing
    configurator) were introduced in Symfony 8.2.

.. tip::

    Symfony also provides some utilities to
    :ref:`redirect inside controllers <controller-redirect>`.

.. _routing-trailing-slash-redirection:

Redirecting URLs with Trailing Slashes
......................................

Historically, URLs have followed the UNIX convention of adding trailing slashes
for directories (e.g. ``https://example.com/foo/``) and removing them to refer
to files (``https://example.com/foo``). Although serving different contents for
both URLs is OK, nowadays it's common to treat both URLs as the same URL and
redirect between them.

Symfony follows this logic to redirect between URLs with and without trailing
slashes (but only for ``GET`` and ``HEAD`` requests):

==========  ========================================  ==========================================
Route URL   If the requested URL is ``/foo``          If the requested URL is ``/foo/``
==========  ========================================  ==========================================
``/foo``    It matches (``200`` status response)      It makes a ``301`` redirect to ``/foo``
``/foo/``   It makes a ``301`` redirect to ``/foo/``  It matches (``200`` status response)
==========  ========================================  ==========================================

Sub-Domain Routing
------------------

Routes can configure a ``host`` option to require that the HTTP host of the
incoming requests matches some specific value. In the following example, both
routes match the same path (``/``) but one of them only responds to a specific
host name:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/MainController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class MainController extends AbstractController
        {
            #[Route('/', name: 'mobile_homepage', host: 'm.example.com')]
            public function mobileHomepage(): Response
            {
                // ...
            }

            #[Route('/', name: 'homepage')]
            public function homepage(): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        mobile_homepage:
            path:       /
            host:       m.example.com
            controller: App\Controller\MainController::mobileHomepage

        homepage:
            path:       /
            controller: App\Controller\MainController::homepage

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\MainController;

        return Routes::config([
            'mobile_homepage' => [
                'path' => '/',
                'host' => 'm.example.com',
                'controller' => [MainController::class, 'mobileHomepage'],
            ],
            'homepage' => [
                'path' => '/',
                'controller' => [MainController::class, 'homepage'],
            ],
        ]);

The value of the ``host`` option can include parameters (which is useful in
multi-tenant applications) and these parameters can be validated too with
``requirements``:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/MainController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class MainController extends AbstractController
        {
            #[Route(
                '/',
                name: 'mobile_homepage',
                host: '{subdomain}.example.com',
                defaults: ['subdomain' => 'm'],
                requirements: ['subdomain' => 'm|mobile'],
            )]
            public function mobileHomepage(): Response
            {
                // ...
            }

            #[Route('/', name: 'homepage')]
            public function homepage(): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        mobile_homepage:
            path:       /
            host:       "{subdomain}.example.com"
            controller: App\Controller\MainController::mobileHomepage
            defaults:
                subdomain: m
            requirements:
                subdomain: m|mobile

        homepage:
            path:       /
            controller: App\Controller\MainController::homepage

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\MainController;

        return Routes::config([
            'mobile_homepage' => [
                'path' => '/',
                'host' => '{subdomain}.example.com',
                'controller' => [MainController::class, 'mobileHomepage'],
                'defaults' => ['subdomain' => 'm'],
                'requirements' => ['subdomain' => 'm|mobile'],
            ],
            'homepage' => [
                'path' => '/',
                'controller' => [MainController::class, 'homepage'],
            ],
        ]);

In the above example, the ``subdomain`` parameter defines a default value because
otherwise you need to include a subdomain value each time you generate a URL using
these routes.

.. tip::

    You can also set the ``host`` option when :ref:`importing routes <routing-route-groups>`
    to make all of them require that host name.

.. note::

    When using sub-domain routing, you must set the ``Host`` HTTP header in
    :doc:`functional tests </testing>` or routes won't match::

        $crawler = $client->request(
            'GET',
            '/',
            [],
            [],
            ['HTTP_HOST' => 'm.example.com']
            // or get the value from some configuration parameter:
            // ['HTTP_HOST' => 'm.'.$client->getContainer()->getParameter('domain')]
        );

.. tip::

    You can also use the inline defaults and requirements format in the
    ``host`` option: ``{subdomain<m|mobile>?m}.example.com``

.. _i18n-routing:

Localized Routes (i18n)
-----------------------

If your application is translated into multiple languages, each route can define
a different URL for each :ref:`translation locale <translation-locale>`. This
avoids the need for duplicating routes, which also reduces potential bugs:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/CompanyController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class CompanyController extends AbstractController
        {
            #[Route(path: [
                'en' => '/about-us',
                'nl' => '/over-ons'
                // optionally, you can define a path without a locale. It will be used
                // for any locale that does not match the locales above
                '/about-us',
            ], name: 'about_us')]
            public function about(): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        about_us:
            path:
                en: /about-us
                nl: /over-ons
            controller: App\Controller\CompanyController::about

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\CompanyController;

        return Routes::config([
            'about_us' => [
                'path' => [
                    'en' => '/about-us',
                    'nl' => '/over-ons',
                    // optionally, you can define a path without a locale. It will be used
                    // for any locale that does not match the locales above
                    '/about-us',
                ],
                'controller' => [CompanyController::class, 'about'],
            ],
        ]);

.. note::

    When using PHP attributes for localized routes, you have to use the ``path``
    named parameter to specify the array of paths.

When a localized route is matched, Symfony uses the same locale automatically
during the entire request.

.. tip::

    When the application uses full "language + territory" locales (e.g. ``fr_FR``,
    ``fr_BE``), if the URLs are the same in all related locales, routes can use
    only the language part (e.g. ``fr``) to avoid repeating the same URLs.

A common requirement for internationalized applications is to prefix all routes
with a locale. This can be done by defining a different prefix for each locale
(and setting an empty prefix for your default locale if you prefer it):

.. configuration-block::

    .. code-block:: yaml

        # config/routes.yaml
        controllers:
            prefix:
                en: '' # don't prefix URLs for English, the default locale
                nl: '/nl'
            resource: routing.controllers

    .. code-block:: php

        // config/routes/attributes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return Routes::config([
            'controllers' => [
                'resource' => '../../src/Controller/',
                'type' => 'attribute',
                'prefix' => [
                    'en' => '', // don't prefix URLs for English, the default locale
                    'nl' => '/nl',
                ],
            ],
        ]);

.. note::

    If a route being imported includes the special :ref:`_locale <routing-locale-parameter>`
    parameter in its own definition, Symfony will only import it for that locale
    and not for the other configured locale prefixes.

    E.g. if a route contains ``locale: 'en'`` in its definition and it's being
    imported with ``en`` (prefix: empty) and ``nl`` (prefix: ``/nl``) locales,
    that route will be available only in the ``en`` locale and not in ``nl``.

Another common requirement is to host the website on a different domain
according to the locale. This can be done by defining a different host for each
locale.

.. configuration-block::

    .. code-block:: yaml

        # config/routes.yaml
        controllers:
            resource: routing.controllers
            host:
                en: 'www.example.com'
                nl: 'www.example.nl'

    .. code-block:: php

        // config/routes/attributes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return Routes::config([
            'controllers' => [
                'resource' => '../../src/Controller/',
                'type' => 'attribute',
                'host' => [
                    'en' => 'www.example.com',
                    'nl' => 'www.example.nl',
                ],
            ],
        ]);

.. _stateless-routing:

Stateless Routes
----------------

Sometimes, when an HTTP response should be cached, it is important to ensure
that this can happen. However, whenever a session is started during a request,
Symfony turns the response into a private non-cacheable response.

For details, see :doc:`/http_cache`.

Routes can configure a ``stateless`` boolean option in order to declare that the
session shouldn't be used when matching a request:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/MainController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\Routing\Attribute\Route;

        class MainController extends AbstractController
        {
            #[Route('/', name: 'homepage', stateless: true)]
            public function homepage(): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        homepage:
            controller: App\Controller\MainController::homepage
            path: /
            stateless: true

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\MainController;

        return Routes::config([
            'homepage' => [
                'controller' => [MainController::class, 'homepage'],
                'path' => '/',
                'stateless' => true,
            ],
        ]);

Now, if the session is used, the application will report it based on your
``kernel.debug`` parameter:

* ``enabled``: will throw an :class:`Symfony\\Component\\HttpKernel\\Exception\\UnexpectedSessionUsageException` exception
* ``disabled``: will log a warning

It will help you understand and hopefully fix unexpected behavior in your application.

.. _routing-generating-urls:

Generating URLs
---------------

Routing systems are bidirectional:

1. they associate URLs with controllers (as explained in the previous sections);
2. they generate URLs for a given route.

Generating URLs from routes allows you to not write the ``<a href="...">``
values manually in your HTML templates. Also, if the URL of some route changes,
you only have to update the route configuration and all links will be updated.

To generate a URL, you need to specify the name of the route (e.g.
``blog_show``) and the values of the parameters defined by the route (e.g.
``slug = my-blog-post``).

For that reason each route has an internal name that must be unique in the
application. If you don't set the route name explicitly with the ``name``
option, Symfony generates an automatic name based on the controller and action.

Symfony declares route aliases based on the FQCN if the target class has an
``__invoke()`` method that adds a route **and** if the target class defines
exactly one route. Symfony also automatically adds an alias for every method
that defines only one route. Consider the following class::

        // src/Controller/MainController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\Routing\Attribute\Route;

        final class MainController extends AbstractController
        {
            #[Route('/', name: 'homepage')]
            public function homepage(): Response
            {
                // ...
            }
        }

Symfony will add a route alias named ``App\Controller\MainController::homepage``.

Generating URLs in Controllers
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If your controller extends from the :ref:`AbstractController <the-base-controller-class-services>`,
use the ``generateUrl()`` helper::

    // src/Controller/BlogController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Routing\Attribute\Route;
    use Symfony\Component\Routing\Generator\UrlGeneratorInterface;

    class BlogController extends AbstractController
    {
        #[Route('/blog', name: 'blog_list')]
        public function list(): Response
        {
            // generate a URL with no route arguments
            $signUpPage = $this->generateUrl('sign_up');

            // generate a URL with route arguments
            $userProfilePage = $this->generateUrl('user_profile', [
                'username' => $user->getUserIdentifier(),
            ]);

            // generated URLs are "absolute paths" by default. Pass a third optional
            // argument to generate different URLs (e.g. an "absolute URL")
            $signUpPage = $this->generateUrl('sign_up', [], UrlGeneratorInterface::ABSOLUTE_URL);

            // when a route is localized, Symfony uses the current request locale by default
            // pass a different '_locale' value if you want to set the locale explicitly
            $signUpPageInDutch = $this->generateUrl('sign_up', ['_locale' => 'nl']);

            // ...
        }
    }

.. note::

    If you pass to the ``generateUrl()`` method some parameters that are not
    part of the route definition, they are included in the generated URL as a
    query string::

        $this->generateUrl('blog', ['page' => 2, 'category' => 'Symfony']);
        // the 'blog' route only defines the 'page' parameter; the generated URL is:
        // /blog/2?category=Symfony

.. warning::

    While objects are converted to string when used as placeholders, they are not
    converted when used as extra parameters. So, if you're passing an object (e.g. a Uuid)
    as the value of an extra parameter, you need to explicitly convert it to a string::

        $this->generateUrl('blog', ['uuid' => (string) $entity->getUuid()]);

If your controller does not extend from ``AbstractController``, you'll need to
:ref:`fetch services in your controller <controller-accessing-services>` and
follow the instructions of the next section.

.. _routing-generating-urls-in-services:

Generating URLs in Services
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Inject the ``router`` Symfony service into your own services and use its
``generate()`` method. When using :doc:`service autowiring </service_container/autowiring>`
you only need to add an argument in the service constructor and type-hint it with
the :class:`Symfony\\Component\\Routing\\Generator\\UrlGeneratorInterface` class::

    // src/Service/SomeService.php
    namespace App\Service;

    use Symfony\Component\Routing\Generator\UrlGeneratorInterface;

    class SomeService
    {
        public function __construct(
            private UrlGeneratorInterface $urlGenerator,
        ) {
        }

        public function someMethod(): void
        {
            // ...

            // generate a URL with no route arguments
            $signUpPage = $this->urlGenerator->generate('sign_up');

            // generate a URL with route arguments
            $userProfilePage = $this->urlGenerator->generate('user_profile', [
                'username' => $user->getUserIdentifier(),
            ]);

            // generated URLs are "absolute paths" by default. Pass a third optional
            // argument to generate different URLs (e.g. an "absolute URL")
            $signUpPage = $this->urlGenerator->generate('sign_up', [], UrlGeneratorInterface::ABSOLUTE_URL);

            // when a route is localized, Symfony uses the current request locale by default
            // pass a different '_locale' value if you want to set the locale explicitly
            $signUpPageInDutch = $this->urlGenerator->generate('sign_up', ['_locale' => 'nl']);
        }
    }

Generating URLs in Templates
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Read the section about :ref:`creating links between pages <templates-link-to-pages>`
in the main article about Symfony templates.

Generating URLs in JavaScript
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If your JavaScript code is included in a Twig template, you can use the
``path()`` and ``url()`` Twig functions to generate the URLs and store them in
JavaScript variables. The ``escape()`` filter is needed to escape any
non-JavaScript-safe values:

.. code-block:: html+twig

    <script>
        const route = "{{ path('blog_show', {slug: 'my-blog-post'})|escape('js') }}";
    </script>

If you need to generate URLs dynamically or if you are using pure JavaScript
code, this solution doesn't work. In those cases, consider using the
`FOSJsRoutingBundle`_.

.. _router-generate-urls-commands:

Generating URLs in Commands
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Generating URLs in commands works the same as
:ref:`generating URLs in services <routing-generating-urls-in-services>`. The
only difference is that commands are not executed in the HTTP context. Therefore,
if you generate absolute URLs, you'll get ``http://localhost/`` as the host name
instead of your real host name.

The solution is to configure the ``default_uri`` option to define the
"request context" used by commands when they generate URLs:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/routing.yaml
        framework:
            router:
                # ...
                default_uri: 'https://example.org/my/path/'

    .. code-block:: php

        // config/packages/routing.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'router' => [
                    'default_uri' => 'https://example.org/my/path/',
                ],
            ],
        ]);

Now you'll get the expected results when generating URLs in your commands::

    // src/Command/MyCommand.php
    namespace App\Command;

    use Symfony\Component\Console\Attribute\AsCommand;
    use Symfony\Component\Console\Style\SymfonyStyle;
    use Symfony\Component\Routing\Generator\UrlGeneratorInterface;
    // ...

    #[AsCommand(name: 'app:my-command')]
    class MyCommand
    {
        public function __construct(
            private UrlGeneratorInterface $urlGenerator,
        ) {
        }

        public function __invoke(SymfonyStyle $io): int
        {
            // generate a URL with no route arguments
            $signUpPage = $this->urlGenerator->generate('sign_up');

            // generate a URL with route arguments
            $userProfilePage = $this->urlGenerator->generate('user_profile', [
                'username' => $user->getUserIdentifier(),
            ]);

            // by default, generated URLs are "absolute paths". Pass a third optional
            // argument to generate different URIs (e.g. an "absolute URL")
            $signUpPage = $this->urlGenerator->generate('sign_up', [], UrlGeneratorInterface::ABSOLUTE_URL);

            // when a route is localized, Symfony uses the current request locale by default
            // pass a different '_locale' value if you want to set the locale explicitly
            $signUpPageInDutch = $this->urlGenerator->generate('sign_up', ['_locale' => 'nl']);

            // ...
        }
    }

.. note::

    By default, the URLs generated for web assets use the same ``default_uri``
    value, but you can change it with the ``asset.request_context.base_path``
    and ``asset.request_context.secure`` container parameters.

.. note::

    By default, routes generated outside the HTTP context use the
    :ref:`default locale <config-framework-default_locale>` as the value of the
    ``_locale`` parameter. You can override this by providing a different value
    for the ``_locale`` parameter when generating each route.

.. _routing-request-context-run-with:

Generating URLs for Another Host or Scheme
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``RequestContext::runWith()`` method was introduced in Symfony 8.2.

Some applications need to generate URLs for a host different from the one of the
current request. For example, a multi-tenant application sends emails to the
customers of each tenant with links that use the domain of that tenant.

Instead of changing the shared request context and restoring it manually, pass a
callback to the :method:`Symfony\\Component\\Routing\\RequestContext::runWith`
method. The given values are applied while the callback runs and the original
values are restored afterwards, even if the callback throws an exception::

    // src/Service/InvoiceLinkGenerator.php
    namespace App\Service;

    use App\Entity\Invoice;
    use Symfony\Component\Routing\Generator\UrlGeneratorInterface;

    class InvoiceLinkGenerator
    {
        public function __construct(
            private UrlGeneratorInterface $urlGenerator,
        ) {
        }

        public function invoiceUrl(Invoice $invoice): string
        {
            $generateUrl = fn () => $this->urlGenerator->generate(
                'invoice_show',
                ['id' => $invoice->getId()],
                UrlGeneratorInterface::ABSOLUTE_URL,
            );

            return $this->urlGenerator->getContext()->runWith(
                $generateUrl,
                host: $invoice->getTenant()->getDomain(),
                scheme: 'https',
            );
        }
    }

The method returns the value returned by the callback. In addition to ``host``
and ``scheme``, you can pass the ``baseUrl``, ``method``, ``httpPort``,
``httpsPort``, ``pathInfo``, ``queryString`` and ``parameters`` values. The
values you don't pass keep their current value.

The request context is shared by the URL generator and the URL matcher, so the
given values also apply when matching URLs inside the callback.

Checking if a Route Exists
~~~~~~~~~~~~~~~~~~~~~~~~~~

In highly dynamic applications, it may be necessary to check whether a route
exists before using it to generate a URL. In those cases, don't use the
:method:`Symfony\\Component\\Routing\\Router::getRouteCollection` method because
that regenerates the routing cache and slows down the application.

Instead, try to generate the URL and catch the
:class:`Symfony\\Component\\Routing\\Exception\\RouteNotFoundException` thrown
when the route doesn't exist::

    use Symfony\Component\Routing\Exception\RouteNotFoundException;

    // ...

    try {
        $url = $this->router->generate($routeName, $routeParameters);
    } catch (RouteNotFoundException $e) {
        // the route is not defined...
    }

.. _routing-force-https:

Forcing HTTPS on Generated URLs
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. note::

    If your server runs behind a proxy that terminates SSL, make sure to
    :doc:`configure Symfony to work behind a proxy </deployment/proxies>`.

    The configuration for the scheme is only used for non-HTTP requests.
    The ``schemes`` option together with incorrect proxy configuration will
    lead to a redirect loop.

By default, generated URLs use the same HTTP scheme as the current request.
In console commands, where there is no HTTP request, URLs use ``http`` by
default. You can change this per command (via the router's ``getContext()``
method) or globally with the :ref:`default_uri <config-framework-router-default-uri>`
option:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/routing.yaml
        framework:
            router:
                default_uri: 'https://example.org'

    .. code-block:: php

        // config/packages/routing.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'router' => [
                    'default_uri' => 'https://example.org',
                ],
            ],
        ]);

.. deprecated:: 8.1

    The ``router.request_context.scheme`` and ``router.request_context.host``
    container parameters were deprecated in Symfony 8.1. Use the
    ``framework.router.default_uri`` option instead.

Outside of console commands, use the ``schemes`` option to define the scheme of
each route explicitly:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/SecurityController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class SecurityController extends AbstractController
        {
            #[Route('/login', name: 'login', schemes: ['https'])]
            public function login(): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        login:
            path:       /login
            controller: App\Controller\SecurityController::login
            schemes:    [https]

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\SecurityController;

        return Routes::config([
            'login' => [
                'path' => '/login',
                'controller' => [SecurityController::class, 'login'],
                'schemes' => ['https'],
            ],
        ]);

The URL generated for the ``login`` route will always use HTTPS. This means that
when using the ``path()`` Twig function to generate URLs, you may get an
absolute URL instead of a relative URL if the HTTP scheme of the original
request is different from the scheme used by the route:

.. code-block:: twig

    {# if the current scheme is HTTPS, generates a relative URL: /login #}
    {{ path('login') }}

    {# if the current scheme is HTTP, generates an absolute URL to change
       the scheme: https://example.com/login #}
    {{ path('login') }}

The scheme requirement is also enforced for incoming requests. If you try to
access the ``/login`` URL with HTTP, you will automatically be redirected to the
same URL, but with the HTTPS scheme.

If you want to force a group of routes to use HTTPS, you can define the default
scheme when importing them. The following example forces HTTPS on all routes
defined as attributes:

.. configuration-block::

    .. code-block:: yaml

        # config/routes.yaml
        controllers:
            schemes: [https]
            resource: routing.controllers

    .. code-block:: php

        // config/routes/attributes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return Routes::config([
            'controllers' => [
                'resource' => '../../src/Controller/',
                'type' => 'attribute',
                'schemes' => ['https'],
            ],
        ]);

.. note::

    The Security component provides
    :ref:`another way to enforce HTTP or HTTPS <security-access-control-channel>`
    via the ``requires_channel`` setting.

.. _routing-signing-uris:

Signing URIs
~~~~~~~~~~~~

A signed URI is a URI that includes a hash value that depends on the contents of
the URI. This way, you can later check the integrity of the signed URI by
recomputing its hash value and comparing it with the hash included in the URI.

Creating and Checking Signed URIs
.................................

Symfony provides a utility to sign URIs via the :class:`Symfony\\Component\\HttpFoundation\\UriSigner`
service, which you can inject in your services or controllers::

    // src/Service/SomeService.php
    namespace App\Service;

    use Symfony\Component\HttpFoundation\UriSigner;

    class SomeService
    {
        public function __construct(
            private UriSigner $uriSigner,
        ) {
        }

        public function someMethod(): void
        {
            // ...

            // generate a URL yourself or get it somehow...
            $url = 'https://example.com/foo/bar?sort=desc';

            // sign the URL (it adds a query parameter called '_hash')
            $signedUrl = $this->uriSigner->sign($url);
            // $url = 'https://example.com/foo/bar?sort=desc&_hash=e4a21b9'
        }
    }

In Twig templates, use the :ref:`sign_url <reference-twig-filter-sign-url>`
filter. It takes the same optional
:ref:`expiration <routing-expiring-signed-uris>` as the ``sign()`` method:

.. code-block:: html+twig

    {# the URL must be absolute (generated with url() instead of path()) because
       signatures are checked against the absolute URL of the request; without
       an argument, the link uses the default expiration configured in the
       "framework.uri_signer.expiration" option #}
    <a href="{{ url('ticket_show', {id: ticket.id})|sign_url }}">Your ticket</a>

    {# this link expires one day after the conference ends #}
    {% set expiration = ticket.conference.endsAt|date_modify('+1 day') %}
    <a href="{{ url('ticket_show', {id: ticket.id})|sign_url(expiration) }}">
        Your ticket
    </a>

.. versionadded:: 8.2

    The ``sign_url`` Twig filter was introduced in Symfony 8.2.

To verify a signed URI, use ``check()``::

    $this->uriSigner->check($signedUrl);

If you already have the current ``Request`` object, you can use ``checkRequest()``
instead::

    $this->uriSigner->checkRequest($request);

.. tip::

    Use the ``verify()`` method instead of ``check()`` if you also want to know
    the reason(s) :ref:`why a signature is not valid <routing-verifying-signed-uris>`.

.. _routing-expiring-signed-uris:

Expiring Signed URIs
....................

For security reasons, signed URIs often expire after a certain amount of time
(for example, when used to reset user credentials)::

    // sign the URL with an explicit expiration date
    $signedUrl = $this->uriSigner->sign($url, new \DateTimeImmutable('2050-01-01'));
    // $signedUrl = 'https://example.com/foo/bar?sort=desc&_expiration=2524608000&_hash=e4a21b9'

You can also pass a ``DateInterval`` (which is added to the current date and
time) or a Unix timestamp::

    $signedUrl = $this->uriSigner->sign($url, new \DateInterval('PT10S'));  // valid for 10 seconds from now
    // $signedUrl = 'https://example.com/foo/bar?sort=desc&_expiration=1712414278&_hash=e4a21b9'

    $signedUrl = $this->uriSigner->sign($url, 4070908800); // timestamp for the date 2099-01-01
    // $signedUrl = 'https://example.com/foo/bar?sort=desc&_expiration=4070908800&_hash=e4a21b9'

.. note::

    The expiration date and time is included in signed URIs as the
    ``_expiration`` query parameter, using a Unix timestamp.

Instead of passing an expiration when signing each URI, you can configure a
default expiration time applied to all signed URIs:

    .. code-block:: yaml

        # config/packages/framework.yaml
        framework:
            # ...
            uri_signer:
                expiration: 600 # default expiration in seconds (10 minutes)

.. deprecated:: 8.2

    Not passing an expiration to ``UriSigner::sign()`` is deprecated since
    Symfony 8.2 and will be required in Symfony 9.0.

Creating Single-Use Signed URIs
...............................

.. versionadded:: 8.2

    The ``$version`` argument of ``UriSigner::sign()`` was introduced in Symfony 8.2.

By default, a signed URI can be used as many times as you want until it expires.
If you want a URI to become invalid as soon as the action it grants has been
performed (e.g. a password reset link), pass a ``$version`` argument to
:method:`Symfony\\Component\\HttpFoundation\\UriSigner::sign`. The version is a
token bound to some state that changes once the URI is used, so the signature no
longer matches after that state changes::

    // sign a password reset link using the user's current password hash as the version
    $signedUrl = $this->uriSigner->sign(
        'https://example.com/reset-password?user=123',
        new \DateTimeImmutable('+30 minutes'),
        $user->getPassword(),
    );

    // before the user resets their password, the signature is valid
    $this->uriSigner->verify($request, $user->getPassword());

    // after the user changes their password, the same URI no longer verifies
    // because the version (the password hash) has changed
    $this->uriSigner->verify($request, $user->getPassword()); // throws UnverifiedSignedUriException

The same ``$version`` argument is also available on the ``check()`` and
``checkRequest()`` methods.

.. _routing-verifying-signed-uris:

Verifying Signed URIs
.....................

If you need to know the reason why a signed URI is invalid, not only whether it's
valid or not, you can use the ``verify()`` method which throws exceptions on failure::

    use Symfony\Component\HttpFoundation\Exception\ExpiredSignedUriException;
    use Symfony\Component\HttpFoundation\Exception\UnsignedUriException;
    use Symfony\Component\HttpFoundation\Exception\UnverifiedSignedUriException;

    try {
        $uriSigner->verify($uri); // $uri can be a string or Request object
        // ...
    } catch (UnsignedUriException) {
        // the URI isn't signed
    } catch (UnverifiedSignedUriException) {
        // the URI is signed but the signature is invalid
    } catch (ExpiredSignedUriException) {
        // the URI is signed but expired
    }

.. tip::

    If ``symfony/clock`` is installed, it is used when generating and verifying
    expiration dates. This allows you to :ref:`mock the current time in your tests <clock_writing-tests>`.

.. _routing-signed-uris-attribute:

Controller Attributes to Verify Signed URIs
...........................................

Instead of calling ``check()`` or ``verify()`` manually on the URI signer, you
can validate incoming requests declaratively with the ``#[IsSignatureValid]`` attribute::

    // src/Controller/SomeController.php
    // ...

    use Symfony\Component\HttpKernel\Attribute\IsSignatureValid;

    #[IsSignatureValid]
    public function someAction(): Response
    {
        // if the request is unsigned, has an invalid signature or
        // has expired, a SignedUriException is thrown
        // ...
    }

By default, every request is validated. Use the ``methods`` option to validate
only specific HTTP methods::

    // only validate POST requests
    #[IsSignatureValid(methods: 'POST')]
    public function createItem(): Response

    // validate both POST and PUT requests
    #[IsSignatureValid(methods: ['POST', 'PUT'])]
    public function updateItem(): Response

You can also apply ``#[IsSignatureValid]`` at the controller class level to
validate the URI signatures of all its actions::

    // src/Controller/SecureController.php
    // ...

    #[IsSignatureValid]
    class SecureController extends AbstractController
    {
        // ...
    }

To handle invalid signatures in the controller instead (e.g. to send a new link
when the previous one expired), add a nullable argument typed with
``SignedUriException``. To handle only some failures, type the argument with
one of its subclasses:
:class:`Symfony\\Component\\HttpFoundation\\Exception\\ExpiredSignedUriException`,
:class:`Symfony\\Component\\HttpFoundation\\Exception\\UnsignedUriException` or
:class:`Symfony\\Component\\HttpFoundation\\Exception\\UnverifiedSignedUriException`::

    use Symfony\Component\HttpFoundation\Exception\ExpiredSignedUriException;
    // ...

    #[IsSignatureValid]
    public function verifyEmail(
        ?ExpiredSignedUriException $linkExpired = null,
    ): Response {
        // unsigned and tampered links still result in an error page
        if (null !== $linkExpired) {
            // ... send a new link
            $this->addFlash('error', 'This link has expired. We sent you a new one.');

            return $this->redirectToRoute('app_login');
        }

        // ...
    }

Read more about it in :ref:`controller-attribute-failures`.

.. versionadded:: 8.2

    Passing the invalid signature exception to the controller was introduced
    in Symfony 8.2.

.. _routing-signed-uris-secret-rotation:

Rotating the Secret of Signed URIs
..................................

By default, URIs are signed with the
:ref:`kernel.secret <configuration-framework-secret>` parameter. To sign them
with another secret without breaking the signed URIs that are still in use (e.g.
the ones sent by email or cached in pages that use ESI), list the new secret
first and the previous one after it in the ``uri_signer.secret`` option:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/framework.yaml
        framework:
            uri_signer:
                # the first secret signs new URIs, all of them verify
                secret: ['%env(URI_SIGNER_SECRET)%', '%kernel.secret%']

    .. code-block:: php

        // config/packages/framework.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'uri_signer' => [
                    // the first secret signs new URIs, all of them verify
                    'secret' => [env('URI_SIGNER_SECRET'), param('kernel.secret')],
                ],
            ],
        ]);

Remove the previous secret once all the URIs signed with it have expired. URIs
without an expiration are valid until you remove the secret used to sign them.

.. versionadded:: 8.2

    The ``uri_signer.secret`` option was introduced in Symfony 8.2.

Troubleshooting
---------------

Here are some common errors you might see while working with routing:

.. code-block:: text

    Controller "App\\Controller\\BlogController::show()" requires that you
    provide a value for the "$slug" argument.

This happens when your controller method has an argument (e.g. ``$slug``)::

    public function show(string $slug): Response
    {
        // ...
    }

But your route path does *not* have a ``{slug}`` parameter (e.g. it is
``/blog/show``). Add a ``{slug}`` to your route path: ``/blog/show/{slug}`` or
give the argument a default value (i.e. ``$slug = null``).

.. code-block:: text

    Some mandatory parameters are missing ("slug") to generate a URL for route
    "blog_show".

This means that you're trying to generate a URL to the ``blog_show`` route but
you are *not* passing a ``slug`` value (which is required, because it has a
``{slug}`` parameter in the route path). To fix this, pass a ``slug`` value when
generating the route::

    $this->generateUrl('blog_show', ['slug' => 'slug-value']);

or, in Twig:

.. code-block:: twig

    {{ path('blog_show', {slug: 'slug-value'}) }}

Learn more about Routing
------------------------

.. toctree::
    :maxdepth: 1
    :glob:

    routing/*

.. _`PHP regular expressions`: https://www.php.net/manual/en/book.pcre.php
.. _`PCRE Unicode properties`: https://www.php.net/manual/en/regexp.reference.unicode.php
.. _`FOSJsRoutingBundle`: https://github.com/FriendsOfSymfony/FOSJsRoutingBundle
.. _`backed enumerations`: https://www.php.net/manual/en/language.enumerations.backed.php
