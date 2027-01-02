Profiler
========

The profiler is a powerful **development tool** that gives detailed information
about the execution of any request.

.. danger::

    **Never** enable the profiler in production environments
    as it will lead to major security vulnerabilities in your project.

Installation
------------

In applications using :ref:`Symfony Flex <symfony-flex>`, run this command to
install the ``profiler`` :ref:`Symfony pack <symfony-packs>` before using it:

.. code-block:: terminal

    $ composer require --dev symfony/profiler-pack

Now, browse any page of your application in the development environment to let
the profiler collect information. Then, click on any element of the debug
toolbar injected at the bottom of your pages to open the web interface of the
Symfony Profiler, which will look like this:

.. image:: /_images/profiler/web-interface.png
    :alt: The Symfony Web profiler page.
    :class: with-browser

The profiler opens in an overlay on top of the current page, so you don't lose
the state of the page or its list of AJAX requests. Press ``Esc`` or click the
"Close" button to go back to the page. Don't use the "Back" button of the
browser, because it leaves the current page.

To open the profiler in a separate tab, press ``Ctrl`` (or ``Cmd`` on macOS)
while clicking on the toolbar or use the "Open in a new tab" link of the
overlay. If your application blocks the ``<iframe>`` used by the overlay (e.g.
with the ``Content-Security-Policy`` or ``X-Frame-Options`` headers), the
profiler replaces the current page instead.

.. versionadded:: 8.3

    Opening the profiler in an overlay was introduced in Symfony 8.3.

.. note::

    The debug toolbar is only injected into HTML responses. For other kinds of
    content (e.g. JSON responses in API requests) the profiler URL is available
    in the ``X-Debug-Token-Link`` HTTP response header. Browse the ``/_profiler``
    URL to see all profiles.

The ``Method`` filter of the profiler search form accepts several HTTP methods.
For example, select ``POST`` and ``PUT`` to find the requests that used any of
them. To share this search, use a URL like ``/_profiler/search?method=POST,PUT``
(the ``method[]=POST&method[]=PUT`` syntax works too).

.. versionadded:: 8.3

    Filtering profiles by multiple HTTP methods was introduced in Symfony 8.3.

.. note::

    To limit the storage used by profiles on disk, they are probabilistically
    removed after 2 days.

Accessing Profiling Data Programmatically
-----------------------------------------

Most of the time, the profiler information is accessed and analyzed using its
web-based interface. However, you can also retrieve profiling information
programmatically thanks to the methods provided by the ``profiler`` service
(e.g. to check that data in :ref:`functional tests <testing-profiler-data>`).

When the response object is available, use the
:method:`Symfony\\Component\\HttpKernel\\Profiler\\Profiler::loadProfileFromResponse`
method to access its associated profile::

    // ... $profiler is the 'profiler' service
    $profile = $profiler->loadProfileFromResponse($response);

.. note::

    The ``profiler`` service will be :doc:`autowired </service_container/autowiring>`
    automatically when type-hinting any service argument with the
    :class:`Symfony\\Component\\HttpKernel\\Profiler\\Profiler` class.

When the profiler stores data about a request, it also associates a token with it;
this token is available in the ``X-Debug-Token`` HTTP header of the response.
Using this token, you can access the profile of any past response thanks to the
:method:`Symfony\\Component\\HttpKernel\\Profiler\\Profiler::loadProfile` method::

    $token = $response->headers->get('X-Debug-Token');
    $profile = $profiler->loadProfile($token);

.. tip::

    When the profiler is enabled but not the web debug toolbar, inspect the page
    with your browser's developer tools to get the value of the ``X-Debug-Token``
    HTTP header.

The ``profiler`` service also provides the
:method:`Symfony\\Component\\HttpKernel\\Profiler\\Profiler::find` method to
look for tokens based on some criteria::

    // gets the latest 10 tokens
    $tokens = $profiler->find('', '', 10, '', '', '');

    // gets the latest 10 tokens for all URLs containing /admin/
    $tokens = $profiler->find('', '/admin/', 10, '', '', '');

    // gets the latest 10 tokens for all URLs not containing /api/
    $tokens = $profiler->find('', '!/api/', 10, '', '', '');

    // gets the latest 10 tokens for local POST requests
    $tokens = $profiler->find('127.0.0.1', '', 10, 'POST', '', '');

    // gets the latest 10 tokens for requests that happened between 2 and 4 days ago
    $tokens = $profiler->find('', '', 10, '', '4 days ago', '2 days ago');

Data Collectors
---------------

The profiler gets its information using some services called "data collectors".
Symfony comes with several collectors that get information about the request,
the logger, the routing, the cache, etc.

