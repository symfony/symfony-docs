Doctrine Events
===============

`Doctrine`_, the set of PHP libraries used by Symfony to work with databases,
provides a lightweight event system to update entities during the application
execution. These events, called `lifecycle events`_, allow performing tasks such
as *"update the createdAt property automatically right before persisting entities
of this type"*.

Doctrine triggers events before/after performing the most common entity
operations (e.g. ``prePersist/postPersist``, ``preUpdate/postUpdate``) and also
on other common tasks (e.g. ``loadClassMetadata``, ``onClear``).

There are different ways to listen to these Doctrine events:

* **Lifecycle callbacks**, they are defined as public methods on the entity classes.
  They can't use services, so they are intended for **very simple logic** related
  to a single entity;
* **Entity listeners**, they are defined as classes with callback methods for the
  events you want to respond to. They can use services, but they are only called
  for the entities of a certain class, so they are ideal for **complex event logic
  related to a single entity**;
* **Lifecycle listeners**, they are similar to entity listeners but their event
  methods are called for all entities, not only those of a certain type. They are
  ideal for **sharing event logic between entities**.

The performance of each type of listener depends on how many entities it applies to:
lifecycle callbacks are faster than entity listeners, which in turn are faster
than lifecycle listeners.

This article only explains the basics about Doctrine events when using them
inside a Symfony application. Read the `official docs about Doctrine events`_
to learn everything about them.

.. seealso::

    This article covers listeners for Doctrine ORM. If you are
    using ODM for MongoDB, read the `DoctrineMongoDBBundle documentation`_.

Doctrine Lifecycle Callbacks
----------------------------

Lifecycle callbacks are defined as public methods inside the entity you want to modify.
For example, suppose you want to set a ``createdAt`` date column to the current
date, but only when the entity is first persisted (i.e. inserted). To do so,
define a callback for the ``prePersist`` Doctrine event:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Entity/Product.php
        namespace App\Entity;

        use Doctrine\ORM\Mapping as ORM;

        // When using attributes, make sure to add #[ORM\HasLifecycleCallbacks]
        // to the class of the entity where you define the callback

        #[ORM\Entity]
        #[ORM\HasLifecycleCallbacks]
        class Product
        {
            // ...

            #[ORM\PrePersist]
            public function setCreatedAtValue(): void
            {
                $this->createdAt = new \DateTimeImmutable();
            }
        }

    .. code-block:: yaml

        # config/doctrine/Product.orm.yml
        App\Entity\Product:
            type: entity
            # ...
            lifecycleCallbacks:
                prePersist: ['setCreatedAtValue']

    .. code-block:: xml

        <!-- config/doctrine/Product.orm.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <doctrine-mapping xmlns="http://doctrine-project.org/schemas/orm/doctrine-mapping"
            xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xsi:schemaLocation="http://doctrine-project.org/schemas/orm/doctrine-mapping
                https://doctrine-project.org/schemas/orm/doctrine-mapping.xsd">

            <entity name="App\Entity\Product">
                <!-- ... -->
                <lifecycle-callbacks>
                    <lifecycle-callback type="prePersist" method="setCreatedAtValue"/>
                </lifecycle-callbacks>
            </entity>
        </doctrine-mapping>

.. note::

    Some lifecycle callbacks receive an argument that provides access to
    useful information such as the current entity manager (e.g. the ``preUpdate``
    callback receives a ``PreUpdateEventArgs $event`` argument).

Doctrine Entity Listeners
-------------------------

Entity listeners are defined as PHP classes that listen to a single Doctrine
event on a single entity class. For example, suppose that you want to send some
notifications whenever a ``User`` entity is modified in the database.

First, define a PHP class that handles the ``postUpdate`` Doctrine event::

    // src/EventListener/UserChangedNotifier.php
    namespace App\EventListener;

    use App\Entity\User;
    use Doctrine\ORM\Event\PostUpdateEventArgs;

    class UserChangedNotifier
    {
        // the entity listener methods receive two arguments:
        // the entity instance and the lifecycle event
        public function postUpdate(User $user, PostUpdateEventArgs $event): void
        {
            // ... do something to notify the changes
        }
    }

Then, add the ``#[AsEntityListener]`` attribute to the class to enable it as
a Doctrine entity listener in your application::

        // src/EventListener/UserChangedNotifier.php
        namespace App\EventListener;

        // ...
        use App\Entity\User;
        use Doctrine\Bundle\DoctrineBundle\Attribute\AsEntityListener;
        use Doctrine\ORM\Events;

        #[AsEntityListener(event: Events::postUpdate, method: 'postUpdate', entity: User::class)]
        class UserChangedNotifier
        {
            // ...
        }

Alternatively, if you prefer to not use PHP attributes, you must
configure a service for the entity listener and :doc:`tag it </service_container/tags>`
with the ``doctrine.orm.entity_listener`` tag as follows:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            # ...

            App\EventListener\UserChangedNotifier:
                tags:
                    -
                        # these are the options required to define the entity listener
                        name: 'doctrine.orm.entity_listener'
                        event: 'postUpdate'
                        entity: 'App\Entity\User'

                        # these are other options that you may define if needed

                        # set the 'entity_manager' option if the listener is not associated with the default manager
                        # entity_manager: 'custom'

                        # by default, Symfony looks for a method called after the event (e.g. postUpdate())
                        # if it doesn't exist, it tries to execute the '__invoke()' method, but you can
                        # configure a custom method name with the 'method' option
                        # method: 'checkUserChanges'

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Entity\User;
        use App\EventListener\UserChangedNotifier;

        return App::config([
            'services' => [
                UserChangedNotifier::class => [
                    'tags' => [
                        [
                            'doctrine.orm.entity_listener' => [
                                // these are the options required to define the entity listener
                                'event' => 'postUpdate',
                                'entity' => User::class,

                                // these are other options that you may define if needed

                                // set the 'entity_manager' option if the listener is not associated with the default manager
                                // 'entity_manager' => 'custom'

                                // by default, Symfony looks for a method called after the event (e.g. postUpdate())
                                // if it doesn't exist, it tries to execute the '__invoke()' method, but you can
                                // configure a custom method name with the 'method' option
                                // 'method' => 'checkUserChanges'
                            ],
                        ],
                    ],
                ],
            ],
        ]);

