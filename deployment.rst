.. _how-to-deploy-a-symfony2-application:

How to Deploy a Symfony Application
===================================

Deploying a Symfony application can be a complex and varied task depending on
the setup and the requirements of your application. This article is not a
step-by-step guide, but rather a general list of the most common requirements and
ideas for deployment.

.. _symfony2-deployment-basics:

Symfony Deployment Basics
-------------------------

The typical steps taken while deploying a Symfony application include:

#. Upload your code to the production server;
#. Configure your production environment variables and secrets;
#. Install your vendor dependencies (typically done via Composer and may be done
   before uploading);
#. Compile your assets, if needed;
#. Run database migrations or similar tasks to update any changed data structures;
#. Clear (and optionally, warm up) your cache.

A deployment may also include other tasks, such as:

* Tagging a particular version of your code as a release in your source control
  repository;
* Creating a temporary staging area to build your updated setup "offline";
* Running any tests available and :ref:`linting Twig templates <linting-twig-templates>`
  to ensure code and/or server stability;
* Removing any unnecessary files from the ``public/`` directory to keep your
  production environment clean;
* Clearing external cache systems (like `Memcached`_ or `Redis`_).

How to Deploy a Symfony Application
-----------------------------------

There are several ways you can deploy a Symfony application. Start with a few
basic deployment strategies and build up from there.

Basic File Transfer
~~~~~~~~~~~~~~~~~~~

The most basic way of deploying an application is copying the files manually
via FTP/SCP (or a similar method). This has its disadvantages as you lack
control over the system as the upgrade progresses. This method also requires you
to take some manual steps after transferring the files (see `Common Deployment Tasks`_).

Using Source Control
~~~~~~~~~~~~~~~~~~~~

If you're using source control (e.g. Git or SVN), you can simplify by having
your live installation also be a copy of your repository. When you're ready to
upgrade, fetch the latest updates from your source control
system. When using Git, a common approach is to create a tag for each release
and check out the appropriate tag on deployment (see `Git Tagging`_).

This makes updating your files *easier*, but you still need to take other
steps manually (see `Common Deployment Tasks`_).

Using Platforms as a Service
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Using a Platform as a Service (PaaS) can be a great way to deploy your Symfony
app quickly. There are many PaaS, but we recommend `Upsun`_ as it
provides a dedicated Symfony integration and helps fund the Symfony development.

Using Build Scripts and other Tools
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

There are also tools to make deployment less difficult. `Deployer`_ is a
deployment tool written in PHP that provides ready-to-use recipes for common
Symfony deployment tasks.

.. _deployment-standalone-binary:

Packaging an Application as a Standalone Binary
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

FrankenPHP can package your Symfony application, its dependencies and public
assets, PHP, and the Caddy web server into one executable. Build the executable for
the operating system and CPU architecture where you intend to run it. The
following example targets Linux with glibc.

**Prepare the application.** Work in a clean copy of your project containing only
the files you intend to ship. Keep local environment overrides, credentials,
private keys, and runtime data outside this directory. Install the production
dependencies and run your project's asset build:

.. code-block:: terminal

    $ export APP_ENV=prod APP_DEBUG=0
    $ composer install --no-dev --optimize-autoloader
    # If the project uses AssetMapper:
    $ php bin/console asset-map:compile

Run any additional steps your asset pipeline requires before compiling the
assets. For example, an application that uses SassBundle must compile its Sass
sources first. Include the generated files under ``public/`` and the
``vendor/`` directory in the build context. Clear generated cache files from
``var/cache/`` before packaging, since they may contain paths from the build
machine.

**Build the executable.** In the prepared directory, create a
``static-build.Dockerfile`` with the following content:

.. code-block:: dockerfile

    FROM dunglas/frankenphp:static-builder-gnu
    WORKDIR /go/src/app/dist/app
    COPY . .
    WORKDIR /go/src/app
    ENV PHP_VERSION=8.5
    ENV PHP_EXTENSIONS=ctype,dom,filter,iconv,intl,mbstring,pdo_sqlite,session,simplexml,sqlite3,tokenizer,xml
    RUN EMBED=dist/app/ ./build-static.sh

For Linux ARM64, for example when building on Apple Silicon with Docker Desktop,
use the following commands. For Linux amd64, use ``linux/amd64`` and extract
``frankenphp-linux-x86_64`` instead.

