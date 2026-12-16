Built-in Symfony Service Tags
=============================

:doc:`Service tags </service_container/tags>` are the mechanism used by the
:doc:`service container </service_container>` to flag
services that require special processing, like console commands or Twig extensions.

This article shows the most common tags provided by Symfony components, but in
your application there could be more tags available provided by third-party bundles.

Run this command to display tagged services in your application:

.. code-block:: terminal

    $ php bin/console debug:container --tags

To search for a specific tag, re-run this command with a search term:

.. code-block:: terminal

    $ php bin/console debug:container --tag=form.type

assets.package
--------------

**Purpose**: Add an asset package to the application

This is an alternative way to declare an :ref:`asset package <asset-packages>`.
The name of the package is set in this order:

* first, the ``package`` attribute of the tag;
* then, the value returned by the static method ``getDefaultPackageName()`` if defined;
* finally, the service name.

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Assets\AvatarPackage:
                tags:
                    - { name: assets.package, package: avatars }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Assets\AvatarPackage;

        return App::config([
            'services' => [
                AvatarPackage::class => [
                    'tags' => [
                        ['assets.package' => ['package' => 'avatars']],
                    ],
                ],
            ],
        ]);

Now you can use the ``avatars`` package in your templates:

.. code-block:: html+twig

    <img src="{{ asset('...', 'avatars') }}">

auto_alias
----------

**Purpose**: Define aliases based on the value of container parameters

Consider the following configuration that defines three different but related
services:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            app.mysql_lock:
                class: App\Lock\MysqlLock
            app.postgresql_lock:
                class: App\Lock\PostgresqlLock
            app.sqlite_lock:
                class: App\Lock\SqliteLock

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Lock\MysqlLock;
        use App\Lock\PostgresqlLock;
        use App\Lock\SqliteLock;

        return App::config([
            'services' => [
                'app.mysql_lock' => [
                    'class' => MysqlLock::class,
                ],
                'app.postgresql_lock' => [
                    'class' => PostgresqlLock::class,
                ],
                'app.sqlite_lock' => [
                    'class' => SqliteLock::class,
                ],
            ],
        ]);

Instead of handling these three services, your application needs a generic
``app.lock`` service that will be an alias to one of these services, depending on
some configuration. Thanks to the ``auto_alias`` option, you can automatically create
that alias based on the value of a configuration parameter.

Considering that a configuration parameter called ``database_type`` exists,
the generic ``app.lock`` service can be defined as follows:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            # ...
            app.lock:
                tags:
                    - { name: auto_alias, format: "app.%database_type%_lock" }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        // ...

        return App::config([
            'services' => [
                // ...
                'app.lock' => [
                    'tags' => [
                        ['auto_alias' => ['format' => 'app.%database_type%_lock']],
                    ],
                ],
            ],
        ]);

The ``format`` option defines the expression used to construct the name of the service
to alias. This expression can use any container parameter (as usual,
wrapping their names with ``%`` characters).

.. note::

    When using the ``auto_alias`` tag, it's not mandatory to define the aliased
    services as private. However, doing that (like in the above example) makes
    sense most of the time to prevent accessing those services directly instead
    of using the generic service alias.

console.command
---------------

**Purpose**: Add a command to the application

For details on registering your own commands in the service container, read
:ref:`Registering the Command <console-registering-commands>`.

container.hot_path
------------------

**Purpose**: Add to the list of always needed services

This tag identifies the services that are always needed. It is only applied to
a very short list of bootstrapping services (like ``router``, ``event_dispatcher``,
``http_kernel``, ``request_stack``, etc.). Then, it is propagated to all dependencies
of these services, with a special case for event listeners, where only listed events
are propagated to their related listeners.

In the cached service factories, it replaces the PHP autoload with plain
inlined ``include_once``. The benefit is a complete bypass of the autoloader
for services and their class hierarchy. The result is a significant performance improvement.

Use this tag with great caution; you have to be sure that the tagged service is always used.

.. _dic-tags-container-nopreload:

container.no_preload
--------------------

**Purpose**: Remove a class from the list of classes preloaded by PHP

Add this tag to a service and its class won't be preloaded when using
`PHP class preloading`_:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\SomeNamespace\SomeService:
                tags: ['container.no_preload']

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\SomeNamespace\SomeService;

        return App::config([
            'services' => [
                SomeService::class => [
                    'tags' => ['container.no_preload'],
                ],
            ],
        ]);

If you add some service tagged with ``container.no_preload`` as an argument of
another service, the ``container.no_preload`` tag is applied automatically to
that service too.

.. _dic-tags-container-preload:

container.preload
-----------------

**Purpose**: Add some class to the list of classes preloaded by PHP

When using `PHP class preloading`_, this tag allows you to define which PHP
classes should be preloaded. This can improve performance by making some of the
classes used by your service always available for all requests (until the server
is restarted):

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\SomeNamespace\SomeService:
                tags:
                    - { name: 'container.preload', class: 'App\SomeClass' }
                    - { name: 'container.preload', class: 'App\Some\OtherClass' }
                    # ...

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Some\OtherClass;
        use App\SomeClass;
        use App\SomeNamespace\SomeService;

        return App::config([
            'services' => [
                SomeService::class => [
                    'tags' => [
                        ['container.preload' => ['class' => SomeClass::class]],
                        ['container.preload' => ['class' => OtherClass::class]],
                    ],
                ],
            ],
        ]);