.. _doctrine-lifecycle-listener:

Doctrine Lifecycle Listeners
----------------------------

Lifecycle listeners are defined as PHP classes that listen to a single Doctrine
event on all the application entities. For example, suppose that you want to
update some search index whenever a new entity is persisted in the database. To
do so, define a listener for the ``postPersist`` Doctrine event::

    // src/EventListener/SearchIndexer.php
    namespace App\EventListener;

    use App\Entity\Product;
    use Doctrine\ORM\Event\PostPersistEventArgs;

    class SearchIndexer
    {
        // the listener methods receive an argument which gives you access to
        // both the entity object of the event and the entity manager itself
        public function postPersist(PostPersistEventArgs $args): void
        {
            $entity = $args->getObject();

            // if this listener only applies to certain entity types,
            // add some code to check the entity type as early as possible
            if (!$entity instanceof Product) {
                return;
            }

            $entityManager = $args->getObjectManager();
            // ... do something with the Product entity
        }
    }

Then, add the ``#[AsDoctrineListener]`` attribute to the class to enable it as
a Doctrine listener in your application::

        // src/EventListener/SearchIndexer.php
        namespace App\EventListener;

        use Doctrine\Bundle\DoctrineBundle\Attribute\AsDoctrineListener;
        use Doctrine\ORM\Events;

        #[AsDoctrineListener(event: Events::postPersist, priority: 500, connection: 'default')]
        class SearchIndexer
        {
            // ...
        }

Alternatively, if you prefer to not use PHP attributes, you must enable the
listener in the Symfony application by creating a new service for it and
:doc:`tagging it </service_container/tags>` with the ``doctrine.event_listener`` tag:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            # ...

            App\EventListener\SearchIndexer:
                tags:
                    -
                        name: 'doctrine.event_listener'
                        # this is the only required option for the lifecycle listener tag
                        event: 'postPersist'

                        # listeners can define their priority in case listeners are associated
                        # with the same event (default priority = 0; higher numbers = listener is run earlier)
                        priority: 500

                        # you can also restrict listeners to a specific Doctrine connection
                        connection: 'default'

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\EventListener\SearchIndexer;

        return App::config([
            'services' => [
                SearchIndexer::class => [
                    'tags' => [
                        [
                            'doctrine.event_listener' => [
                                // this is the only required option for the lifecycle listener tag
                                'event' => 'postPersist',

                                // listeners can define their priority in case multiple listeners are associated
                                // with the same event (default priority = 0; higher numbers = listener is run earlier)
                                'priority' => 500,

                                // you can also restrict listeners to a specific Doctrine connection
                                'connection' => 'default',
                            ],
                        ],
                    ],
                ],
            ],
        ]);

.. tip::

    The value of the ``connection`` option can also be a
    :ref:`configuration parameter <configuration-parameters>`.

Ordering Lifecycle Listeners
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``before`` and ``after`` options of the ``doctrine.event_listener``
    tag were introduced in Symfony 8.2.

When a listener must run right before or after another listener that you don't
control (e.g. one defined by a bundle), using priorities requires finding out
the priority of that other listener. Instead, use the ``before`` and ``after``
options of the ``doctrine.event_listener`` tag to reference that listener
directly. For example, to update the search index only after the listener of
some audit bundle has run:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            # ...

            App\EventListener\SearchIndexer:
                tags:
                    -
                        name: 'doctrine.event_listener'
                        event: 'postPersist'
                        # the value is the service ID of the other listener;
                        # use an array to reference more than one listener
                        after: 'Acme\AuditBundle\EventListener\AuditLogger'

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Acme\AuditBundle\EventListener\AuditLogger;
        use App\EventListener\SearchIndexer;

        return App::config([
            'services' => [
                SearchIndexer::class => [
                    'tags' => [
                        [
                            'doctrine.event_listener' => [
                                'event' => 'postPersist',
                                // the value is the service ID of the other listener;
                                // use an array to reference more than one listener
                                'after' => AuditLogger::class,
                            ],
                        ],
                    ],
                ],
            ],
        ]);

Symfony resolves these constraints when compiling the container. If the
referenced listener doesn't exist or doesn't listen to the same event on the
same Doctrine connection, the constraint is ignored. This way, your listener
keeps working when the optional bundle that defines the other listener isn't
installed.

These constraints also work together with priorities. A listener that doesn't
define a priority is placed wherever its constraints require. A listener that
defines a priority keeps it, and its constraints only change its order among
the listeners with that same priority. If a constraint contradicts a priority,
or if constraints create a cycle (e.g. A runs after B and B runs after A),
compiling the container fails.

.. note::

    The ``#[AsDoctrineListener]`` attribute doesn't support the ``before``
    and ``after`` options; use the ``doctrine.event_listener`` tag instead.

.. _`Doctrine`: https://www.doctrine-project.org/
.. _`lifecycle events`: https://www.doctrine-project.org/projects/doctrine-orm/en/current/reference/events.html#lifecycle-events
.. _`official docs about Doctrine events`: https://www.doctrine-project.org/projects/doctrine-orm/en/current/reference/events.html
.. _`DoctrineMongoDBBundle documentation`: https://www.doctrine-project.org/projects/doctrine-mongodb-bundle/en/current/index.html