Run this command to get the list of collectors currently enabled in your app:

.. code-block:: terminal

    $ php bin/console debug:container --tag=data_collector

You can also :ref:`create your own data collector <profiler-data-collector>` to
store any data generated by your app and display it in the debug toolbar and the
profiler web interface.

.. _profiler-timing-execution:

Timing the Execution of the Application
---------------------------------------

If you want to measure the time some tasks take in your application, there's no
need to create a custom data collector. Instead, use the built-in utilities to
:ref:`profile Symfony applications <profiling-applications>`.

.. tip::

    Consider using a professional profiler such as `Blackfire`_ to measure and
    analyze the execution of your application in detail.

.. _enabling-the-profiler-programmatically:

Enabling the Profiler Programmatically or Conditionally
-------------------------------------------------------

Symfony Profiler can be enabled and disabled programmatically. You can use the ``enable()``
and ``disable()`` methods of the :class:`Symfony\\Component\\HttpKernel\\Profiler\\Profiler`
class in your controllers to manage the profiler programmatically::

    use Symfony\Component\HttpKernel\Profiler\Profiler;
    // ...

    class DefaultController
    {
        // ...

        public function someMethod(?Profiler $profiler): Response
        {
            // $profiler won't be set if your environment doesn't have the profiler (like prod, by default)
            if (null !== $profiler) {
                // if it exists, disable the profiler for this particular controller action
                $profiler->disable();
            }

            // ...
        }
    }

In order for the profiler to be injected into your controller you need to
create an alias pointing to the existing ``profiler`` service:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        when@dev:
            services:
                Symfony\Component\HttpKernel\Profiler\Profiler: '@profiler'

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Symfony\Component\HttpKernel\Profiler\Profiler;

        return App::config([
            'when@dev' => [
                'services' => [
                    Profiler::class => [
                        'alias' => 'profiler',
                    ],
                ],
            ],
        ]);

.. _enabling-the-profiler-conditionally:

Enabling the Profiler Conditionally
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Instead of enabling the profiler programmatically as explained in the previous
section, you can also enable it when a certain condition is met (e.g. a certain
parameter is included in the URL):

.. code-block:: yaml

    # config/packages/web_profiler.yaml
    when@dev:
        framework:
            profiler:
                collect: false
                collect_parameter: 'profile'

.. code-block:: php

    // config/packages/web_profiler.php
    namespace Symfony\Component\DependencyInjection\Loader\Configurator;

    return App::config([
        'when@dev' => [
            'framework' => [
                'profiler' => [
                    'collect' => false,
                    'collect_parameter' => 'profile',
                ],
            ],
        ],
    ]);

This configuration disables the profiler by default (``collect: false``) to
improve the application performance, but enables it for requests that include a
query parameter called ``profile`` (you can freely choose this query parameter name).

In addition to the query parameter, this feature also works when submitting a
form field with that name (useful to enable the profiler in ``POST`` requests)
or when including it as a request attribute.

.. _profiler-excluded-requests:

Excluding Requests from the Profiler
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``excluded_paths`` and ``excluded_http_codes`` options were introduced
    in Symfony 8.2.

Some requests only add noise to the profiler: health checks, monitoring probes,
``favicon.ico`` requests or the ``/.well-known/`` URLs polled by browser
developer tools. Use the ``excluded_paths`` and ``excluded_http_codes`` options
to skip them (nothing is excluded by default):

.. code-block:: yaml

    # config/packages/web_profiler.yaml
    when@dev:
        framework:
            profiler:
                # regular expressions matched against the path of the request
                excluded_paths:
                    - '^/\.well-known/'
                    - '^/favicon\.ico$'
                # HTTP status codes of the responses to skip, optionally
                # restricted to some paths
                excluded_http_codes:
                    404: ~                     # every 404 response
                    400: ['^/foo', '^/bar']    # only under these paths
                    405: '^/api'               # a single path, as a string

.. code-block:: php

    // config/packages/web_profiler.php
    namespace Symfony\Component\DependencyInjection\Loader\Configurator;

    return App::config([
        'when@dev' => [
            'framework' => [
                'profiler' => [
                    // regular expressions matched against the request path
                    'excluded_paths' => [
                        '^/\.well-known/',
                        '^/favicon\.ico$',
                    ],
                    // HTTP status codes of the responses to skip, optionally
                    // restricted to some paths
                    'excluded_http_codes' => [
                        404 => null,                 // every 404 response
                        400 => ['^/foo', '^/bar'],   // only under these paths
                        405 => '^/api',              // a single path string
                    ],
                ],
            ],
        ],
    ]);

