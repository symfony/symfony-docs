How to Create Friendly Configuration for a Bundle
=================================================

If you open your main application configuration directory (usually
``config/packages/``), you'll see a number of different files, such as
``framework.yaml``, ``twig.yaml`` and ``doctrine.yaml``. Each of these
configures a specific bundle, allowing you to define options at a high level and
then let the bundle make all the low-level, complex changes based on your
settings.

For example, the following configuration tells the FrameworkBundle to enable the
form integration, which involves the definition of quite a few services as well
as the integration of other related components:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/framework.yaml
        framework:
            form: true

    .. code-block:: xml

        <!-- config/packages/framework.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <container xmlns="http://symfony.com/schema/dic/services"
            xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xmlns:framework="http://symfony.com/schema/dic/symfony"
            xsi:schemaLocation="http://symfony.com/schema/dic/services
                https://symfony.com/schema/dic/services/services-1.0.xsd
                http://symfony.com/schema/dic/symfony
                https://symfony.com/schema/dic/symfony/symfony-1.0.xsd"
        >
            <framework:config>
                <framework:form/>
            </framework:config>
        </container>

    .. code-block:: php

        // config/packages/framework.php
        use Symfony\Config\FrameworkConfig;

        return static function (FrameworkConfig $framework): void {
            $framework->form()->enabled(true);
        };

There are two different ways of creating friendly configuration for a bundle:

#. :ref:`Using the main bundle class <bundle-friendly-config-bundle-class>`:
   this is recommended for new bundles and for bundles following the
   :ref:`recommended directory structure <bundles-directory-structure>`;
#. :ref:`Using the Bundle extension class <bundle-friendly-config-extension>`:
   this was the traditional way of doing it, but nowadays it's only recommended for
   bundles following the :ref:`legacy directory structure <bundles-legacy-directory-structure>`.

.. _using-the-bundle-class:
.. _bundle-friendly-config-bundle-class:

Using the AbstractBundle Class
------------------------------

In bundles extending the :class:`Symfony\\Component\\HttpKernel\\Bundle\\AbstractBundle`
class, you can add all the logic related to processing the configuration in that class::

    // src/AcmeSocialBundle.php
    namespace Acme\SocialBundle;

    use Symfony\Component\Config\Definition\Configurator\DefinitionConfigurator;
    use Symfony\Component\DependencyInjection\ContainerBuilder;
    use Symfony\Component\DependencyInjection\Loader\Configurator\ContainerConfigurator;
    use Symfony\Component\HttpKernel\Bundle\AbstractBundle;

    class AcmeSocialBundle extends AbstractBundle
    {
        public function configure(DefinitionConfigurator $definition): void
        {
            $definition->rootNode()
                ->children()
                    ->arrayNode('twitter')
                        ->children()
                            ->integerNode('client_id')->end()
                            ->scalarNode('client_secret')->end()
                        ->end()
                    ->end() // twitter
                ->end()
            ;
        }

        public function loadExtension(array $config, ContainerConfigurator $container, ContainerBuilder $builder): void
        {
            // the "$config" variable is already merged and processed so you can
            // use it directly to configure the service container (when defining an
            // extension class, you also have to do this merging and processing)
            $container->services()
                ->get('acme_social.twitter_client')
                ->arg(0, $config['twitter']['client_id'])
                ->arg(1, $config['twitter']['client_secret'])
            ;
        }
    }

Read :doc:`how to define configuration values </components/config/definition>`
to learn about all the node types and options available when defining the
configuration tree.

.. note::

    The ``configure()`` and ``loadExtension()`` methods are called only at compile time.

