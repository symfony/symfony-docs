Doctrine DBAL Cache Adapter
===========================

.. seealso::

    This article explains how to create and configure the Doctrine DBAL adapter
    itself. In Symfony applications, you can use the
    ``cache.adapter.doctrine_dbal`` service by
    :ref:`configuring the cache <cache-configuration-with-frameworkbundle>`.

The Doctrine DBAL adapters store the cache items in a table of an SQL database.

.. note::

    This adapter implements :class:`Symfony\\Component\\Cache\\PruneableInterface`,
    allowing for manual :ref:`pruning of expired cache entries <component-cache-cache-pool-prune>`
    by calling the ``prune()`` method.

The :class:`Symfony\\Component\\Cache\\Adapter\\DoctrineDbalAdapter` requires a
`Doctrine DBAL Connection`_ or a `Doctrine DBAL URL`_ as its first parameter.
You can pass a namespace, default cache lifetime, options array and
:ref:`marshaller <cache-component-marshalling>` as the other optional
arguments::

    use Symfony\Component\Cache\Adapter\DoctrineDbalAdapter;

    $cache = new DoctrineDbalAdapter(

        // a Doctrine DBAL connection or DBAL URL
        $databaseConnectionOrURL,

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

.. note::

    DBAL connections are lazy-loaded by default; some additional options may be
    necessary to detect the database engine and version without opening the
    connection.

The adapter uses SQL syntax that is optimized for the database server that it is
connected to. The following database servers are known to be compatible:

* MySQL 5.7 and newer
* MariaDB 10.2 and newer
* Oracle 10g and newer
* SQL Server 2012 and newer
* SQLite 3.24 or later
* PostgreSQL 9.5 or later

.. note::

    Newer releases of Doctrine DBAL might increase these minimal versions. Check
    the manual page on `Doctrine DBAL Platforms`_ to see if your database server
    is compatible with the installed Doctrine DBAL version.

When the adapter creates the connection from the URL of an SQLite database
(with the ``pdo_sqlite`` or ``sqlite3`` driver), add ``wal=1`` to the query
string of that URL to enable the WAL mode of SQLite. Read
:ref:`how to use the WAL mode of SQLite <pdo-adapter-sqlite-wal>` to learn
about the benefits and limitations of this mode.

.. versionadded:: 8.3

    The ``wal`` option of SQLite URLs was introduced in Symfony 8.3.

.. _`Doctrine DBAL Connection`: https://github.com/doctrine/dbal/blob/master/src/Connection.php
.. _`Doctrine DBAL URL`: https://www.doctrine-project.org/projects/doctrine-dbal/en/current/reference/configuration.html#connecting-using-a-url
.. _`Doctrine DBAL Platforms`: https://www.doctrine-project.org/projects/doctrine-dbal/en/current/reference/platforms.html