The regular expressions are matched against the request path (e.g.
``/blog/my-post``) without the query string. Write them without delimiters
(``^/api/`` instead of ``#^/api/#``) and note that they are case-sensitive:
``^/api/`` doesn't match ``/API/users``.

Excluded requests are never profiled, not even when passing the ``collect_parameter``
in the URL. :ref:`Sub-requests <http-kernel-sub-requests>` are matched separately
using their own path, so excluding ``^/blog/`` doesn't exclude the fragments rendered
inside those pages with ``render(controller(...))`` (their path is ``/_fragment``).

Updating the Web Debug Toolbar After AJAX Requests
--------------------------------------------------

`Single-page applications`_ (SPA) are web applications that interact with the
user by dynamically rewriting the current page rather than loading entire new
pages from a server.

By default, the debug toolbar displays the information of the initial page load
and doesn't refresh after each AJAX request. However, you can configure the
toolbar to be refreshed after each AJAX request by enabling ``ajax_replace`` in the
:doc:`web_profiler configuration </reference/configuration/web_profiler>`:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/web_profiler.yaml
        web_profiler:
            toolbar:
                ajax_replace: true

    .. code-block:: php

        // config/packages/web_profiler.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'web_profiler' => [
                'toolbar' => [
                    'ajax_replace' => true,
                ],
            ],
        ]);

If you need a more advanced solution, you can set the
``Symfony-Debug-Toolbar-Replace`` header to a value of ``'1'`` in the response
yourself::

    $response->headers->set('Symfony-Debug-Toolbar-Replace', '1');

Ideally this header should only be set during development and not for
production. To do that, create an :doc:`event subscriber </event_dispatcher>`
and listen to the :ref:`kernel.response <component-http-kernel-kernel-response>`
event::

    use Symfony\Component\DependencyInjection\Attribute\When;
    use Symfony\Component\EventDispatcher\EventSubscriberInterface;
    use Symfony\Component\HttpKernel\Event\ResponseEvent;
    use Symfony\Component\HttpKernel\KernelInterface;

    // ...

    #[When(env: 'dev')]
    class MySubscriber implements EventSubscriberInterface
    {
        // ...

        public function onKernelResponse(ResponseEvent $event): void
        {
            // Your custom logic here

            $response = $event->getResponse();
            $response->headers->set('Symfony-Debug-Toolbar-Replace', '1');
        }
    }

The AJAX panel of the toolbar also lists the requests that the page sends with
``fetch()`` and ``XMLHttpRequest`` while it loads (before the toolbar is
initialized). The toolbar doesn't capture these early requests when the page is
a streamed response (e.g. a
:class:`Symfony\\Component\\HttpFoundation\\StreamedResponse`) and it never
captures requests made with ``EventSource``.

.. versionadded:: 8.2

    Capturing the AJAX requests sent before the toolbar is initialized was
    introduced in Symfony 8.2.

.. _profiler-data-collector:

Creating a Data Collector
-------------------------

The Symfony Profiler obtains its profiling and debug information using some
special classes called data collectors. Symfony comes bundled with a few of
them, but you can also create your own.

A data collector is a PHP class that implements the
:class:`Symfony\\Component\\HttpKernel\\DataCollector\\DataCollectorInterface`.
For convenience, your data collectors can also extend from the
:class:`Symfony\\Bundle\\FrameworkBundle\\DataCollector\\AbstractDataCollector`
class, which implements the interface and provides some utilities and the
``$this->data`` property to store the collected information.

The following example shows a custom collector that stores information about the
request::

    // src/DataCollector/RequestCollector.php
    namespace App\DataCollector;

    use Symfony\Bundle\FrameworkBundle\DataCollector\AbstractDataCollector;
    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\HttpFoundation\Response;

    class RequestCollector extends AbstractDataCollector
    {
        public function collect(Request $request, Response $response, ?\Throwable $exception = null): void
        {
            $this->data = [
                'method' => $request->getMethod(),
                'acceptable_content_types' => $request->getAcceptableContentTypes(),
            ];
        }
    }

These are the methods that you can define in the data collector class:

:method:`Symfony\\Component\\HttpKernel\\DataCollector\\DataCollectorInterface::collect` method:
    Stores the collected data in local properties (``$this->data`` if you extend
    from ``AbstractDataCollector``). If you need some services to collect the
    data, inject those services in the data collector constructor.

    .. warning::

        The ``collect()`` method is only called once. It is not used to "gather"
        data but is there to "pick up" the data that has been stored by your
        service.

    .. warning::

        As the profiler serializes data collector instances, you should not
        store objects that cannot be serialized (like PDO objects) or you need
        to provide your own ``serialize()`` method.