.. tip::

    The ``AbstractBundle::configure()`` method also allows importing the
    configuration definition from one or more files::

        // src/AcmeSocialBundle.php
        namespace Acme\SocialBundle;

        // ...
        class AcmeSocialBundle extends AbstractBundle
        {
            public function configure(DefinitionConfigurator $definition): void
            {
                $definition->import('../config/definition.php');
                // you can also use glob patterns
                //$definition->import('../config/definition/*.php');
            }

            // ...
        }

    .. code-block:: php

        // config/definition.php
        use Symfony\Component\Config\Definition\Configurator\DefinitionConfigurator;

        return static function (DefinitionConfigurator $definition): void {
            $definition->rootNode()
                ->children()
                    ->scalarNode('foo')->defaultValue('bar')->end()
                ->end()
            ;
        };

.. _bundle-friendly-config-extension:

Using the Bundle Extension
--------------------------

This is the traditional way of creating friendly configuration for bundles. For new
bundles it's recommended to :ref:`use the main bundle class <bundle-friendly-config-bundle-class>`,
but the traditional way of creating an extension class still works.

Imagine you are creating a new bundle - AcmeSocialBundle - which provides
integration with X/Twitter. To make your bundle configurable to the user, you
can add some configuration that looks like this:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/acme_social.yaml
        acme_social:
            twitter:
                client_id: 123
                client_secret: your_secret

    .. code-block:: xml

        <!-- config/packages/acme_social.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <container xmlns="http://symfony.com/schema/dic/services"
            xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xmlns:acme-social="http://example.org/schema/dic/acme_social"
            xsi:schemaLocation="http://symfony.com/schema/dic/services
                https://symfony.com/schema/dic/services/services-1.0.xsd"
        >
            <acme-social:config>
                <acme-social:twitter client-id="123"
                    client-secret="your_secret"
                />
            </acme-social:config>
        </container>

    .. code-block:: php

        // config/packages/acme_social.php
        use Symfony\Config\AcmeSocialConfig;

        return static function (AcmeSocialConfig $acmeSocial): void {
            $acmeSocial->twitter()
                ->clientId(123)
                ->clientSecret('your_secret');
        };

The basic idea is that instead of having the user override individual
parameters, you let the user configure only a few, specifically created,
options. As the bundle developer, you then parse through that configuration and
load the correct services and parameters inside an "Extension" class.

.. note::

    The root key of your bundle configuration (``acme_social`` in the previous
    example) is automatically determined from your bundle name (it's the
    `snake case`_ of the bundle name without the ``Bundle`` suffix).

.. seealso::

    Read more about the extension in :doc:`/bundles/extension`.

.. tip::

    If a bundle provides an Extension class, then you should *not* generally
    override any service container parameters from that bundle. The idea
    is that if an extension class is present, every setting that should be
    configurable should be present in the configuration made available by
    that class. In other words, the extension class defines all the public
    configuration settings for which backward compatibility will be maintained.

Processing the ``$configs`` Array
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

First, you have to create an extension class as explained in
:doc:`/bundles/extension`.

Whenever a user includes the ``acme_social`` key (which is the DI alias) in a
configuration file, the configuration under it is added to an array of
configurations and passed to the ``load()`` method of your extension (Symfony
automatically converts XML and YAML to an array).

For the configuration example in the previous section, the array passed to your
``load()`` method will look like this::

    [
        [
            'twitter' => [
                'client_id' => 123,
                'client_secret' => 'your_secret',
            ],
        ],
    ]

Notice that this is an *array of arrays*, not a single flat array of the
configuration values. This is intentional, as it allows Symfony to parse several
configuration resources. For example, if ``acme_social`` appears in another
configuration file - say ``config/packages/dev/acme_social.yaml`` - with
different values under it, the incoming array might look like this::

    [
        // values from config/packages/acme_social.yaml
        [
            'twitter' => [
                'client_id' => 123,
                'client_secret' => 'your_secret',
            ],
        ],
        // values from config/packages/dev/acme_social.yaml
        [
            'twitter' => [
                'client_id' => 456,
            ],
        ],
    ]

The order of the two arrays depends on which one is set first.