.. code-block:: terminal

    $ docker build --platform linux/arm64 -t symfony-binary -f static-build.Dockerfile .
    $ container=$(docker create --platform linux/arm64 symfony-binary)
    $ docker cp "$container:/go/src/app/dist/frankenphp-linux-aarch64" ./my-app
    $ docker rm "$container"

This example uses PHP 8.5 and the extensions for Symfony Demo. Choose a
``PHP_VERSION`` compatible with your lock file and adjust ``PHP_EXTENSIONS``
for your project. Run ``composer check-platform-reqs --no-dev`` to see the
extensions declared by your dependencies, and include extensions needed by
your application configuration, such as ``session`` for session support.
See the `FrankenPHP embedding guide`_ for other build options. The community tool
`ModernPHP`_ also supports selecting PHP
extensions in ``modernphp.yaml`` and pinning Linux build inputs in a lockfile.

**Run the executable.** Copy ``my-app`` to the target machine and configure
``APP_ENV=prod``, ``APP_SECRET`` and any service credentials required by your
application in the process environment. Keep files that must survive a restart
or upgrade, such as a SQLite database or user uploads, in a writable directory
outside the embedded application. For example, configure Doctrine's
``DATABASE_URL`` to point to a database on that machine.

Start the web server and use a second terminal to check a route in your application:

.. code-block:: terminal

    $ ./my-app php-server --root public --listen 127.0.0.1:8080
    $ curl --fail http://127.0.0.1:8080/

.. tip::

    To try this with `Symfony Demo`_, move its sample SQLite database outside
    the build directory and set ``DATABASE_URL`` to its absolute location on the
    target machine (for example, ``sqlite:////srv/my-app/database.sqlite``).
    Check the ``/en/blog/`` route to verify that the application can read it.

.. _common-post-deployment-tasks:

Common Deployment Tasks
-----------------------

Before and after deploying your actual source code, there are a number of common
things you'll need to do:

A) Check Requirements
~~~~~~~~~~~~~~~~~~~~~

There are some :ref:`technical requirements for running Symfony applications <symfony-tech-requirements>`.
On your development machine, the recommended way to check these requirements is
to use `Symfony CLI`_. However, on your production server you might prefer not to
install the Symfony CLI tool. In those cases, install this other package in
your application:

.. code-block:: terminal

    $ composer require symfony/requirements-checker

Then, make sure that the checker is included in your Composer scripts:

.. code-block:: json

    {
        "...": "...",

        "scripts": {
            "auto-scripts": {
                "vendor/bin/requirements-checker": "php-script",
                "...": "..."
            },

            "...": "..."
        }
    }

.. _b-configure-your-app-config-parameters-yml-file:

B) Configure your Environment Variables
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Most Symfony applications read their configuration from environment variables.
While developing locally, you'll usually store these in :ref:`.env files <configuration-env-var-in-dev>`.
On production, you have two options:

1. Create "real" environment variables. How you set environment variables depends
   on your setup: they can be set at the command line, in your Nginx configuration,
   or via other methods provided by your hosting service;

2. Or, create a ``.env.prod.local`` file that contains values specific to your
   production environment.

There is no significant advantage to either option: use whichever is most natural
for your hosting environment.

Set :ref:`APP_SECRET <configuration-framework-secret>` to a random value that
is unique to your production application:

.. code-block:: terminal

    # this generates a random string of 32 characters
    $ php -r 'echo bin2hex(random_bytes(16));'

Never commit this value to your repository. Use the same value on all your
application servers and keep it between deployments, because changing it
invalidates all signed URIs and "remember me" cookies.

If you use :doc:`encrypted secrets </configuration/secrets>`, the production
decryption key must also be available on the server, either as a file or in the
``SYMFONY_DECRYPTION_SECRET`` environment variable. See
:ref:`Deploy Secrets to Production <secrets-deploy-to-production>` for details.

.. tip::

    You might not want your application to process the ``.env.*`` files on
    every request. You can generate an optimized ``.env.local.php`` which
    overrides all other configuration files:

    .. code-block:: terminal

        $ composer dump-env prod

    The generated file will contain all the configuration stored in ``.env``. If you
    want to rely only on environment variables, generate one without any values using:

    .. code-block:: terminal

        $ composer dump-env prod --empty

    If you don't have Composer installed on the production server, use instead
    :ref:`the dotenv:dump Symfony command <configuration-env-var-in-prod>`.