:method:`Symfony\\Component\\HttpKernel\\DataCollector\\DataCollectorInterface::reset` method:
    It's called between requests to reset the state of the profiler. By default
    it only empties the ``$this->data`` contents, but you can override this method
    to do additional cleaning.

:method:`Symfony\\Component\\HttpKernel\\DataCollector\\DataCollectorInterface::getName` method:
    Returns the collector identifier, which must be unique in the application.
    By default it returns the FQCN of the data collector class, but you can
    override this method to return a custom name (e.g. ``app.request_collector``).
    This value is used later to access the collector information (see
    :ref:`how to access the profiler data in tests <testing-profiler-data>`) so
    you may prefer using short strings instead of FQCN strings.

The ``collect()`` method is called during the :ref:`kernel.response <component-http-kernel-kernel-response>`
event. If you need to collect data that is only available later, implement
:class:`Symfony\\Component\\HttpKernel\\DataCollector\\LateDataCollectorInterface`
and define the ``lateCollect()`` method, which is invoked right before the profiler
data serialization (during :ref:`kernel.terminate <component-http-kernel-kernel-terminate>` event).

.. note::

    If you're using the :ref:`default services.yaml configuration <service-container-services-load-example>`
    with ``autoconfigure``, then Symfony will start using your data collector after the
    next page refresh. Otherwise, :ref:`enable the data collector by hand <data_collector_tag>`.

Supporting a Disabled Profiler
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Some data collectors rely on a decorated traceable service to gather data.
Because the profiler can be disabled at runtime, you should check its state
inside the traceable service to avoid collecting data unnecessarily. Inject the
``profiler.is_disabled_state_checker`` service to do this::

    // src/Debug/TraceableService.php
    namespace App\Debug;

    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\HttpFoundation\Response;

    class TraceableService implements ServiceInterface
    {
        public function __construct(
            private ServiceInterface $decoratedService,
            protected readonly ?\Closure $disabled = null, // profiler.is_disabled_state_checker
        ) {}

        public function action(): array
        {
            if ($this->disabled?->__invoke()) {
                return $this->decoratedService->action();
            }

            // gather data to be collected by your data collector
            return [/* ... data ... */];
        }
    }

    // src/DataCollector/ServiceCollector.php
    namespace App\DataCollector;

    use Symfony\Bundle\FrameworkBundle\DataCollector\AbstractDataCollector;
    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\HttpFoundation\Response;

    class ServiceCollector extends AbstractDataCollector
    {
        public function __construct(
            private ServiceInterface $service, // TraceableService
        ) {}

        public function collect(Request $request, Response $response, ?\Throwable $exception = null): void
        {
            $this->data = [
                'data' => $this->service->action(),
            ];
        }
    }

Adding Web Profiler Templates
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The information collected by your data collector can be displayed both in the
web debug toolbar and in the web profiler. To do so, you need to create a Twig
template that includes some specific blocks.

First, add the ``getTemplate()`` method in your data collector class to return
the path of the Twig template to use. Then, add some *getters* to give the
template access to the collected information::

    // src/DataCollector/RequestCollector.php
    namespace App\DataCollector;

    use Symfony\Bundle\FrameworkBundle\DataCollector\AbstractDataCollector;
    use Symfony\Component\VarDumper\Cloner\Data;

    class RequestCollector extends AbstractDataCollector
    {
        // ...

        public static function getTemplate(): ?string
        {
            return 'data_collector/template.html.twig';
        }

        public function getMethod(): string
        {
            return $this->data['method'];
        }

        public function getAcceptableContentTypes(): array
        {
            return $this->data['acceptable_content_types'];
        }

        public function getSomeObject(): Data
        {
            // use the cloneVar() method to dump collected data in the profiler
            return $this->cloneVar($this->data['method']);
        }
    }

In the simplest case, you want to display the information in the toolbar
without providing a profiler panel. This requires defining the ``toolbar``
block and setting the value of two variables called ``icon`` and ``text``:

.. code-block:: html+twig

    {# templates/data_collector/template.html.twig #}
    {% extends '@WebProfiler/Profiler/layout.html.twig' %}

    {% block toolbar %}
        {% set icon %}
            {# this is the content displayed as a panel in the toolbar #}
            <svg xmlns="http://www.w3.org/2000/svg"> ... </svg>
            <span class="sf-toolbar-value">Request</span>
        {% endset %}

        {% set text %}
            {# this is the content displayed when hovering the mouse over
               the toolbar panel #}
            <div class="sf-toolbar-info-piece">
                <b>Method</b>
                <span>{{ collector.method }}</span>
            </div>

            <div class="sf-toolbar-info-piece">
                <b>Accepted content type</b>
                <span>{{ collector.acceptableContentTypes|join(', ') }}</span>
            </div>
        {% endset %}

        {# the 'link' value set to 'false' means that this panel doesn't
           show a section in the web profiler #}
        {{ include('@WebProfiler/Profiler/toolbar_item.html.twig', { link: false }) }}
    {% endblock %}

.. tip::

    Symfony Profiler icons are selected from `Tabler icons`_, a large and open
    source collection of SVG icons. It's recommended to also use those icons for
    your own profiler panels to get a consistent look.

.. tip::

    Built-in collector templates define all their images as embedded SVG files.
    This makes them work everywhere without having to handle web assets links:

    .. code-block:: twig

        {% set icon %}
            {{ include('data_collector/icon.svg') }}
            {# ... #}
        {% endset %}

If the toolbar panel includes extended web profiler information, the Twig template
must also define additional blocks:

.. code-block:: html+twig

    {# templates/data_collector/template.html.twig #}
    {% extends '@WebProfiler/Profiler/layout.html.twig' %}

    {% block toolbar %}
        {% set icon %}
            {# ... #}
        {% endset %}

        {% set text %}
            <div class="sf-toolbar-info-piece">
                {# ... #}
            </div>
        {% endset %}

        {{ include('@WebProfiler/Profiler/toolbar_item.html.twig', { 'link': true }) }}
    {% endblock %}

    {% block head %}
        {# Optional. Here you can link to or define your own CSS and JS contents. #}
        {# Use {{ parent() }} to extend the default styles instead of overriding them. #}
    {% endblock %}

    {% block menu %}
        {# This left-hand menu appears when using the full-screen profiler. #}
        <span class="label">
            <span class="icon"><img src="..." alt=""/></span>
            <strong>Request</strong>
        </span>
    {% endblock %}

    {% block panel %}
        {# Optional, for showing the most details. #}
        <h2>Acceptable Content Types</h2>
        <table>
            <tr>
                <th>Content Type</th>
            </tr>

            {% for type in collector.acceptableContentTypes %}
            <tr>
                <td>{{ type }}</td>
            </tr>
            {% endfor %}

            {# use the profiler_dump() function to render the contents of dumped objects #}
            <tr>
                {{ profiler_dump(collector.someObject) }}
            </tr>
        </table>
    {% endblock %}

The ``menu`` and ``panel`` blocks are the only required blocks to define the
contents displayed in the web profiler panel associated with this data collector.
All blocks have access to the ``collector`` object.

.. note::

    The position of each panel in the toolbar is determined by the collector
    priority, which can only be defined when :ref:`configuring the data collector by hand <data_collector_tag>`.

.. note::

    If you're using the :ref:`default services.yaml configuration <service-container-services-load-example>`
    with ``autoconfigure``, then Symfony will start displaying your collector data
    in the toolbar after the next page refresh. Otherwise, :ref:`enable the data collector by hand <data_collector_tag>`.

.. _data_collector_tag:

Enabling Custom Data Collectors
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you don't use Symfony's default configuration with
:ref:`autowire and autoconfigure <service-container-services-load-example>`
you'll need to configure the data collector explicitly:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\DataCollector\RequestCollector:
                tags:
                    -
                        name: data_collector
                        # must match the value returned by the getName() method
                        id: 'App\DataCollector\RequestCollector'
                        # optional template (it has higher priority than the value returned by getTemplate())
                        template: 'data_collector/template.html.twig'
                        # optional priority (positive or negative integer; default = 0)
                        # priority: 300

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\DataCollector\RequestCollector;

        return App::config([
            'services' => [
                RequestCollector::class => [
                    'tags' => [
                        [
                            'data_collector' => [
                                // must match the value returned by the getName() method
                                'id' => RequestCollector::class,
                                // optional template (it has higher priority than the value returned by getTemplate())
                                'template' => 'data_collector/template.html.twig',
                                // optional priority (positive or negative integer; default = 0)
                                // 'priority' => 300,
                            ],
                        ],
                    ],
                ],
            ],
        ]);

.. _`Single-page applications`: https://en.wikipedia.org/wiki/Single-page_application
.. _`Blackfire`: https://blackfire.io/docs/introduction?utm_source=symfony&utm_medium=symfonycom_docs&utm_campaign=profiler
.. _`Tabler icons`: https://github.com/tabler/tabler-icons