Symfony's Config component helps you merge these values,
provide defaults and give the user validation errors on bad configuration.
Here's how it works. Create a ``Configuration`` class in the
``DependencyInjection`` directory and build a tree that defines the structure
of your bundle's configuration.

The ``Configuration`` class to handle the sample configuration looks like this::

    // src/DependencyInjection/Configuration.php
    namespace Acme\SocialBundle\DependencyInjection;

    use Symfony\Component\Config\Definition\Builder\TreeBuilder;
    use Symfony\Component\Config\Definition\ConfigurationInterface;

    class Configuration implements ConfigurationInterface
    {
        public function getConfigTreeBuilder(): TreeBuilder
        {
            $treeBuilder = new TreeBuilder('acme_social');

            $treeBuilder->getRootNode()
                ->children()
                    ->arrayNode('twitter')
                        ->children()
                            ->integerNode('client_id')->end()
                            ->scalarNode('client_secret')->end()
                        ->end()
                    ->end() // twitter
                ->end()
            ;

            return $treeBuilder;
        }
    }

.. warning::

    Build the configuration tree from static information only. Don't read
    container parameters (such as ``kernel.debug``), environment variables
    or the state of the machine (installed PHP extensions, operating system)
    while building it: Symfony generates the configuration reference from the
    tree, so it must be identical in every environment. When a default value
    depends on such things, leave the node without a default, describe the
    fallback in ``info()`` and resolve it when loading the configuration.

.. seealso::

    The ``Configuration`` class can be much more complicated than shown here,
    supporting "prototype" nodes, advanced validation, XML-specific normalization
    and advanced merging. You can read more about this in
    :doc:`the Config component documentation </components/config/definition>`. You
    can also see it in action by checking out some core Configuration
    classes, such as the one from the `FrameworkBundle Configuration`_ or the
    `TwigBundle Configuration`_.

This class can now be used in your ``load()`` method to merge configurations and
force validation (e.g. if an additional option was passed, an exception will be
thrown)::

    // src/DependencyInjection/AcmeSocialExtension.php
    public function load(array $configs, ContainerBuilder $container): void
    {
        $configuration = new Configuration();

        $config = $this->processConfiguration($configuration, $configs);

        // you now have these 2 config keys
        // $config['twitter']['client_id'] and $config['twitter']['client_secret']
    }

The ``processConfiguration()`` method uses the configuration tree you've defined
in the ``Configuration`` class to validate, normalize and merge all the
configuration arrays together.

Now, you can use the ``$config`` variable to modify a service provided by your bundle.
For example, imagine your bundle has the following example config:

.. code-block:: xml

    <!-- src/config/services.xml -->
    <?xml version="1.0" encoding="UTF-8" ?>
    <container xmlns="http://symfony.com/schema/dic/services"
        xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xsi:schemaLocation="http://symfony.com/schema/dic/services
            https://symfony.com/schema/dic/services/services-1.0.xsd"
    >
        <services>
            <service id="acme_social.twitter_client" class="Acme\SocialBundle\TwitterClient">
                <argument></argument> <!-- will be filled in with client_id dynamically -->
                <argument></argument> <!-- will be filled in with client_secret dynamically -->
            </service>
        </services>
    </container>

In your extension, you can load this and dynamically set its arguments::

    // src/DependencyInjection/AcmeSocialExtension.php
    namespace Acme\SocialBundle\DependencyInjection;

    use Symfony\Component\Config\FileLocator;
    use Symfony\Component\DependencyInjection\Loader\XmlFileLoader;

    public function load(array $configs, ContainerBuilder $container): void
    {
        $loader = new XmlFileLoader($container, new FileLocator(dirname(__DIR__).'/Resources/config'));
        $loader->load('services.xml');

        $configuration = new Configuration();
        $config = $this->processConfiguration($configuration, $configs);

        $definition = $container->getDefinition('acme_social.twitter_client');
        $definition->replaceArgument(0, $config['twitter']['client_id']);
        $definition->replaceArgument(1, $config['twitter']['client_secret']);
    }