.. _dic-tags-container-remove-if-missing:

container.remove_if_missing
---------------------------

**Purpose**: Remove a service when something it needs is missing

.. versionadded:: 8.2

    The ``container.remove_if_missing`` tag was introduced in Symfony 8.2.

Some services are useless, or fail, when other services, classes or packages
are missing. For example, a data collector is useless in environments where the
profiler is disabled. Add this tag to those services, and the container removes
them during compilation when the condition isn't met:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\DataCollector\PaymentCollector:
                tags:
                    - { name: 'container.remove_if_missing', service: 'profiler' }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\DataCollector\PaymentCollector;

        return App::config([
            'services' => [
                PaymentCollector::class => [
                    'tags' => [
                        ['container.remove_if_missing' => ['service' => 'profiler']],
                    ],
                ],
            ],
        ]);

The tag requires the ``service`` attribute, the ``class`` attribute or both:

``service``
    The id of a service or alias that must exist (it can be defined by any
    bundle). Pass a list of ids (e.g. ``['profiler', 'test.client']``) to keep
    the tagged service when at least one of them exists.

``class``
    A class, interface or trait that must exist.

``package``
    The Composer package that provides ``class``. The condition also fails
    when this package is only installed as a dev dependency (in
    ``require-dev``). This attribute requires the ``class`` attribute.

``parent_packages``
    The packages that require ``package``. A ``package`` installed only as a
    dev dependency is accepted when one of these packages is also installed only
    as a dev dependency. This attribute requires the ``class`` attribute.

All the attributes of the tag must be met. The only exception is a list of ids
in ``service``, which is met when any of them exists. Add the tag several times
to require several services; the tagged service is kept only when all its tags
are met.

Removing a service can make the condition of another service fail, so the
container repeats the check until no more services are removed. The aliases of
a removed service are removed too. The check runs before the compiler passes
registered with the default priority (like most passes added by bundles), so
those passes never process the removed services.

Each removal and its reason are written to the container compilation log, which
is also displayed in the Symfony profiler:

.. code-block:: text

    Removed service "App\DataCollector\PaymentCollector"; reason: service "profiler" is missing.

controller.argument_value_resolver
----------------------------------

**Purpose**: Register a value resolver for controller arguments such as ``Request``

Value resolvers implement the
:class:`Symfony\\Component\\HttpKernel\\Controller\\ValueResolverInterface`
and are used to resolve argument values for controllers as described here:
:doc:`/controller/value_resolver`.

controller.service_arguments
----------------------------

**Purpose**: Enable injection of services into controller action arguments

This tag allows controller action methods to receive services as arguments
without explicitly defining them as service arguments. It is automatically
applied when using the ``#[AsController]`` attribute or when your controller
extends ``AbstractController``.

For details, read the :doc:`/controller/service` article.

data_collector
--------------

**Purpose**: Create a class that collects custom data for the profiler

For details on creating your own custom data collection, read the
:ref:`profiler-data-collector` article.

doctrine.event_listener
-----------------------

**Purpose**: Add a Doctrine event listener

For details on creating Doctrine event listeners, read the
:doc:`Doctrine events </doctrine/events>` article.

doctrine.event_subscriber
-------------------------

**Purpose**: Add a Doctrine event subscriber

For details on creating Doctrine event subscribers, read the
:doc:`Doctrine events </doctrine/events>` article.

doctrine.orm.entity
-------------------

**Purpose**: Make a Doctrine entity class discoverable at compile time

Any class that defines a ``#[Entity]`` or ``#[MappedSuperclass]`` Doctrine
attribute is automatically tagged with ``doctrine.orm.entity``. This makes
the list of entity classes available at container compile time (e.g. to
build the entity mappings from the tagged classes with the
:class:`Symfony\\Bridge\\Doctrine\\Mapping\\Driver\\AttributeClassesDriver`
instead of scanning directories).

.. versionadded:: 8.2

    The ``doctrine.orm.entity`` tag was introduced in Symfony 8.2.

.. _dic-tags-form-data-class:

form.data_class
---------------

**Purpose**: Create a form type from a class with ``#[AsFormType]``

Any class that defines the ``#[AsFormType]`` attribute is automatically tagged
with this :ref:`resource tag <service-tags-resource-tags>` when
:ref:`autoconfiguration <services-autoconfigure>` is enabled. The form type is
then created from the class when the container is compiled. Read
:doc:`/form/attribute_form_types` for details.

.. versionadded:: 8.2

    The ``form.data_class`` tag was introduced in Symfony 8.2.

.. _dic-tags-form-type:

form.type
---------

**Purpose**: Create a custom form field type

For details on creating your own custom form type, read the
:doc:`/form/create_custom_field_type` article.

form.type_extension
-------------------

**Purpose**: Create a custom "form extension"

For details on creating Form type extensions, read the
:doc:`/form/create_form_type_extension` article.

.. _reference-dic-type_guesser:

form.type_guesser
-----------------

**Purpose**: Add your own logic for "form type guessing"