C) Install/Update your Vendors
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Your vendors can be updated before transferring your source code (i.e.
update the ``vendor/`` directory, then transfer that with your source
code) or afterwards on the server. Either way, update your vendors
as you normally do:

.. code-block:: terminal

    $ composer install --no-dev --optimize-autoloader

.. tip::

    The ``--optimize-autoloader`` flag improves Composer's autoloader performance
    significantly by building a "class map". The ``--no-dev`` flag ensures that
    development packages are not installed in the production environment.
    For other ways to make your application faster in production, see the
    :doc:`Performance </performance>` article.

.. warning::

    If you get a "class not found" error during this step, you may need to
    run ``export APP_ENV=prod`` (or ``export SYMFONY_ENV=prod`` if you're not
    using :ref:`Symfony Flex <symfony-flex>`) before running this command so
    that the ``post-install-cmd`` scripts run in the ``prod`` environment.

D) Clear your Symfony Cache
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Make sure you clear and warm up your Symfony cache:

.. code-block:: terminal

    $ APP_ENV=prod APP_DEBUG=0 php bin/console cache:clear

.. tip::

    To generate the same compiled container each time you build the same source
    code, see
    :ref:`reproducible builds <configuration-kernel-container-build-time>`.

E) Compile your Assets
~~~~~~~~~~~~~~~~~~~~~~

If you use AssetMapper, download the third-party packages of your importmap
(the ``assets/vendor/`` directory is not committed to the repository because
the Flex recipe adds it to ``.gitignore``) and then compile your assets:

.. code-block:: terminal

    $ APP_ENV=prod APP_DEBUG=0 php bin/console importmap:install
    $ APP_ENV=prod APP_DEBUG=0 php bin/console asset-map:compile

See :ref:`Compiling Assets <asset-mapper-deployment>` for more details.

If you use Webpack Encore, read
:ref:`how to deploy your Encore assets <how-do-i-deploy-my-encore-assets>`.

F) Other Things!
~~~~~~~~~~~~~~~~

There may be lots of other things that you need to do, depending on your
setup:

* Running any :ref:`database migrations <doctrine-creating-the-database-tables-schema>`
* Clearing your APCu cache
* Adding/editing CRON jobs
* Restarting your workers
* Pushing assets to a CDN
* :ref:`Dumping error pages as static HTML files <dumping-error-pages-as-static-html-files>`
* On a shared hosting platform using the
  :doc:`Apache web server </setup/web_server_configuration>`, you may need to
  install the `symfony/apache-pack`_ package
* etc.

Application Lifecycle: Continuous Integration, QA, etc.
-------------------------------------------------------

While this article covers the technical details of deploying, the full lifecycle
of taking code from development up to production may have more steps:
deploying to staging, QA (Quality Assurance), running tests, etc.

The use of staging, testing, QA, continuous integration, database migrations
and the capability to roll back in case of failure are all strongly advised. There
are simple and more complex tools and you can make the deployment as simple
(or complex) as your environment requires.

Remember that deploying your application also involves updating any dependency
(typically via Composer), migrating your database, clearing your cache and
other potential things like pushing assets to a CDN (see `Common Deployment Tasks`_).

Troubleshooting
---------------

Deployments not Using the ``composer.json`` File
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The :ref:`project root directory <configuration-kernel-project-directory>`
(whose value is used via the ``kernel.project_dir`` parameter and the
:method:`Symfony\\Component\\HttpKernel\\Kernel::getProjectDir` method) is
calculated automatically by Symfony as the directory where the main
``composer.json`` file is stored.

In deployments not using the ``composer.json`` file, you'll need to override the
:method:`Symfony\\Component\\HttpKernel\\Kernel::getProjectDir` method
:ref:`as explained in this section <configuration-kernel-project-directory>`.

Learn More
----------

.. toctree::
    :maxdepth: 1

    deployment/proxies

.. _`Memcached`: https://memcached.org/
.. _`Redis`: https://redis.io/
.. _`Deployer`: https://deployer.org/
.. _`Git Tagging`: https://git-scm.com/book/en/v2/Git-Basics-Tagging
.. _`Upsun`: https://symfony.com/cloud
.. _`Symfony CLI`: https://symfony.com/download
.. _`symfony/apache-pack`: https://packagist.org/packages/symfony/apache-pack
.. _`FrankenPHP embedding guide`: https://frankenphp.dev/docs/embed/
.. _`ModernPHP`: https://github.com/andreybolonin/modernphp
.. _`Symfony Demo`: https://github.com/symfony/demo