.. tip::

    Instead of calling ``processConfiguration()`` in your extension each time you
    provide some configuration options, you might want to use the
    :class:`Symfony\\Component\\HttpKernel\\DependencyInjection\\ConfigurableExtension`
    to do this automatically for you::

        // src/DependencyInjection/HelloExtension.php
        namespace Acme\HelloBundle\DependencyInjection;

        use Symfony\Component\DependencyInjection\ContainerBuilder;
        use Symfony\Component\HttpKernel\DependencyInjection\ConfigurableExtension;

        class AcmeHelloExtension extends ConfigurableExtension
        {
            // note that this method is called loadInternal and not load
            protected function loadInternal(array $mergedConfig, ContainerBuilder $container): void
            {
                // ...
            }
        }

    This class uses the ``getConfiguration()`` method to get the Configuration
    instance.

.. sidebar:: Processing the Configuration yourself

    Using the Config component is fully optional. The ``load()`` method gets an
    array of configuration values. You can instead parse these arrays yourself
    (e.g. by overriding configurations and using :phpfunction:`isset` to check
    for the existence of a value). Be aware that it'll be very hard to support XML::

        public function load(array $configs, ContainerBuilder $container): void
        {
            $config = [];
            // let resources override the previously set value
            foreach ($configs as $subConfig) {
                $config = array_merge($config, $subConfig);
            }

            // ... now use the flat $config array
        }

.. _bundles-configuration-parameter-defaults:

Using Container Parameters as Default Values
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Sometimes the default value of an option depends on a container parameter. For
example, a ``logging`` option that is enabled only when the application runs
in debug mode::

    // inside the Configuration class
    $treeBuilder->getRootNode()
        ->children()
            ->booleanNode('logging')->defaultValue('%kernel.debug%')->end()
        ->end()
    ;

    // inside the extension class
    $config = $this->processConfiguration($configuration, $configs);

    // when users don't set the option, this is the '%kernel.debug%' string,
    // which PHP always considers true
    if ($config['logging']) {
        // ...
    }

Symfony resolves the parameters that users write in their configuration files
(e.g. ``logging: '%kernel.debug%'``) before passing them to the extension.
However, the Config component knows nothing about container parameters, so it
returns the default value as the ``%kernel.debug%`` string. This works when
you only pass the value to a service argument or to another parameter, because
the container resolves it later. It doesn't work when the extension needs the
real value.

In that case, define the option without a default value, describe the fallback
with ``info()`` and resolve it when loading the configuration::

    // inside the Configuration class
    $treeBuilder->getRootNode()
        ->children()
            ->booleanNode('logging')
                ->info('Defaults to the value of the "kernel.debug" parameter')
            ->end()
        ->end()
    ;

    // inside the extension class (in bundles extending AbstractBundle, do this
    // in loadExtension() using its $config and $builder arguments)
    $config = $this->processConfiguration($configuration, $configs);

    // the processed config doesn't contain the option when users don't set it
    $isLoggingEnabled = $config['logging']
        ?? $container->getParameter('kernel.debug');

.. _bundles-prepend-extension:

Modifying the Configuration of Another Bundle
---------------------------------------------

When building reusable and extensible applications, developers often have to
choose between creating a single large bundle or multiple smaller bundles. A
single bundle doesn't allow users to remove the features they don't use.
Multiple bundles make configuration repetitive, because users must define the
same settings in several bundles.

To avoid this, a bundle can prepend settings to the configuration of any other
bundle, as if the user had written them in the application configuration. For
example, you can use this to configure the entity manager name used by
multiple bundles or to enable an optional feature that depends on another
bundle being loaded as well.