This tag allows you to add your own logic to the :ref:`form guessing <form-type-guessing>`
process. By default, form guessing is done by "guessers" based on the validation
metadata and Doctrine metadata (if you're using Doctrine) or Propel metadata
(if you're using Propel).

.. seealso::

    For information on how to create your own type guesser, see
    :doc:`/form/type_guesser`.

kernel.cache_clearer
--------------------

**Purpose**: Register your service to be called during the cache clearing
process

Cache clearing occurs whenever you call the ``cache:clear`` command. If your
bundle caches files, you should add a custom cache clearer for clearing those
files during the cache clearing process.

In order to register your custom cache clearer, first you must create a
service class::

    // src/Cache/MyClearer.php
    namespace App\Cache;

    use Symfony\Component\HttpKernel\CacheClearer\CacheClearerInterface;

    class MyClearer implements CacheClearerInterface
    {
        public function clear(string $cacheDirectory): void
        {
            // clear your cache
        }
    }

If you're using the :ref:`default services.yaml configuration <service-container-services-load-example>`,
your service will be automatically tagged with ``kernel.cache_clearer``. But, you
can also register it manually:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Cache\MyClearer:
                tags: [kernel.cache_clearer]

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Cache\MyClearer;

        return App::config([
            'services' => [
                MyClearer::class => [
                    'tags' => ['kernel.cache_clearer'],
                ],
            ],
        ]);

kernel.cache_warmer
-------------------

**Purpose**: Register your service to be called during the cache warming
process

Cache warming occurs whenever you run the ``cache:warmup`` or ``cache:clear``
command (unless you pass ``--no-warmup`` to ``cache:clear``). It is also run
when handling the request, if it wasn't done by one of the commands yet.

The purpose is to initialize any cache that will be needed by the application
and prevent the first user from any significant "cache hit" where the cache
is generated dynamically.

To register your own cache warmer, first create a service that implements
the :class:`Symfony\\Component\\HttpKernel\\CacheWarmer\\CacheWarmerInterface` interface::

    // src/Cache/MyCustomWarmer.php
    namespace App\Cache;

    use App\Foo\Bar;
    use Symfony\Component\HttpKernel\CacheWarmer\CacheWarmerInterface;

    class MyCustomWarmer implements CacheWarmerInterface
    {
        public function warmUp(string $cacheDir, ?string $buildDir = null): array
        {
            // ... do some sort of operations to "warm" your cache

            $filesAndClassesToPreload = [];
            $filesAndClassesToPreload[] = Bar::class;

            foreach (scandir($someCacheDir) as $file) {
                if (!is_dir($file = $someCacheDir.'/'.$file)) {
                    $filesAndClassesToPreload[] = $file;
                }
            }

            return $filesAndClassesToPreload;
        }

        public function isOptional(): bool
        {
            return true;
        }
    }

The ``warmUp()`` method must return an array with the files and classes to
preload. Files must be absolute paths and classes must be fully-qualified class
names. The only restriction is that files must be stored in the cache directory.
If you don't need to preload anything, return an empty array. If read-only
artifacts need to be created, you can store them in a different directory
with the ``$buildDir`` parameter of the ``warmUp()`` method.

The ``isOptional()`` method should return true if it's possible to use the
application without calling this cache warmer. In Symfony, optional warmers
are always executed by default (you can change this by using the
``--no-optional-warmers`` option when executing the command).

If you're using the :ref:`default services.yaml configuration <service-container-services-load-example>`,
your service will be automatically tagged with ``kernel.cache_warmer``. But, you
can also register it manually:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Cache\MyCustomWarmer:
                tags:
                    - { name: kernel.cache_warmer, priority: 0 }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Cache\MyCustomWarmer;

        return App::config([
            'services' => [
                MyCustomWarmer::class => [
                    'tags' => [
                        ['kernel.cache_warmer' => ['priority' => 0]],
                    ],
                ],
            ],
        ]);

.. note::

    The ``priority`` is optional and its value is a positive or negative integer
    that defaults to ``0``. The higher the number, the earlier the warmers are
    executed.

.. warning::

    If your cache warmer fails its execution because of any exception, Symfony
    won't try to execute it again for the next requests. Therefore, your
    application and/or bundles should be prepared for when the contents
    generated by the cache warmer are not available.

.. _core-cache-warmers:

In addition to your own cache warmers, Symfony components and third-party
bundles define cache warmers too for their own purposes. You can list them all
with the following command:

.. code-block:: terminal

    $ php bin/console debug:container --tag=kernel.cache_warmer

.. _dic-tags-kernel-event-listener:

kernel.event_listener
---------------------

**Purpose**: To listen to different events/hooks in Symfony

During the execution of a Symfony application, different events are triggered
and you can also dispatch custom events. This tag allows you to *hook* your own
classes into any of those events.

For a full example of this listener, read the :doc:`/event_dispatcher`
article.

Core Event Listener Reference
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

For the reference of Event Listeners associated with each kernel event,
see the :doc:`Symfony Events Reference </reference/events>`.

.. _dic-tags-kernel-event-subscriber:

kernel.event_subscriber
-----------------------

**Purpose**: To subscribe to a set of different events/hooks in Symfony

This is an alternative way to create an event listener, and is the recommended
way (instead of using ``kernel.event_listener``). See :ref:`events-subscriber`.

kernel.fragment_renderer
------------------------

**Purpose**: Add a new HTTP content rendering strategy

To add a new rendering strategy - in addition to the core strategies like
``EsiFragmentRenderer`` - create a class that implements
:class:`Symfony\\Component\\HttpKernel\\Fragment\\FragmentRendererInterface`,
register it as a service, then tag it with ``kernel.fragment_renderer``.

kernel.locale_aware
-------------------

**Purpose**: To access and use the current :ref:`locale <translation-locale>`

Setting and retrieving the locale can be done via configuration or using
container parameters, listeners, route parameters or the current request.

Thanks to the ``Translation`` contract, the locale can be set via services.

To register your own locale aware service, first create a service that implements
the :class:`Symfony\\Contracts\\Translation\\LocaleAwareInterface` interface::

    // src/Locale/MyCustomLocaleHandler.php
    namespace App\Locale;

    use Symfony\Contracts\Translation\LocaleAwareInterface;

    class MyCustomLocaleHandler implements LocaleAwareInterface
    {
        public function setLocale(string $locale): void
        {
            $this->locale = $locale;
        }

        public function getLocale(): string
        {
            return $this->locale;
        }
    }

If you're using the :ref:`default services.yaml configuration <service-container-services-load-example>`,
your service will be automatically tagged with ``kernel.locale_aware``. But, you
can also register it manually:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Locale\MyCustomLocaleHandler:
                tags: [kernel.locale_aware]

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Locale\MyCustomLocaleHandler;

        return App::config([
            'services' => [
                MyCustomLocaleHandler::class => [
                    'tags' => ['kernel.locale_aware'],
                ],
            ],
        ]);

.. _reference-dic-tags-kernel-reset:

kernel.reset
------------

**Purpose**: Clean up services between requests and at kernel shutdown

In all main requests (not :ref:`sub-requests <http-kernel-sub-requests>`) except
the first one, Symfony looks for any service tagged with the ``kernel.reset`` tag
to reinitialize their state. This is done by calling the method whose name is
configured in the ``method`` argument of the tag.

This is mostly useful when running your projects in application servers that
reuse the Symfony application between requests to improve performance. This tag
is applied for example to the built-in :ref:`data collectors <profiler-data-collector>`
of the profiler to delete all their information.

.. versionadded:: 8.1

    Support for resetting non-shared services tagged with ``kernel.reset``
    was introduced in Symfony 8.1.

Symfony also calls these methods when the kernel shuts down (i.e. when
``$kernel->shutdown()`` runs). With
:ref:`autoconfiguration <services-autoconfigure>`, Symfony adds this tag to the
services that implement :class:`Symfony\\Contracts\\Service\\ResetInterface`
and sets its ``on_shutdown`` attribute to ``flag`` for the services that
implement :class:`Symfony\\Contracts\\Service\\ShutdownInterface`. Read
:ref:`service-container-resetting-services` to learn how to use these
interfaces.

``method``
~~~~~~~~~~

**type**: ``string`` **required**

The name of the method that Symfony calls to reset the service.

``on_invalid``
~~~~~~~~~~~~~~

**type**: ``string`` **default**: ``null``

Set it to ``ignore`` when the method is optional: Symfony then skips the
services whose class doesn't define it. Otherwise, resetting those services
fails with an error.

``on_shutdown``
~~~~~~~~~~~~~~~

**type**: ``string`` **default**: ``null``

.. versionadded:: 8.2

    The ``on_shutdown`` attribute was introduced in Symfony 8.2.

By default, Symfony calls the method without arguments both during ordinary
resets and at kernel shutdown. Set this attribute to one of these values to
change that:

* ``flag``: Symfony passes ``true`` to the method at shutdown and no arguments
  during ordinary resets. The method must define an optional boolean argument
  whose default value is ``false``.
* ``only``: Symfony calls the method (without arguments) only at shutdown and
  skips it during ordinary resets. Use it for methods that release resources,
  such as ``close()``.

For example, to pass the shutdown flag to the ``reset()`` method:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Service\TemporaryFileBuffer:
                # otherwise, autoconfiguration adds this same tag
                autoconfigure: false
                tags:
                    - { name: kernel.reset, method: reset, on_shutdown: flag }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Service\TemporaryFileBuffer;

        return App::config([
            'services' => [
                TemporaryFileBuffer::class => [
                    // otherwise, autoconfiguration adds this same tag
                    'autoconfigure' => false,
                    'tags' => [
                        [
                            'name' => 'kernel.reset',
                            'method' => 'reset',
                            'on_shutdown' => 'flag',
                        ],
                    ],
                ],
            ],
        ]);

To call an existing cleanup method only at shutdown:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Service\SftpConnection:
                tags:
                    - { name: kernel.reset, method: close, on_shutdown: only }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Service\SftpConnection;

        return App::config([
            'services' => [
                SftpConnection::class => [
                    'tags' => [
                        [
                            'name' => 'kernel.reset',
                            'method' => 'close',
                            'on_shutdown' => 'only',
                        ],
                    ],
                ],
            ],
        ]);

kernel.test_state
-----------------

**Purpose**: Keep or reset the state of a service for the duration of a test

.. versionadded:: 8.2

    The ``kernel.test_state`` tag was introduced in Symfony 8.2.

In :ref:`application tests <functional-tests>`, the test client
:ref:`reboots the kernel or resets the services <testing-multiple-requests-in-one-test>`
tagged with ``kernel.reset`` between requests. Use this tag for services whose
state must last for the whole test instead of a single request. The tag only
works when the :ref:`framework.test <reference-framework-test>` option is
enabled, and it requires one of the following attributes:

``method``
    The name of the method that Symfony calls on the service when the test
    ends (when :method:`Symfony\\Bundle\\FrameworkBundle\\Test\\KernelTestCase::ensureKernelShutdown`
    runs). Use it for services whose state outlives the kernel, such as a cache
    pool, so the next test starts from a clean state. For example, Symfony uses
    it to clear the ``cache.rate_limiter`` pool between tests.

``keep``
    When ``true``, Symfony keeps a copy of the service before each kernel reset
    or reboot, until the test ends. Use it for services also tagged with
    ``kernel.reset`` that collect data during requests (such as the
    ``mailer.message_logger_listener`` service) so test helpers like
    ``MailerAssertionsTrait`` can still read what previous requests recorded.
    Call ``getKeptState('<service id>')`` on the test container to get these
    copies (oldest first).

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            # calls clear() on this service when each test ends
            App\Cache\ReportCache:
                tags:
                    - { name: kernel.test_state, method: clear }

            # keeps a copy of this service before each kernel reset or reboot
            App\Logger\AuditTrail:
                tags:
                    - { name: kernel.reset, method: reset }
                    - { name: kernel.test_state, keep: true }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Cache\ReportCache;
        use App\Logger\AuditTrail;

        return App::config([
            'services' => [
                // calls clear() on this service when each test ends
                ReportCache::class => [
                    'tags' => [
                        ['kernel.test_state' => ['method' => 'clear']],
                    ],
                ],
                // keeps a copy of this service before each kernel reset or reboot
                AuditTrail::class => [
                    'tags' => [
                        ['kernel.reset' => ['method' => 'reset']],
                        ['kernel.test_state' => ['keep' => true]],
                    ],
                ],
            ],
        ]);

The copy kept with ``keep`` is a shallow clone of the service. Unless the
service defines a ``__clone()`` method that copies its internal objects, the
method called by ``kernel.reset`` must replace the objects that store the
service state (e.g. ``$this->events = new EventList()``) instead of changing
them in place (e.g. ``$this->events->clear()``).

.. _dic_tags-mime:

mime.mime_type_guesser
----------------------

**Purpose**: Add your own logic for guessing MIME types

This tag is used to register your own :ref:`MIME type guessers <components-mime-type-guess>`
in case the guessers provided by the :doc:`Mime component </mime_types>`
don't fit your needs.

.. _dic_tags-monolog:

monolog.logger
--------------

**Purpose**: To use a custom logging channel with Monolog

Monolog allows you to share its handlers between several logging channels.
The logger service uses the channel ``app`` but you can change the
channel when injecting the logger in a service.

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Log\CustomLogger:
                arguments: ['@logger']
                tags:
                    - { name: monolog.logger, channel: app }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Log\CustomLogger;

        return App::config([
            'services' => [
                CustomLogger::class => [
                    'arguments' => [service('logger')],
                    'tags' => [
                        ['monolog.logger' => ['channel' => 'app']],
                    ],
                ],
            ],
        ]);

.. tip::

    You can create :ref:`custom channels <logging-channels>` and
    even :ref:`autowire logging channels <monolog-autowire-channels>`.

.. _dic_tags-monolog-processor:

monolog.processor
-----------------

**Purpose**: Add a custom processor for logging

Monolog allows you to add :ref:`processors <logging-processors>` in the
logger or in the handlers to add extra data in the records. A processor
receives the record as an argument and must return it after adding some extra
data in the ``extra`` attribute of the record.

The built-in ``IntrospectionProcessor`` can be used to add the file, the
line, the class and the method where the logger was triggered.

You can add a processor globally:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            Monolog\Processor\IntrospectionProcessor:
                tags: [monolog.processor]

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Monolog\Processor\IntrospectionProcessor;

        return App::config([
            'services' => [
                IntrospectionProcessor::class => [
                    'tags' => ['monolog.processor'],
                ],
            ],
        ]);

.. tip::

    If your service is not a callable (using ``__invoke()``) you can add the
    ``method`` attribute in the tag to use a specific method.

You can also add a processor for a specific handler by using the ``handler``
attribute:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            Monolog\Processor\IntrospectionProcessor:
                tags:
                    - { name: monolog.processor, handler: firephp }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Monolog\Processor\IntrospectionProcessor;

        return App::config([
            'services' => [
                IntrospectionProcessor::class => [
                    'tags' => [
                        ['monolog.processor' => ['handler' => 'firephp']],
                    ],
                ],
            ],
        ]);

You can also add a processor for a specific logging channel by using the
``channel`` attribute. This will register the processor only for the
``security`` logging channel used in the Security component:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            Monolog\Processor\IntrospectionProcessor:
                tags:
                    - { name: monolog.processor, channel: security }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Monolog\Processor\IntrospectionProcessor;

        return App::config([
            'services' => [
                IntrospectionProcessor::class => [
                    'tags' => [
                        ['monolog.processor' => ['channel' => 'security']],
                    ],
                ],
            ],
        ]);

.. note::

    You cannot use both the ``handler`` and ``channel`` attributes for the
    same tag as handlers are shared between all channels.

.. _reference-dic-tags-property-info-warmup-class-provider:

property_info.warmup_class_provider
-----------------------------------

**Purpose**: Add classes to the PropertyInfo cache warmer

Use this tag to warm up the PropertyInfo metadata of classes that Symfony
can't discover on its own (e.g. classes that a bundle finds through its own
mapping). Tag an iterable service that yields fully qualified class names::

    // src/PropertyInfo/WarmupClassProvider.php
    namespace App\PropertyInfo;

    use App\Entity\Product;
    use Symfony\Component\DependencyInjection\Attribute\AutoconfigureTag;

    #[AutoconfigureTag('property_info.warmup_class_provider')]
    final class WarmupClassProvider implements \IteratorAggregate
    {
        public function getIterator(): \Traversable
        {
            // yield the fully qualified name of each class to warm up
            yield Product::class;
        }
    }

Symfony warms up the metadata of these classes along with the rest of the cache
(e.g. when running the ``cache:warmup`` command).

.. versionadded:: 8.2

    The ``property_info.warmup_class_provider`` tag was introduced in Symfony 8.2.

routing.controller
------------------

**Purpose**: Make a controller class discoverable by the ``routing.controllers`` resource

Any class that defines at least one ``#[Route]`` attribute is automatically tagged
with ``routing.controller``. When you import the ``routing.controllers`` resource
in a routing configuration file, Symfony discovers all services tagged with
``routing.controller`` and loads the routes defined by their ``#[Route]`` attributes.

.. note::

    Despite their similar names, ``routing.controller`` (singular) is a service
    tag, whereas ``routing.controllers`` (plural) is a routing resource.

For details, read :ref:`Creating Routes as Attributes <routing-route-attributes>`.

routing.loader
--------------

**Purpose**: Register a custom service that loads routes

To enable a custom routing loader, add it as a regular service in one
of your configuration files and tag it with ``routing.loader``:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Routing\CustomLoader:
                tags: [routing.loader]

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Routing\CustomLoader;

        return App::config([
            'services' => [
                CustomLoader::class => [
                    'tags' => ['routing.loader'],
                ],
            ],
        ]);

For more information, see :doc:`/routing/custom_route_loader`.

routing.expression_language_provider
------------------------------------

**Purpose**: Register a provider for expression language functions in routing

This tag is used to automatically register
:ref:`expression function providers <components-expression-language-provider>`
for the routing expression component. Using these providers, you can add custom
functions to the routing expression language.

security.expression_language_provider
-------------------------------------

**Purpose**: Register a provider for expression language functions in security

This tag is used to automatically register :ref:`expression function providers
<components-expression-language-provider>` for the security expression
component. Using these providers, you can add custom functions to the security
expression language.

security.voter
--------------

**Purpose**: To add a custom voter to Symfony's authorization logic

When you call ``isGranted()`` on Symfony's authorization checker, a system of "voters"
is used internally to determine if the user should have access. The
``security.voter`` tag allows you to add your own custom voter to that system.

For more information, read the :doc:`/security/voters` article.

.. _reference-dic-tags-serializer-encoder:

serializer.encoder
------------------

**Purpose**: Register a new encoder in the ``serializer`` service

The class that's tagged should implement the :class:`Symfony\\Component\\Serializer\\Encoder\\EncoderInterface`
and :class:`Symfony\\Component\\Serializer\\Encoder\\DecoderInterface`.

For more details, see :doc:`/serializer`.

.. _reference-dic-tags-serializer-normalizer:

serializer.normalizer
---------------------

**Purpose**: Register a new normalizer in the Serializer service

The class that's tagged should implement the :class:`Symfony\\Component\\Serializer\\Normalizer\\NormalizerInterface`
and :class:`Symfony\\Component\\Serializer\\Normalizer\\DenormalizerInterface`.

For more details, see :doc:`/serializer`.

Run the following command to check the priorities of the default normalizers:

.. code-block:: terminal

    $ php bin/console debug:container --tag serializer.normalizer

serializer.warmup_class_provider
--------------------------------

**Purpose**: Add classes to the Serializer metadata cache warmer

Use this tag to warm up the serializer metadata of classes that aren't defined
in the serializer mapping files. Tag an iterable service that yields fully
qualified class names, as explained in the
:ref:`property_info.warmup_class_provider <reference-dic-tags-property-info-warmup-class-provider>`
tag.

.. versionadded:: 8.2

    The ``serializer.warmup_class_provider`` tag was introduced in Symfony 8.2.

.. _dic-tags-translation-loader:

translation.loader
------------------

**Purpose**: To register a custom service that loads translations

By default, translations are loaded from the filesystem in a variety of
different formats (YAML, XLIFF, PHP, etc).

Now, register your loader as a service and tag it with ``translation.loader``:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Translation\MyCustomLoader:
                tags:
                    - { name: translation.loader, alias: bin }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Translation\MyCustomLoader;

        return App::config([
            'services' => [
                MyCustomLoader::class => [
                    'tags' => [
                        ['translation.loader' => ['alias' => 'bin']],
                    ],
                ],
            ],
        ]);

The ``alias`` option is required and very important: it defines the file
"suffix" that will be used for the resource files that use this loader.
For example, suppose you have some custom ``bin`` format that you need to
load. If you have a ``bin`` file that contains French translations for
the ``messages`` domain, then you might have a file ``translations/messages.fr.bin``.

When Symfony tries to load the ``bin`` file, it passes the path to your
custom loader as the ``$resource`` argument. You can then perform any logic
you need on that file in order to load your translations.

If you're loading translations from a database, you'll still need a resource
file, but it might either be blank or contain a little bit of information
about loading those resources from the database. The file is key to triggering
the ``load()`` method on your custom loader.

.. _reference-dic-tags-translation-extractor:

translation.extractor
---------------------

**Purpose**: To register a custom service that extracts messages from a
file

When :ref:`extracting translations <extracting-translation-contents>` with
the ``translation:extract`` command, Symfony uses extractors to extract
translation messages from a file. By default, the Symfony Framework
has a :class:`Symfony\\Bridge\\Twig\\Translation\\TwigExtractor` to find and
extract translation keys from Twig templates.

If you also want to find and extract translation keys from PHP files, install
the following dependency to activate the :class:`Symfony\\Component\\Translation\\Extractor\\PhpAstExtractor`:

.. code-block:: terminal

    $ composer require nikic/php-parser

You can create your own extractor by creating a class that implements
:class:`Symfony\\Component\\Translation\\Extractor\\ExtractorInterface`
and tagging the service with ``translation.extractor``. The tag has one
required option: ``alias``, which defines the name of the extractor::

    // src/Acme/DemoBundle/Translation/FooExtractor.php
    namespace Acme\DemoBundle\Translation;

    use Symfony\Component\Translation\Extractor\ExtractorInterface;
    use Symfony\Component\Translation\MessageCatalogue;

    class FooExtractor implements ExtractorInterface
    {
        protected string $prefix;

        /**
         * Extracts translation messages from a template directory to the catalog.
         */
        public function extract(string $directory, MessageCatalogue $catalog): void
        {
            // ...
        }

        /**
         * Sets the prefix that should be used for new found messages.
         */
        public function setPrefix(string $prefix): void
        {
            $this->prefix = $prefix;
        }
    }

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Translation\CustomExtractor:
                tags:
                    - { name: translation.extractor, alias: foo }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Translation\CustomExtractor;

        return App::config([
            'services' => [
                CustomExtractor::class => [
                    'tags' => [
                        ['translation.extractor' => ['alias' => 'foo']],
                    ],
                ],
            ],
        ]);

translation.dumper
------------------

**Purpose**: To register a custom service that dumps messages to a file

After a :ref:`translation extractor <reference-dic-tags-translation-extractor>`
has extracted all messages from the templates, the dumpers are executed to dump
the messages to a translation file in a specific format.

Symfony already comes with many dumpers:

* :class:`Symfony\\Component\\Translation\\Dumper\\CsvFileDumper`:
  CSV files with one message ID and its translation per row (``.csv``).
* :class:`Symfony\\Component\\Translation\\Dumper\\IcuResFileDumper`:
  Binary ICU resource bundles (``.res``).
* :class:`Symfony\\Component\\Translation\\Dumper\\IniFileDumper`:
  INI files with key-value pairs (``.ini``).
* :class:`Symfony\\Component\\Translation\\Dumper\\JsonFileDumper`:
  JSON files (``.json``).
* :class:`Symfony\\Component\\Translation\\Dumper\\MoFileDumper`:
  Binary gettext catalogs, called Machine Object files (``.mo``).
* :class:`Symfony\\Component\\Translation\\Dumper\\PhpFileDumper`:
  PHP files that return an array with the translations (``.php``).
* :class:`Symfony\\Component\\Translation\\Dumper\\PoFileDumper`:
  Plain text gettext catalogs, called Portable Object files (``.po``).
* :class:`Symfony\\Component\\Translation\\Dumper\\QtFileDumper`:
  Qt Linguist XML translation files (``.ts``).
* :class:`Symfony\\Component\\Translation\\Dumper\\XliffFileDumper`:
  XLIFF files (``.xlf`` or ``.xliff``).
* :class:`Symfony\\Component\\Translation\\Dumper\\YamlFileDumper`:
  YAML files (``.yaml`` or ``.yml``).

You can create your own dumper by extending
:class:`Symfony\\Component\\Translation\\Dumper\\FileDumper` or implementing
:class:`Symfony\\Component\\Translation\\Dumper\\DumperInterface` and tagging
the service with ``translation.dumper``. The tag has one option: ``alias``.
This is the name that's used to determine which dumper should be used.

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Translation\JsonFileDumper:
                tags:
                    - { name: translation.dumper, alias: json }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Translation\JsonFileDumper;

        return App::config([
            'services' => [
                JsonFileDumper::class => [
                    'tags' => [
                        ['translation.dumper' => ['alias' => 'json']],
                    ],
                ],
            ],
        ]);

.. _reference-dic-tags-translation-provider-factory:

translation.provider_factory
----------------------------

**Purpose**: To register a factory related to custom translation providers

When creating custom :ref:`translation providers <translation-providers>`, you
must register your factory as a service and tag it with ``translation.provider_factory``:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Translation\CustomProviderFactory:
                tags:
                    - { name: translation.provider_factory }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Translation\CustomProviderFactory;

        return App::config([
            'services' => [
                CustomProviderFactory::class => [
                    'tags' => ['translation.provider_factory'],
                ],
            ],
        ]);

.. _reference-dic-tags-twig-extension:

twig.extension
--------------

**Purpose**: To register a custom Twig Extension

To enable a Twig extension, add it as a regular service in one of your
configuration files and tag it with ``twig.extension``. If you're using the
:ref:`default services.yaml configuration <service-container-services-load-example>`,
the service is auto-registered and auto-tagged. But, you can also register it manually:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Twig\AppExtension:
                tags: [twig.extension]

            # optionally you can define the priority of the extension (default = 0).
            # Extensions with higher priorities are registered earlier. This is mostly
            # useful to register late extensions that override other extensions.
            App\Twig\AnotherExtension:
                tags: [{ name: twig.extension, priority: -100 }]

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Twig\AnotherExtension;
        use App\Twig\AppExtension;

        return App::config([
            'services' => [
                AppExtension::class => [
                    'tags' => ['twig.extension'],
                ],

                // optionally you can define the priority of the extension (default = 0).
                // Extensions with higher priorities are registered earlier. This is mostly
                // useful to register late extensions that override other extensions.
                AnotherExtension::class => [
                    'tags' => [
                        ['twig.extension' => ['priority' => -100]],
                    ],
                ],
            ],
        ]);

For information on how to create the actual Twig Extension class, see
`Twig's documentation`_ on the topic or read the
:ref:`templates-twig-extension` article.

twig.loader
-----------

**Purpose**: Register a custom service that loads Twig templates

By default, Symfony uses only one `Twig Loader`_ - `FilesystemLoader`_. If you need
to load Twig templates from another resource, you can create a service for
the new loader and tag it with ``twig.loader``.

If you use the :ref:`default services.yaml configuration <service-container-services-load-example>`,
the service will be automatically tagged thanks to autoconfiguration. But, you can
also register it manually:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Twig\CustomLoader:
                tags:
                    - { name: twig.loader, priority: 0 }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Twig\CustomLoader;

        return App::config([
            'services' => [
                CustomLoader::class => [
                    'tags' => [
                        ['twig.loader' => ['priority' => 0]],
                    ],
                ],
            ],
        ]);

.. note::

    The ``priority`` is optional and its value is a positive or negative integer
    that defaults to ``0``. Loaders with higher numbers are tried first.

.. _reference-dic-tags-twig-runtime:

twig.runtime
------------

**Purpose**: To register a custom Lazy-Loaded Twig Extension

:ref:`Lazy-Loaded Twig Extensions <lazy-loaded-twig-extensions>` are defined as
regular services but they need to be tagged with ``twig.runtime``. If you're using the
:ref:`default services.yaml configuration <service-container-services-load-example>`,
the service is auto-registered and auto-tagged. But, you can also register it manually:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Twig\AppExtension:
                tags: [twig.runtime]

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Twig\AppExtension;

        return App::config([
            'services' => [
                AppExtension::class => [
                    'tags' => ['twig.runtime'],
                ],
            ],
        ]);

.. _dic_tags-twig-safe-class:

twig.safe_class
---------------

**Purpose**: Mark a class as already escaped so Twig's output escaper renders
its contents unmodified

.. versionadded:: 8.1

    The ``twig.safe_class`` resource tag was introduced in Symfony 8.1 and
    requires Twig 3.25 or higher.

Tagging a class with ``twig.safe_class`` tells Twig's `escaper extension`_ to
treat instances of that class as already-escaped output, so the auto-escaper
renders them as-is. This is useful for value objects that wrap trusted or
pre-escaped content (for example, an ``HtmlString`` wrapper): mark the class
once and template authors no longer need to apply the ``raw`` filter at every
use site.

Unlike most container tags, ``twig.safe_class`` is a :ref:`resource tag <service-tags-resource-tags>`
attached to the class itself, not to a service definition.

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Twig\HtmlString:
                resource_tags:
                    - { name: twig.safe_class, strategy: html }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Twig\HtmlString;

        return function (ContainerConfigurator $container): void {
            $container->services()
                ->set(HtmlString::class)
                    ->resourceTag('twig.safe_class', ['strategy' => 'html']);
        };

The ``strategy`` attribute accepts a single escaping strategy (such as
``html``, ``js``, ``css``, ``url`` or ``html_attr``) or a list of them.

validator.constraint_validator
------------------------------

**Purpose**: Create your own custom validation constraint

This tag allows you to create and register your own custom validation constraint.
For more information, read the :doc:`/validation/custom_constraint` article.

validator.initializer
---------------------

**Purpose**: Register a service that initializes objects before validation

This tag provides a very uncommon piece of functionality that allows you
to perform some sort of action on an object right before it's validated.
For example, it's used by Doctrine to query for all of the lazily-loaded
data on an object before it's validated. Without this, some data on a Doctrine
entity would appear to be "missing" when validated, even though this is
not really the case.

If you do need to use this tag, make a new class that implements the
:class:`Symfony\\Component\\Validator\\ObjectInitializerInterface` interface.
Then, tag it with the ``validator.initializer`` tag (it has no options).

For an example, see the ``DoctrineInitializer`` class inside the Doctrine
Bridge.

validator.warmup_class_provider
-------------------------------

**Purpose**: Add classes to the Validator metadata cache warmer

Use this tag to warm up the validation metadata of classes that aren't defined
in the validation mapping files. Tag an iterable service that yields fully
qualified class names, as explained in the
:ref:`property_info.warmup_class_provider <reference-dic-tags-property-info-warmup-class-provider>`
tag.

.. versionadded:: 8.2

    The ``validator.warmup_class_provider`` tag was introduced in Symfony 8.2.

.. _`FilesystemLoader`: https://github.com/twigphp/Twig/blob/3.x/src/Loader/FilesystemLoader.php
.. _`Twig's documentation`: https://twig.symfony.com/doc/3.x/advanced.html#creating-an-extension
.. _`Twig Loader`: https://twig.symfony.com/doc/3.x/api.html#loaders
.. _`escaper extension`: https://twig.symfony.com/doc/3.x/api.html#escaper-extension
.. _`PHP class preloading`: https://www.php.net/manual/en/opcache.configuration.php#ini.opcache.preload
