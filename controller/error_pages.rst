How to Customize Error Pages
============================

In Symfony applications, all errors are treated as exceptions, no matter if they
are a 404 Not Found error or a fatal error triggered by throwing some exception
in your code.

In the :ref:`development environment <configuration-environments>`,
Symfony catches all the exceptions and displays a special **exception page**
with lots of debug information to help you discover the root problem:

.. image:: /_images/controller/error_pages/exceptions-in-dev-environment.png
    :alt: A typical exception page in the development environment with the full stacktrace and log information.
    :class: with-browser

Since these pages contain a lot of sensitive internal information, Symfony won't
display them in the production environment. Instead, it'll show a minimal and
generic **error page**:

.. image:: /_images/controller/error_pages/errors-in-prod-environment.png
    :alt: A typical error page in the production environment.
    :class: with-browser

Error pages for the production environment can be customized in different ways
depending on your needs:

#. If you only want to change the contents and styles of the error pages to match
   the rest of your application, :ref:`override the default error templates <use-default-error-controller>`;

#. If you want to change the contents of non-HTML error output,
   :ref:`create a new normalizer <overriding-non-html-error-output>`;

#. If you also want to change the logic used by Symfony to generate error pages,
   :ref:`override the default error controller <custom-error-controller>`;

#. If you need total control of exception handling to run your own logic,
   :ref:`use the kernel.exception event <use-kernel-exception-event>`.

.. _use-default-error-controller:
.. _using-the-default-errorcontroller:

Overriding the Default Error Templates
--------------------------------------

You can use the built-in Twig error renderer to override the default error
templates. Both the TwigBundle and TwigBridge need to be installed for this. Run
this command to ensure both are installed:

.. code-block:: terminal

    $ composer require symfony/twig-pack

When the error page loads, :class:`Symfony\\Bridge\\Twig\\ErrorRenderer\\TwigErrorRenderer`
is used to render a Twig template to show the user.

.. _controller-error-pages-by-status-code:

This renderer uses the HTTP status code and the following
logic to determine the template filename:

#. Look for a template for the given status code (like ``error500.html.twig``);

#. If the previous template doesn't exist, discard the status code and look for
   a generic error template (``error.html.twig``).

.. _overriding-or-adding-templates:

To override these templates, rely on the standard Symfony method for
:ref:`overriding templates that live inside a bundle <override-templates>` and
put them in the ``templates/bundles/TwigBundle/Exception/`` directory.

A typical project that returns HTML pages might look like this:

.. code-block:: text

    templates/
    └─ bundles/
       └─ TwigBundle/
          └─ Exception/
             ├─ error404.html.twig
             ├─ error403.html.twig
             └─ error.html.twig      # All other HTML errors (including 500)

Example 404 Error Template
--------------------------

To override the 404 error template for HTML pages, create a new
``error404.html.twig`` template located at ``templates/bundles/TwigBundle/Exception/``:

.. code-block:: html+twig

    {# templates/bundles/TwigBundle/Exception/error404.html.twig #}
    {% extends 'base.html.twig' %}

    {% block body %}
        <h1>Page not found</h1>

        <p>
            The requested page couldn't be located. Check for any URL
            misspelling or <a href="{{ path('homepage') }}">return to the homepage</a>.
        </p>
    {% endblock %}

In case you need them, the ``TwigErrorRenderer`` passes some information to
the error template via the ``status_code`` and ``status_text`` variables that
store the HTTP status code and message respectively.

.. tip::

    You can customize the status code of an exception by implementing
    :class:`Symfony\\Component\\HttpKernel\\Exception\\HttpExceptionInterface`
    and its required ``getStatusCode()`` method. Otherwise, the ``status_code``
    will default to ``500``.

Additionally, you have access to the :class:`Symfony\\Component\\HttpKernel\\Exception\\HttpException`
object via the ``exception`` Twig variable. For example, if the exception sets a
message (e.g. using ``throw $this->createNotFoundException('The product does not exist')``),
use ``{{ exception.message }}`` to print that message. You can also output the
stack trace using ``{{ exception.traceAsString }}``, but don't do that for end
users because the trace contains sensitive data.

.. tip::

    PHP errors are turned into exceptions as well by default, so you can also
    access these error details using ``exception``.

Use ``exception.class`` to show a different message for a specific exception
while keeping a single template per status code. This variable stores the fully
qualified class name of the original exception. For example, when users submit
a form with an invalid CSRF token to a controller that uses the
:ref:`#[IsCsrfTokenValid] <csrf-controller-attributes>` attribute, Symfony
returns a 403 error, the same as for any other denied access. The
``error403.html.twig`` template can tell both cases apart:

.. code-block:: html+twig

    {# templates/bundles/TwigBundle/Exception/error403.html.twig #}
    {% extends 'base.html.twig' %}

    {% block body %}
        {# in Twig strings, backslashes must be escaped #}
        {% if exception.class == 'Symfony\\Component\\Security\\Http\\Exception\\InvalidCsrfTokenException' %}
            <p>Your session expired. Reload the page and try again.</p>
        {% else %}
            <p>You are not allowed to access this page.</p>
        {% endif %}
    {% endblock %}

Security & 404 Pages
--------------------

Due to the order of how routing and security are loaded, security information will
*not* be available on your 404 pages. This means that it will appear as if your
user is logged out on the 404 page (it will work while testing, but not in production).

.. _testing-error-pages:

Testing Error Pages during Development
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

While you're in the development environment, Symfony shows the big *exception*
page instead of your shiny new customized error page. So, how can you see
what it looks like and debug it?

Fortunately, the default ``ErrorController`` allows you to preview your
*error* pages during development.

To use this feature, you need to load some special routes provided by FrameworkBundle
(if the application uses :ref:`Symfony Flex <symfony-flex>` they are loaded
automatically when installing ``symfony/framework-bundle``):

.. configuration-block::

    .. code-block:: yaml

        # config/routes/framework.yaml
        when@dev:
            _errors:
                resource: '@FrameworkBundle/Resources/config/routing/errors.php'
                type:     php
                prefix:   /_error

    .. code-block:: php

        // config/routes/framework.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return Routes::config([
            'when@dev' => [
                '_errors' => [
                    'resource' => '@FrameworkBundle/Resources/config/routing/errors.php',
                    'type' => 'php',
                    'prefix' => '/_error',
                ],
            ],
        ]);

With this route added, you can use URLs like these to preview the *error* page
for a given status code as HTML or for a given status code and format (you might
need to replace ``http://localhost/`` with the host used in your local setup):

* ``http://localhost/_error/{statusCode}`` for HTML
* ``http://localhost/_error/{statusCode}.{format}`` for any other format

.. _overriding-non-html-error-output:

Overriding Error Output for Non-HTML Formats
--------------------------------------------

To override non-HTML error output, the Serializer component needs to be installed.

.. code-block:: terminal

    $ composer require symfony/serializer-pack

The Serializer component has a built-in ``FlattenException`` normalizer
(:class:`Symfony\\Component\\Serializer\\Normalizer\\ProblemNormalizer`) and
JSON/XML/CSV/YAML encoders. When your application throws an exception, Symfony
can output it in one of those formats. If you want to change the output
contents, create a new :doc:`normalizer </serializer/custom_normalizer>` that
supports the ``FlattenException`` input::

    # src/Serializer/MyCustomProblemNormalizer.php
    namespace App\Serializer;

    use Symfony\Component\ErrorHandler\Exception\FlattenException;
    use Symfony\Component\Serializer\Normalizer\NormalizerInterface;

    class MyCustomProblemNormalizer implements NormalizerInterface
    {
        public function normalize($exception, ?string $format = null, array $context = []): array
        {
            return [
                'content' => 'This is my custom problem normalizer.',
                'exception'=> [
                    'message' => $exception->getMessage(),
                    'code' => $exception->getStatusCode(),
                ],
            ];
        }

        public function supportsNormalization($data, ?string $format = null, array $context = []): bool
        {
            return $data instanceof FlattenException;
        }
    }

.. _custom-error-controller:
.. _replacing-the-default-errorcontroller:

Overriding the Default ErrorController
--------------------------------------

If you need a little more flexibility beyond overriding the template,
then you can change the controller that renders the error page. For example,
you might need to pass some additional variables into your template.

To do this, create a new controller anywhere in your application and set
the :ref:`framework.error_controller <config-framework-error_controller>`
configuration option to point to it:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/framework.yaml
        framework:
            error_controller: App\Controller\ErrorController::show

    .. code-block:: php

        // config/packages/framework.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Controller\ErrorController;

        return App::config([
            'framework' => [
                'error_controller' => [ErrorController::class, 'show'],
            ],
        ]);

The :class:`Symfony\\Component\\HttpKernel\\EventListener\\ErrorListener`
class used by the FrameworkBundle as a listener of the ``kernel.exception`` event creates
the request that will be dispatched to your controller. In addition, your controller
will be passed two parameters:

``exception``
    The original :phpclass:`Throwable` instance being handled.

``logger``
    A :class:`\\Symfony\\Component\\HttpKernel\\Log\\DebugLoggerInterface`
    instance which may be ``null`` in some circumstances.

.. tip::

    The :ref:`error page preview <testing-error-pages>` also works for
    your own controllers set up this way.

.. _use-kernel-exception-event:

Working with the ``kernel.exception`` Event
-------------------------------------------

When an exception is thrown, the :class:`Symfony\\Component\\HttpKernel\\HttpKernel`
class catches it and dispatches a :ref:`kernel.exception <kernel-kernel.exception>`
event. This gives you the power to convert the exception into a ``Response`` in
a few different ways.

Working with this event is actually much more powerful than what has been explained
before, but also requires a thorough understanding of Symfony internals. Suppose
that your code throws specialized exceptions with a particular meaning to your
application domain.

:doc:`Writing your own event listener </event_dispatcher>`
for the ``kernel.exception`` event allows you to have a closer look at the exception
and take different actions depending on it. Those actions might include logging
the exception, redirecting the user to another page or rendering specialized
error pages.

.. note::

    If your listener calls ``setResponse()`` on the
    :class:`Symfony\\Component\\HttpKernel\\Event\\ExceptionEvent`
    event, propagation will be stopped and the response will be sent to
    the client.

This approach allows you to create centralized and layered error handling:
instead of catching (and handling) the same exceptions in various controllers
again and again, you can have only one (or several) listeners handle them.

.. tip::

    See the :class:`Symfony\\Component\\Security\\Http\\Firewall\\ExceptionListener`
    class code for a real example of an advanced listener of this type. This
    listener handles various security-related exceptions that are thrown in
    your application (like :class:`Symfony\\Component\\Security\\Core\\Exception\\AccessDeniedException`)
    and takes measures like redirecting the user to the login page, logging them
    out and other things.

Dumping Error Pages as Static HTML Files
----------------------------------------

If an error occurs before reaching your Symfony application, web servers display
their own default error pages instead of your custom ones. Dumping your application's
error pages to static HTML ensures users always see your defined pages and improves
performance by allowing the server to deliver errors instantly without calling
your application.

Symfony provides the following command to turn your error pages into static HTML files:

.. code-block:: terminal

    # the first argument is the path where the HTML files are stored
    $ APP_ENV=prod php bin/console error:dump var/cache/prod/error_pages/

    # by default, it generates the pages of all 4xx and 5xx errors, but you can
    # pass a list of HTTP status codes to only generate those
    $ APP_ENV=prod php bin/console error:dump var/cache/prod/error_pages/ 401 403 404 500

You must also configure your web server to use these generated pages. For example,
if you use Nginx:

.. code-block:: nginx

    # /etc/nginx/conf.d/example.com.conf
    server {
        # Existing server configuration
        # ...

        # Serve static error pages
        error_page 400 /error_pages/400.html;
        error_page 401 /error_pages/401.html;
        # ...
        error_page 510 /error_pages/510.html;
        error_page 511 /error_pages/511.html;

        location ^~ /error_pages/ {
            root /path/to/your/symfony/var/cache/error_pages;
            internal; # prevent direct URL access
        }
    }

.. _error-pages-csp:

Error Pages and Content Security Policy
---------------------------------------

A strict `Content Security Policy`_ (CSP) blocks the inline scripts and styles
that don't include a nonce. This breaks the exception page shown in debug mode
and the default error page shown when your application doesn't define its own
error templates.

To fix this, create a listener of the
:ref:`kernel.exception event <use-kernel-exception-event>` that passes the
nonces of your CSP (e.g. the ones generated by `NelmioSecurityBundle`_) to the
:method:`Symfony\\Component\\ErrorHandler\\ErrorRenderer\\HtmlErrorRenderer::setNonce`
method of the HTML error renderer::

    // src/EventListener/ErrorPageCspListener.php
    namespace App\EventListener;

    use App\Security\CspNonceProvider;
    use Symfony\Component\DependencyInjection\Attribute\Autowire;
    use Symfony\Component\ErrorHandler\ErrorRenderer\HtmlErrorRenderer;
    use Symfony\Component\EventDispatcher\Attribute\AsEventListener;
    use Symfony\Component\HttpKernel\Event\ExceptionEvent;

    #[AsEventListener]
    final class ErrorPageCspListener
    {
        public function __construct(
            #[Autowire(service: 'error_renderer.html')]
            private HtmlErrorRenderer $errorRenderer,
            private CspNonceProvider $cspNonceProvider,
        ) {
        }

        public function __invoke(ExceptionEvent $event): void
        {
            // the first closure returns the nonce of scripts and the second one
            // the nonce of styles; omit the second closure if both use the same
            // nonce. Closures are only called when the error page is rendered
            $this->errorRenderer->setNonce(
                fn (): string => $this->cspNonceProvider->getNonce('script'),
                fn (): string => $this->cspNonceProvider->getNonce('style'),
            );
        }
    }

.. versionadded:: 8.2

    The ``setNonce()`` method of ``HtmlErrorRenderer`` was introduced in
    Symfony 8.2.

.. _`Content Security Policy`: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP
.. _`NelmioSecurityBundle`: https://github.com/nelmio/NelmioSecurityBundle
