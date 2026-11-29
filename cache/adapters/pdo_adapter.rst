PDO Cache Adapter
=================

.. seealso::

    This article explains how to create and configure the PDO adapter itself.
    In Symfony applications, you can use the ``cache.adapter.pdo`` service by
    :ref:`configuring the cache <cache-configuration-with-frameworkbundle>`.

The PDO adapters store the cache items in a table of an SQL database.

.. note::

    This adapter implements :class:`Symfony\\Component\\Cache\\PruneableInterface`,
    allowing for manual :ref:`pruning of expired cache entries <component-cache-cache-pool-prune>`
    by calling the ``prune()`` method.

The :class:`Symfony\\Component\\Cache\\Adapter\\PdoAdapter` requires a
:phpclass:`PDO` instance or a `DSN`_ as its first parameter. You can pass a
namespace, default cache lifetime, options array and
:ref:`marshaller <cache-component-marshalling>` as the other optional arguments::

    use Symfony\Component\Cache\Adapter\PdoAdapter;

    $cache = new PdoAdapter(

        // a PDO connection or DSN for lazy connecting through PDO
        $databaseConnectionOrDSN,

        // the string prefixed to the keys of the items stored in this cache
        $namespace = '',

        // the default lifetime (in seconds) for cache items that do not define their
        // own lifetime, with a value 0 causing items to be stored indefinitely (i.e.
        // until the database table is truncated or its rows are otherwise deleted)
        $defaultLifetime = 0,

        // an array of options for configuring the database table and connection
        $options = [],

        // an optional marshaller object used to serialize the cache items before storing them
        $marshaller = null
    );

The table where values are stored is created automatically on the first call to
the :method:`Symfony\\Component\\Cache\\Adapter\\PdoAdapter::save` method.
You can also create this table explicitly by calling the
:method:`Symfony\\Component\\Cache\\Adapter\\PdoAdapter::createTable` method in
your code.

.. tip::

    When passed a `Data Source Name (DSN)`_ string (instead of a database connection
    class instance), the connection will be lazy-loaded when needed.

.. _pdo-tag-aware-adapter:

Working with Tags
-----------------

.. versionadded:: 8.2

    The ``PdoTagAwareAdapter`` and the ``cache.adapter.pdo_tag_aware`` service
    were introduced in Symfony 8.2.

The :class:`Symfony\\Component\\Cache\\Adapter\\PdoTagAwareAdapter` takes
the same arguments as ``PdoAdapter`` and adds native support for
:ref:`cache tags <cache-component-tags>`. It stores the tags in a second table
(one row per item and tag, with an index on the tag column), so invalidating
tags runs a single ``DELETE`` query::

    use Symfony\Component\Cache\Adapter\PdoTagAwareAdapter;

    $cache = new PdoTagAwareAdapter($databaseConnectionOrDSN);

    $item = $cache->getItem('cache_key');
    $item->set('cache_value');
    $item->tag(['tag_1', 'tag_2']);
    $cache->save($item);

    // deletes all the items tagged with "tag_1"
    $cache->invalidateTags(['tag_1']);

Use this adapter instead of wrapping ``PdoAdapter`` with the
:class:`Symfony\\Component\\Cache\\Adapter\\TagAwareAdapter`, which stores
the tag versions as regular cache items and needs extra queries to check them
when reading and saving tagged items.

Both tables are created automatically when they are first needed. Unlike
``PdoAdapter``, this adapter doesn't provide a method to create them explicitly.

Invalidating tags deletes the tagged items but keeps their rows in the tags
table. Call the ``prune()`` method to also delete the rows of the tags table
that don't belong to any existing item.

In addition to the options of ``PdoAdapter``, this adapter defines the following
options to configure the tags table:

==========================  ===========================
Option                      Default value
==========================  ===========================
``db_tags_table``           ``cache_tags``
``db_tags_col``             ``item_tag``
``db_tags_tag_index_name``  ``idx_cache_tags_item_tag``
==========================  ===========================

In Symfony applications, use the ``cache.adapter.pdo_tag_aware`` adapter. Pools
based on it support tags on their own, so you don't need to set their ``tags``
option. The ``provider`` of the pool defaults to the value of the
``default_pdo_provider`` option, which has no default value, so you must set
one of them:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/cache.yaml
        framework:
            cache:
                pools:
                    my_cache_pool:
                        adapter: cache.adapter.pdo_tag_aware
                        provider: 'pgsql:host=localhost'

    .. code-block:: php

        // config/packages/cache.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'cache' => [
                    'pools' => [
                        'my_cache_pool' => [
                            'adapter' => 'cache.adapter.pdo_tag_aware',
                            'provider' => 'pgsql:host=localhost',
                        ],
                    ],
                ],
            ],
        ]);

.. _pdo-adapter-sqlite-wal:

Using the WAL Mode of SQLite
----------------------------

.. versionadded:: 8.3

    The ``wal`` option of SQLite DSNs was introduced in Symfony 8.3.

By default, SQLite uses a rollback journal, which syncs the database file to
disk on every write and blocks readers while saving items. Add ``wal=1`` to the
query string of an SQLite DSN to enable the `WAL mode`_ of SQLite (along with
``synchronous=NORMAL``) when the adapter opens the connection::

    use Symfony\Component\Cache\Adapter\PdoAdapter;

    // the value of "wal" must be a boolean (e.g. 1, 0, true or false);
    // in-memory databases don't support this mode
    $cache = new PdoAdapter('sqlite:/path/to/cache.sqlite?wal=1');

This option works the same way with ``PdoTagAwareAdapter`` and with the
:doc:`Doctrine DBAL adapter </cache/adapters/doctrine_dbal_adapter>`. It only
applies to the connections created from a DSN; when you pass a ``PDO``
instance, the adapter doesn't change its settings.

In Symfony applications, add the option to the
:ref:`DSN of the app cache <cache-app-dsn>`:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/cache.yaml
        framework:
            cache:
                default_provider: 'sqlite:%kernel.cache_dir%/app.sqlite?wal=1'

    .. code-block:: php

        // config/packages/cache.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'cache' => [
                    'default_provider' => 'sqlite:%kernel.cache_dir%/app.sqlite?wal=1',
                ],
            ],
        ]);

While the database is open, SQLite stores two additional files next to it (with
the ``-wal`` and ``-shm`` suffixes). The WAL mode is saved in the database file,
so it remains enabled after removing the option or setting it to ``0``.

.. warning::

    The WAL mode requires all processes that use the database to run on the
    same host, so don't store the database file on a network filesystem.

.. _`DSN`: https://php.net/manual/pdo.drivers.php
.. _`Data Source Name (DSN)`: https://en.wikipedia.org/wiki/Data_source_name
.. _`WAL mode`: https://www.sqlite.org/wal.html