Since these settings are prepended, the settings defined explicitly in the
``config/*`` files override them. If more than one bundle prepends the same
option of the same extension, the bundle that is registered **first** takes
priority: bundles registered later won't override that option.

Prepending Configuration in the Bundle Class
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

In bundles extending the :class:`Symfony\\Component\\HttpKernel\\Bundle\\AbstractBundle`
class, define the :method:`Symfony\\Component\\HttpKernel\\Bundle\\AbstractBundle::prependExtension`
method::

    // src/AcmeHelloBundle.php
    namespace Acme\HelloBundle;

    use Symfony\Component\DependencyInjection\ContainerBuilder;
    use Symfony\Component\DependencyInjection\Loader\Configurator\ContainerConfigurator;
    use Symfony\Component\HttpKernel\Bundle\AbstractBundle;

    class AcmeHelloBundle extends AbstractBundle
    {
        public function prependExtension(ContainerConfigurator $container, ContainerBuilder $builder): void
        {
            // prepend some config options
            $builder->prependExtensionConfig('framework', [
                'cache' => ['prefix_seed' => 'acme/hello'],
            ]);

            // prepend the config defined in a file
            $container->import('../config/packages/cache.php');
        }
    }

.. note::

    The ``prependExtension()`` method is called only at compile time.

.. versionadded:: 7.1

    Prepending the configuration imported with the
    :method:`Symfony\\Component\\DependencyInjection\\Loader\\Configurator\\ContainerConfigurator::import`
    method inside ``prependExtension()`` was introduced in Symfony 7.1.

Alternatively, pass ``true`` as the third argument of the
:method:`Symfony\\Component\\DependencyInjection\\Loader\\Configurator\\ContainerConfigurator::extension`
method to prepend the given configuration instead of appending it::

    public function prependExtension(ContainerConfigurator $container, ContainerBuilder $builder): void
    {
        // ...

        $container->extension('framework', [
            'cache' => ['prefix_seed' => 'acme/hello'],
        ], true);
    }

.. versionadded:: 7.1

    The ``prepend`` parameter of the
    :method:`Symfony\\Component\\DependencyInjection\\Loader\\Configurator\\ContainerConfigurator::extension`
    method was added in Symfony 7.1.

Prepending Configuration in the Extension Class
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

In bundles that define an extension class, make that class implement
:class:`Symfony\\Component\\DependencyInjection\\Extension\\PrependExtensionInterface`::

    // src/DependencyInjection/AcmeHelloExtension.php
    namespace Acme\HelloBundle\DependencyInjection;

    use Symfony\Component\DependencyInjection\ContainerBuilder;
    use Symfony\Component\DependencyInjection\Extension\PrependExtensionInterface;
    use Symfony\Component\HttpKernel\DependencyInjection\Extension;

    class AcmeHelloExtension extends Extension implements PrependExtensionInterface
    {
        // ...

        public function prepend(ContainerBuilder $container): void
        {
            // ...
        }
    }

Symfony calls the :method:`Symfony\\Component\\DependencyInjection\\Extension\\PrependExtensionInterface::prepend`
method of all extensions before calling the
:method:`Symfony\\Component\\DependencyInjection\\Extension\\ExtensionInterface::load`
method of any of them. Inside it, you have full access to the
:class:`Symfony\\Component\\DependencyInjection\\ContainerBuilder` instance
and you can call its
:method:`Symfony\\Component\\DependencyInjection\\ContainerBuilder::prependExtensionConfig`
method to prepend settings to any extension.

The following example prepends a setting to the configuration of several
bundles and disables an option in them when another bundle is not registered::

    // src/DependencyInjection/AcmeHelloExtension.php
    public function prepend(ContainerBuilder $container): void
    {
        $bundles = $container->getParameter('kernel.bundles');
        if (!isset($bundles['AcmeGoodbyeBundle'])) {
            // AcmeGoodbyeBundle is not registered, so set "use_acme_goodbye"
            // to false in the config of "acme_something" and "acme_other";
            // if the user sets it to true in their config/packages/ files,
            // the final value will be true
            foreach (['acme_something', 'acme_other'] as $name) {
                if ($container->hasExtension($name)) {
                    $container->prependExtensionConfig($name, [
                        'use_acme_goodbye' => false,
                    ]);
                }
            }
        }

        // get the configuration of AcmeHelloExtension (it's a list of configuration)
        $configs = $container->getExtensionConfig($this->getAlias());

        // iterate in reverse to preserve the original order after prepending the config
        foreach (array_reverse($configs) as $config) {
            // check if entity_manager_name is set in the "acme_hello" configuration
            if (isset($config['entity_manager_name'])) {
                // prepend the acme_something settings with the entity_manager_name
                $container->prependExtensionConfig('acme_something', [
                    'entity_manager_name' => $config['entity_manager_name'],
                ]);
            }
        }
    }

If AcmeGoodbyeBundle is not registered and the ``entity_manager_name`` option
of ``acme_hello`` is set to ``non_default``, this is the equivalent of writing
the following configuration:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/acme_something.yaml
        acme_something:
            # ...
            use_acme_goodbye: false
            entity_manager_name: non_default

        acme_other:
            # ...
            use_acme_goodbye: false

    .. code-block:: xml

        <!-- config/packages/acme_something.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <container xmlns="http://symfony.com/schema/dic/services"
            xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xmlns:acme-something="http://example.org/schema/dic/acme_something"
            xmlns:acme-other="http://example.org/schema/dic/acme_other"
            xsi:schemaLocation="http://symfony.com/schema/dic/services
                https://symfony.com/schema/dic/services/services-1.0.xsd
                http://example.org/schema/dic/acme_something
                https://example.org/schema/dic/acme_something/acme_something-1.0.xsd
                http://example.org/schema/dic/acme_other
                https://example.org/schema/dic/acme_other/acme_other-1.0.xsd"
        >
            <acme-something:config use-acme-goodbye="false">
                <!-- ... -->
                <acme-something:entity-manager-name>non_default</acme-something:entity-manager-name>
            </acme-something:config>

            <acme-other:config use-acme-goodbye="false">
                <!-- ... -->
            </acme-other:config>

        </container>

    .. code-block:: php

        // config/packages/acme_something.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return static function (ContainerConfigurator $container): void {
            $container->extension('acme_something', [
                // ...
                'use_acme_goodbye' => false,
                'entity_manager_name' => 'non_default',
            ]);
            $container->extension('acme_other', [
                // ...
                'use_acme_goodbye' => false,
            ]);
        };

.. _bundle-config-dump-reference:

Dump the Configuration
----------------------

The ``config:dump-reference`` command dumps the default configuration of a
bundle in the console using the Yaml format.

As long as your bundle's configuration is located in the standard location
(``<YourBundle>/src/DependencyInjection/Configuration``) and does not have
a constructor, it will work automatically. If you
have something different, your ``Extension`` class must override the
:method:`Extension::getConfiguration() <Symfony\\Component\\DependencyInjection\\Extension\\Extension::getConfiguration>`
method and return an instance of your ``Configuration``.

Supporting XML
--------------

Symfony allows people to provide the configuration in three different formats:
Yaml, XML and PHP. Both Yaml and PHP use the same syntax and are supported by
default when using the Config component. Supporting XML requires you to do some
more things. But when sharing your bundle with others, it is recommended that
you follow these steps.

Make your Config Tree ready for XML
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Config component provides some methods by default to allow it to correctly
process XML configuration. See ":ref:`component-config-normalization`" of the
component documentation. However, you can do some optional things as well, which
will improve the experience of using XML configuration:

Choosing an XML Namespace
~~~~~~~~~~~~~~~~~~~~~~~~~

In XML, the `XML namespace`_ is used to determine which elements belong to the
configuration of a specific bundle. The namespace is returned from the
:method:`Extension::getNamespace() <Symfony\\Component\\DependencyInjection\\Extension\\Extension::getNamespace>`
method. By convention, the namespace is a URL (it doesn't have to be a valid
URL nor does it need to exist). By default, the namespace for a bundle is
``http://example.org/schema/dic/DI_ALIAS``, where ``DI_ALIAS`` is the DI alias of
the extension. You might want to change this to a more professional URL::

    // src/DependencyInjection/AcmeHelloExtension.php
    namespace Acme\HelloBundle\DependencyInjection;

    // ...
    class AcmeHelloExtension extends Extension
    {
        // ...

        public function getNamespace(): string
        {
            return 'http://acme_company.com/schema/dic/hello';
        }
    }

.. deprecated:: 7.4

    The ``getNamespace()`` method, together with XML support, is deprecated
    since Symfony 7.4 and will be removed in Symfony 8.0.

    If your bundle needs to remain compatible with older Symfony versions that
    still support XML, keep this method and add the ``@deprecated`` annotation to it.

Providing an XML Schema
~~~~~~~~~~~~~~~~~~~~~~~

XML has a very useful feature called `XML schema`_. This allows you to
describe all possible elements and attributes and their values in an XML Schema
Definition (an XSD file). This XSD file is used by IDEs for autocompletion and
it is used by the Config component to validate the elements.

In order to use the schema, the XML configuration file must provide an
``xsi:schemaLocation`` attribute pointing to the XSD file for a certain XML
namespace. This location always starts with the XML namespace. This XML
namespace is then replaced with the XSD validation base path returned from the
:method:`Extension::getXsdValidationBasePath() <Symfony\\Component\\DependencyInjection\\Extension\\ExtensionInterface::getXsdValidationBasePath>`
method. This namespace is then followed by the rest of the path from the base
path to the file itself.

By convention, the XSD file lives in the ``config/schema/`` directory, but you
can place it anywhere you like. You should return this path as the base path::

    // src/DependencyInjection/AcmeHelloExtension.php
    namespace Acme\HelloBundle\DependencyInjection;

    // ...
    class AcmeHelloExtension extends Extension
    {
        // ...

        public function getXsdValidationBasePath(): string
        {
            return __DIR__.'/../config/schema';
        }
    }

.. deprecated:: 7.4

    The ``getXsdValidationBasePath()`` method, together with XML support, is
    deprecated since Symfony 7.4 and will be removed in Symfony 8.0.

    If your bundle needs to remain compatible with older Symfony versions that
    still support XML, keep this method and add the ``@deprecated`` annotation to it.

Assuming the XSD file is called ``hello-1.0.xsd``, the schema location will be
``https://acme_company.com/schema/dic/hello/hello-1.0.xsd``:

.. code-block:: xml

    <!-- config/packages/acme_hello.xml -->
    <?xml version="1.0" encoding="UTF-8" ?>
    <container xmlns="http://symfony.com/schema/dic/services"
        xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xmlns:acme-hello="http://acme_company.com/schema/dic/hello"
        xsi:schemaLocation="http://symfony.com/schema/dic/services
            https://symfony.com/schema/dic/services/services-1.0.xsd
            http://acme_company.com/schema/dic/hello
            https://acme_company.com/schema/dic/hello/hello-1.0.xsd"
    >
        <acme-hello:config>
            <!-- ... -->
        </acme-hello:config>

        <!-- ... -->
    </container>

.. _`FrameworkBundle Configuration`: https://github.com/symfony/symfony/blob/master/src/Symfony/Bundle/FrameworkBundle/DependencyInjection/Configuration.php
.. _`TwigBundle Configuration`: https://github.com/symfony/symfony/blob/master/src/Symfony/Bundle/TwigBundle/DependencyInjection/Configuration.php
.. _`XML namespace`: https://en.wikipedia.org/wiki/XML_namespace
.. _`XML schema`: https://en.wikipedia.org/wiki/XML_schema
.. _`snake case`: https://en.wikipedia.org/wiki/Snake_case
