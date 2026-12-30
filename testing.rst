Testing
=======

Whenever you write a new line of code, you also potentially add new bugs.
To build better and more reliable applications, you should test your code
using both functional and unit tests.

Symfony integrates with an independent library called `PHPUnit`_ to give you a
rich testing framework. This article covers the PHPUnit basics you'll need to
write Symfony tests. To learn everything about PHPUnit and its features, read
the `official PHPUnit documentation`_.

Types of Tests
--------------

There are many types of automated tests and precise definitions often
differ from project to project. In Symfony, the following definitions are
used. If you have learned something different, that is not necessarily
wrong, only different from what the Symfony documentation is using.

`Unit Tests`_
    These tests ensure that *individual* units of source code (e.g. a single
    class) behave as intended.

`Integration Tests`_
    These tests test a combination of classes and commonly interact with
    Symfony's service container. These tests do not yet cover the fully
    working application; those are called *Application tests*.

`Application Tests`_
    Application tests (also known as functional tests) test the behavior of a
    complete application. They make HTTP requests (both real and simulated ones)
    and test that the response is as expected.

.. _testing-installation:
.. _the-phpunit-testing-framework:

Installation
------------

Before creating your first test, install ``symfony/test-pack``, which installs
some other packages needed for testing (such as ``phpunit/phpunit``):

.. code-block:: terminal

    $ composer require --dev symfony/test-pack

After the library is installed, try running PHPUnit:

.. code-block:: terminal

    $ php bin/phpunit

This command automatically runs your application tests. Each test is a
PHP class ending with "Test" (e.g. ``BlogControllerTest``) that lives in
the ``tests/`` directory of your application.

PHPUnit is configured by the ``phpunit.dist.xml`` file in the root of your
application (in PHPUnit versions older than 10, the file is named ``phpunit.xml.dist``).
The default configuration provided by Symfony Flex will be enough in most cases.
Read the `PHPUnit documentation`_ to discover all possible configuration options
(e.g. to enable code coverage or to split your test into multiple "test suites").

.. note::

    :ref:`Symfony Flex <symfony-flex>` automatically creates
    ``phpunit.dist.xml`` and ``tests/bootstrap.php``. If these files are
    missing, you can try running the recipe again using
    ``composer recipes:install phpunit/phpunit --force -v``.

Unit Tests
----------

A `unit test`_ ensures that individual units of source code (e.g. a single
class or some specific method in some class) meet their design and behave
as intended. Writing unit tests in a Symfony application is no different
from writing standard PHPUnit unit tests. You can learn about it in the
PHPUnit documentation: `Writing Tests for PHPUnit`_.

By convention, the ``tests/`` directory should replicate the directory
of your application for unit tests. So, if you're testing a class in the
``src/Form/`` directory, put the test in the ``tests/Form/`` directory.
Autoloading is automatically enabled via the ``vendor/autoload.php`` file
(as configured by default in the ``phpunit.dist.xml`` file).

You can run tests using the ``bin/phpunit`` command:

.. code-block:: terminal

    # run all tests of the application
    $ php bin/phpunit

    # run all tests in the Form/ directory
    $ php bin/phpunit tests/Form

    # run tests for the UserType class
    $ php bin/phpunit tests/Form/UserTypeTest.php

.. tip::

    In large test suites, it can make sense to create subdirectories for
    each type of test (``tests/Unit/``, ``tests/Integration/``,
    ``tests/Application/``, etc.).

.. _integration-tests:

Integration Tests
-----------------

An integration test will test a larger part of your application compared to
a unit test (e.g. a combination of services). Integration tests might want
to use the Symfony Kernel to fetch a service from the dependency injection
container.

Symfony provides a :class:`Symfony\\Bundle\\FrameworkBundle\\Test\\KernelTestCase`
class to help you create and boot the kernel in your tests using
``bootKernel()``::

    // tests/Service/NewsletterGeneratorTest.php
    namespace App\Tests\Service;

    use Symfony\Bundle\FrameworkBundle\Test\KernelTestCase;

    class NewsletterGeneratorTest extends KernelTestCase
    {
        public function testSomething(): void
        {
            self::bootKernel();

            // ...
        }
    }

The ``KernelTestCase`` also makes sure your kernel is rebooted for each
test. This ensures that each test runs independently from the others.

To run your application tests, the ``KernelTestCase`` class needs to
find the application kernel to initialize. The kernel class is
usually defined in the ``KERNEL_CLASS`` environment variable
(included in the default ``.env.test`` file provided by Symfony Flex):

.. code-block:: env

    # .env.test
    KERNEL_CLASS=App\Kernel

.. note::

    If your use case is more complex, you can also override the
    ``getKernelClass()`` or ``createKernel()`` methods of your functional
    test, which take precedence over the ``KERNEL_CLASS`` env var.

Set Up Your Test Environment
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The tests create a kernel that runs in the ``test``
:ref:`environment <configuration-environments>`. This allows you to have
special settings for your tests inside ``config/packages/test/`` or
using the ``when@test`` key.

If you have Symfony Flex installed, some packages already installed some
useful test configuration. For example, by default, the Twig bundle is
configured to be especially strict to catch errors before deploying your
code to production:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/twig.yaml
        when@test:
            twig:
                strict_variables: true

    .. code-block:: php

        // config/packages/twig.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'when@test' => [
                'twig' => [
                    'strict_variables' => true,
                ],
            ],
        ]);

You can also use a different environment entirely, or override the default
debug mode (``true``) by passing each as options to the ``bootKernel()``
method::

    self::bootKernel([
        'environment' => 'my_test_env',
        'debug'       => false,
    ]);

.. tip::

    It is recommended to run your tests with ``debug`` set to ``false`` on
    your CI server, as it significantly improves test performance. This
    disables clearing the cache. If your tests don't run in a clean
    environment each time, you have to manually clear it using, for instance,
    this code in ``tests/bootstrap.php``::

        // ...

        // ensure a fresh cache when debug mode is disabled
        new \Symfony\Component\Filesystem\Filesystem()->remove(__DIR__.'/../var/cache/test');

.. _testing-bootstrap:

Customizing the Bootstrap Process
.................................

Sometimes you need to do additional work before running your tests (e.g.
clearing the cache after adding a new translation resource or creating the
test database). When you :ref:`install the testing packages <testing-installation>`
using Symfony Flex, it creates a ``tests/bootstrap.php`` file that PHPUnit
runs before your tests. Add your custom logic to this file:

.. code-block:: diff

      // tests/bootstrap.php
      use Symfony\Component\Dotenv\Dotenv;

      require dirname(__DIR__).'/vendor/autoload.php';

      if (method_exists(Dotenv::class, 'bootEnv')) {
          new Dotenv()->bootEnv(dirname(__DIR__).'/.env');
      }

    + // executes the "php bin/console cache:clear" command
    + passthru(sprintf(
    +     'php "%s/../bin/console" cache:clear --env=%s --no-warmup',
    +     __DIR__,
    +     $_SERVER['APP_ENV']
    + ));

.. note::

    If you don't use Symfony Flex, make sure this file is configured as
    the bootstrap file in your ``phpunit.dist.xml`` file:

    .. code-block:: xml

        <!-- phpunit.dist.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <phpunit
            bootstrap="tests/bootstrap.php"
        >
            <!-- ... -->
        </phpunit>

Now, when running ``vendor/bin/phpunit``, the bootstrap file clears the cache
before running all tests.

Customizing Environment Variables
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you need to customize some environment variables for your tests (e.g. the
``DATABASE_URL`` used by Doctrine), you can do that by overriding anything you
need in your ``.env.test`` file:

.. code-block:: env

    # .env.test

    # ...
    DATABASE_URL="mysql://db_user:db_password@127.0.0.1:3306/db_name_test?serverVersion=8.0.37"

In the test environment, these env files are read (if vars are duplicated
in them, files lower in the list override previous items):

#. ``.env``: containing env vars with application defaults;
#. ``.env.test``: overriding/setting specific test values or vars;
#. ``.env.test.local``: overriding settings specific for this machine.

.. warning::

    The ``.env.local`` file is **not** used in the test environment, to
    make each test set-up as consistent as possible.

.. _testing-retrieving-services:

Retrieving Services in the Test
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

In your integration tests, you often need to fetch the service from the
service container to call a specific method. After booting the kernel,
the container is returned by ``static::getContainer()``::

    // tests/Service/NewsletterGeneratorTest.php
    namespace App\Tests\Service;

    use App\Service\NewsletterGenerator;
    use Symfony\Bundle\FrameworkBundle\Test\KernelTestCase;

    class NewsletterGeneratorTest extends KernelTestCase
    {
        public function testSomething(): void
        {
            // (1) boot the Symfony kernel
            self::bootKernel();

            // (2) use static::getContainer() to access the service container
            $container = static::getContainer();

            // (3) run some service & test the result
            $newsletterGenerator = $container->get(NewsletterGenerator::class);
            $newsletter = $newsletterGenerator->generateMonthlyNews(/* ... */);

            $this->assertEquals('...', $newsletter->getContent());
        }
    }

The container from ``static::getContainer()`` is actually a special test container.
It gives you access to both the public services and the non-removed
:ref:`private services <container-public>`.

.. note::

    If you need to test private services that have been removed (those that
    are not used by any other service), you need to declare those private
    services as public in the ``config/services_test.yaml`` file.

Mocking Dependencies
--------------------

Sometimes it can be useful to mock a dependency of a tested service.
From the example in the previous section, let's assume the
``NewsletterGenerator`` has a dependency on a private alias
``NewsRepositoryInterface`` pointing to a private ``NewsRepository`` service
and you'd like to use a mocked ``NewsRepositoryInterface`` instead of the
concrete one::

    // ...
    use App\Contracts\Repository\NewsRepositoryInterface;

    class NewsletterGeneratorTest extends KernelTestCase
    {
        public function testSomething(): void
        {
            // ... same bootstrap as the section above

            $newsRepository = $this->createMock(NewsRepositoryInterface::class);
            $newsRepository->expects(self::once())
                ->method('findNewsFromLastMonth')
                ->willReturn([
                    new News('some news'),
                    new News('some other news'),
                ])
            ;

            $container->set(NewsRepositoryInterface::class, $newsRepository);

            // the mocked repository will be injected
            $newsletterGenerator = $container->get(NewsletterGenerator::class);

            // ...
        }
    }

No further configuration is required, as the test service container is a special one
that allows you to interact with private services and aliases.

.. warning::

    :ref:`Application tests <functional-tests>` reboot the kernel before every
    request except the first one, so the services set this way are only used
    in the first request. Use the ``configure_container`` option of
    ``createClient()`` to set them again after each reboot, as explained in
    :ref:`Multiple Requests in One Test <testing-multiple-requests-in-one-test>`.

To freeze or change the current time in your tests, use the
:ref:`ClockSensitiveTrait <clock_writing-tests>`.

Mocking Non-Shared Services
~~~~~~~~~~~~~~~~~~~~~~~~~~~

:ref:`Non-shared services <services-shared>` are instantiated every time
they are retrieved from the container. For this reason, in tests you must mock
them using a ``Closure`` that acts as a factory, rather than a concrete instance::

    self::bootKernel();
    $container = static::getContainer();

    $container->set(Mailer::class, function (): Mailer {
        $mailer = $this->createMock(Mailer::class);
        $mailer->method('send')->willReturn(true);

        return $mailer;
    });

    $newsletterGenerator = $container->get(NewsletterGenerator::class);

In this example, each time the container resolves ``Mailer``, the closure is
called and a new mock instance is returned.

.. versionadded:: 8.1

    Support for mocking non-shared services was introduced in Symfony 8.1.

.. _testing-databases:

Configuring a Database for Tests
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Tests that interact with the database should use their own separate
database to not change the databases used in the other
:ref:`configuration environments <configuration-environments>`.

To do that, edit or create the ``.env.test.local`` file at the root
directory of your project and define the new value for the ``DATABASE_URL``
env var:

.. code-block:: env

    # .env.test.local
    DATABASE_URL="mysql://USERNAME:PASSWORD@127.0.0.1:3306/DB_NAME?serverVersion=8.0.37"

This assumes that each developer/machine uses a different database for the
tests. If the test set-up is the same on each machine, use the ``.env.test``
file instead and commit it to the shared repository. Learn more about
:ref:`using multiple .env files in Symfony applications <configuration-multiple-env-files>`.

After that, you can create the test database and all tables using:

.. code-block:: terminal

    # create the test database
    $ php bin/console --env=test doctrine:database:create

    # create the tables/columns in the test database
    $ php bin/console --env=test doctrine:schema:create

.. tip::

    You can run these commands to create the database during the
    :ref:`test bootstrap process <testing-bootstrap>`.

.. tip::

    A common practice is to append the ``_test`` suffix to the original
    database names in tests. If the database name in production is called
    ``project_acme``, the name of the testing database could be
    ``project_acme_test``.

Resetting the Database Automatically Before each Test
.....................................................

Tests should be independent from each other to avoid side effects. For
example, if some test modifies the database (by adding or removing an
entity) it could change the results of other tests.

The `DAMADoctrineTestBundle`_ uses Doctrine transactions to let each test
interact with an unmodified database. Install it using:

.. code-block:: terminal

    $ composer require --dev dama/doctrine-test-bundle

Now, enable it as a PHPUnit extension:

.. code-block:: xml

    <!-- phpunit.dist.xml -->
    <phpunit>
        <!-- ... -->

        <extensions>
            <!-- use this with PHPUnit 10 or newer -->
            <bootstrap class="DAMA\DoctrineTestBundle\PHPUnit\PHPUnitExtension"/>
            <!-- use this with legacy PHPUnit versions older than 10 -->
            <extension class="DAMA\DoctrineTestBundle\PHPUnit\PHPUnitExtension"/>
        </extensions>
    </phpunit>

Now each test starts with an unmodified database. Internally, this bundle
begins a database transaction before every test and rolls it back automatically
after the test finishes to undo all changes. Read more in the documentation of
the `DAMADoctrineTestBundle`_.

.. _doctrine-fixtures:

Load Test Data Fixtures
.......................

Instead of using the real data from the production database, it's common to
use fake or test data in the test database. This is usually called
*"fixtures data"* and Doctrine provides a library to create and load them.
Install it with:

.. code-block:: terminal

    $ composer require --dev doctrine/doctrine-fixtures-bundle

Then, use the ``make:fixtures`` command of the `SymfonyMakerBundle`_ to
generate an empty fixture class:

.. code-block:: terminal

    $ php bin/console make:fixtures

    The class name of the fixtures to create (e.g. AppFixtures):
    > ProductFixture

Then you modify and use this class to load new entities into the database. For
instance, to load ``Product`` objects into Doctrine, use::

    // src/DataFixtures/ProductFixture.php
    namespace App\DataFixtures;

    use App\Entity\Product;
    use Doctrine\Bundle\FixturesBundle\Fixture;
    use Doctrine\Persistence\ObjectManager;

    class ProductFixture extends Fixture
    {
        public function load(ObjectManager $manager): void
        {
            $product = new Product();
            $product->setName('Priceless widget');
            $product->setPrice(14.50);
            $product->setDescription('Ok, I guess it *does* have a price');
            $manager->persist($product);

            // add more products

            $manager->flush();
        }
    }

Empty the database and reload *all* the fixture classes with:

.. code-block:: terminal

    $ php bin/console --env=test doctrine:fixtures:load

For more information, read the `DoctrineFixturesBundle documentation`_.

.. _testing-doctrine-repositories:

Testing Doctrine Repositories
.............................

Don't test Doctrine repositories in unit tests with mocks. Repositories run
database queries, so test them against a real database in
:ref:`integration tests <integration-tests>`. To do so, get the entity manager
from the service container as follows (this example assumes that the database
contains the :ref:`fixtures <doctrine-fixtures>` used by the test)::

    // tests/Repository/ProductRepositoryTest.php
    namespace App\Tests\Repository;

    use App\Entity\Product;
    use Doctrine\ORM\EntityManagerInterface;
    use Symfony\Bundle\FrameworkBundle\Test\KernelTestCase;

    class ProductRepositoryTest extends KernelTestCase
    {
        private ?EntityManagerInterface $entityManager;

        protected function setUp(): void
        {
            self::bootKernel();

            $this->entityManager = static::getContainer()
                ->get('doctrine')
                ->getManager();
        }

        public function testSearchByName(): void
        {
            $product = $this->entityManager
                ->getRepository(Product::class)
                ->findOneBy(['name' => 'Priceless widget'])
            ;

            $this->assertSame(14.50, $product->getPrice());
        }

        protected function tearDown(): void
        {
            parent::tearDown();

            // doing this is recommended to avoid memory leaks
            $this->entityManager->close();
            $this->entityManager = null;
        }
    }

.. _functional-tests:

Application Tests
-----------------

Application tests check the integration of all the different layers of the
application (from the routing to the views). They are no different from
unit tests or integration tests as far as PHPUnit is concerned, but they
have a very specific workflow:

#. :ref:`Make a request <testing-applications-arrange>`;
#. :ref:`Interact with the page <testing-applications-act>` (e.g. click on a link or submit a form);
#. :ref:`Test the response <testing-application-assertions>`;
#. Repeat these steps as needed.

.. note::

    The tools used in this section can be installed via the ``symfony/test-pack``;
    use ``composer require symfony/test-pack`` if you haven't done so already.

Write Your First Application Test
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Application tests are PHP files that typically live in the ``tests/Controller/``
directory of your application. They often extend
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestCase`. This class
adds special logic on top of the ``KernelTestCase``. You can read more
about that in the above :ref:`section on integration tests <integration-tests>`.

If you want to test the pages handled by your
``PostController`` class, start by creating a new ``PostControllerTest``
using the ``make:test`` command of the `SymfonyMakerBundle`_:

.. code-block:: terminal

    $ php bin/console make:test

     Which test type would you like?:
     > WebTestCase

     The name of the test class (e.g. BlogPostTest):
     > Controller\PostControllerTest

This creates the following test class::

    // tests/Controller/PostControllerTest.php
    namespace App\Tests\Controller;

    use Symfony\Bundle\FrameworkBundle\Test\WebTestCase;

    class PostControllerTest extends WebTestCase
    {
        public function testSomething(): void
        {
            // This calls KernelTestCase::bootKernel(), and creates a
            // "client" that is acting as the browser
            $client = static::createClient();

            // Request a specific page
            $crawler = $client->request('GET', '/');

            // Validate a successful response and some content
            $this->assertResponseIsSuccessful();
            $this->assertSelectorTextContains('h1', 'Hello World');
        }
    }

In the above example, the test validates that the HTTP response was successful
and the request body contains a ``<h1>`` tag with ``"Hello World"``.

The ``request()`` method also returns a crawler, which you can use to
create more complex assertions in your tests (e.g. to count the number of page
elements that match a given CSS selector)::

    $crawler = $client->request('GET', '/post/hello-world');
    $this->assertCount(4, $crawler->filter('.comment'));

You can learn more about the crawler in :doc:`/testing/dom_crawler`.

.. _testing-applications-arrange:

Making Requests
~~~~~~~~~~~~~~~

The test client simulates an HTTP client like a browser and makes requests
into your Symfony application::

    $crawler = $client->request('GET', '/post/hello-world');

The :method:`request() <Symfony\\Component\\BrowserKit\\AbstractBrowser::request>` method takes the HTTP method and a URL as arguments and
returns a ``Crawler`` instance.

.. tip::

    Hardcoding the request URLs is a best practice for application tests.
    If the test generates URLs using the Symfony router, it won't detect
    any change made to the application URLs which may impact the end users.

The full signature of the ``request()`` method is::

    public function request(
        string $method,
        string $uri,
        array $parameters = [],
        array $files = [],
        array $server = [],
        ?string $content = null,
        bool $changeHistory = true
    ): Crawler

This allows you to create all types of requests you can think of:

.. tip::

    The test client is available as the ``test.client`` service in the
    container in the ``test`` environment (or wherever the
    :ref:`framework.test <reference-framework-test>` option is enabled).
    This means you can override the service entirely if you need to.

.. _testing-multiple-requests-in-one-test:

Multiple Requests in One Test
.............................

After making a request, the next requests will make the client reboot the kernel.
This recreates the container from scratch to ensure that requests are isolated
and use new service objects each time. This behavior can have some unexpected
consequences: for example, the security token will be cleared, Doctrine entities
will be detached, etc.

First, you can call the client's :method:`Symfony\\Bundle\\FrameworkBundle\\KernelBrowser::disableReboot`
method to reset the kernel instead of rebooting it. In practice, Symfony
will call the ``reset()`` method of every service tagged with ``kernel.reset``.
However, this will **also** clear the security token, detach Doctrine entities, etc.

In order to solve this issue, create a :doc:`compiler pass </service_container/compiler_passes>`
to remove the ``kernel.reset`` tag from some services in your test environment::

    // src/Kernel.php
    namespace App;

    use Symfony\Bundle\FrameworkBundle\Kernel\MicroKernelTrait;
    use Symfony\Component\DependencyInjection\Compiler\CompilerPassInterface;
    use Symfony\Component\DependencyInjection\ContainerBuilder;
    use Symfony\Component\HttpKernel\Kernel as BaseKernel;

    class Kernel extends BaseKernel implements CompilerPassInterface
    {
        use MicroKernelTrait;

        // ...

        public function process(ContainerBuilder $container): void
        {
            if ('test' === $this->environment) {
                // prevents the security token from being cleared
                $container->getDefinition('security.token_storage')->clearTag('kernel.reset');

                // prevents Doctrine entities from being detached
                $container->getDefinition('doctrine')->clearTag('kernel.reset');

                // ...
            }
        }
    }

Symfony shuts down the kernel when the client reboots it and at the end of each
test. If your services open files or network connections, read
:ref:`service-container-releasing-resources-on-shutdown` to learn how to close
them at that moment.

The reboot also discards the services that you replaced in the test container
with ``$container->set()``. This happens without any error or warning: the
first request uses your replacement and the next ones use the original service
again. This also applies to the requests made by client methods such as
``clickLink()``, ``submitForm()`` and ``followRedirect()``.

To keep the replaced services, pass a closure in the ``configure_container``
option of ``createClient()``. The client calls it right away and again after
each reboot, until the end of the test::

    use Psr\Clock\ClockInterface;
    use Symfony\Component\Clock\MockClock;
    use Symfony\Component\DependencyInjection\ContainerInterface;

    $clock = new MockClock('2024-03-01');
    $setMockClock = function (ContainerInterface $container) use ($clock): void {
        $container->set(ClockInterface::class, $clock);
    };

    $client = static::createClient(['configure_container' => $setMockClock]);

    $client->request('GET', '/invoices/2024-0001');
    $this->assertSelectorTextContains('#status', 'Pending');

    // the closure sets the same $clock object after every reboot, so the
    // changes made to that object apply to the next requests
    $clock->modify('+2 months');

    $client->clickLink('Refresh');
    $this->assertSelectorTextContains('#status', 'Overdue');

.. versionadded:: 8.2

    The ``configure_container`` option was introduced in Symfony 8.2.

.. _testing-multiple-clients:

Testing the Interaction of Several Clients
..........................................

If you need to simulate an interaction between different clients (think of a
chat for instance), create several clients::

    // ...
    use Symfony\Component\HttpFoundation\Response;

    $harry = static::createClient();

    // before creating another client, shut down the current kernel first;
    // this does NOT invalidate the $harry client, which can still be used
    // after this call
    self::ensureKernelShutdown();

    $sally = static::createClient();

    // optional: run the requests of each client in a separate PHP process
    // (this is only needed when your code has some global state; see below)
    $harry->insulate();
    $sally->insulate();

    $harry->request('POST', '/say/sally/Hello');
    $sally->request('GET', '/messages');

    $this->assertSame(
        Response::HTTP_CREATED,
        $harry->getResponse()->getStatusCode()
    );
    $this->assertMatchesRegularExpression(
        '/Hello/',
        $sally->getResponse()->getContent()
    );

Each call to ``createClient()`` boots a kernel and stores it as the current
kernel for the test case. Creating another client while a kernel is still
running triggers a ``LogicException``. Call ``self::ensureKernelShutdown()``
before creating the next client.

Shutting down the kernel does not make previously created clients unusable.
Existing clients (like ``$harry`` in the above example) can still perform
requests after the call, but the next ``createClient()`` call will boot a
fresh kernel instance.

The assertions provided by ``WebTestCase``, such as
``assertResponseIsSuccessful()`` or ``assertEmailCount()``, always check the
last client created and its kernel (``$sally`` in the above example). To check
other clients, use their own methods, like ``$harry->getResponse()``.

Using several clients works except when your code maintains a global state or
if it depends on a third-party library that has some kind of global state. In
such a case, insulate your clients by calling their ``insulate()`` method, as
shown in the above example. Insulated clients transparently run their requests
in a dedicated and clean PHP process, so they avoid any side effects.

.. tip::

    As an insulated client is slower, you can keep one client in the main
    process, and insulate the other ones.

.. warning::

    Insulating tests requires some serializing and unserializing operations. If
    your test includes data that can't be serialized, such as file streams when
    using the ``UploadedFile`` class, you'll see an exception about
    *"serialization is not allowed"*. This is a technical limitation of PHP, so
    the only solution is to disable insulation for those tests.

Browsing the Site
.................

The Client supports many operations that can be done in a real browser::

    $client->back();
    $client->forward();
    $client->reload();

    // clears all cookies and the history
    $client->restart();

.. note::

    The ``back()`` and ``forward()`` methods skip the redirects that may have
    occurred when requesting a URL, as normal browsers do.

Redirecting
...........

When a request returns a redirect response, the client does not follow
it automatically. You can examine the response and force a redirection
afterwards with the ``followRedirect()`` method::

    $crawler = $client->followRedirect();

If you want the client to automatically follow all redirects, you can
force them by calling the ``followRedirects()`` method before performing the request::

    $client->followRedirects();

If you pass ``false`` to the ``followRedirects()`` method, the redirects
will no longer be followed::

    $client->followRedirects(false);

.. _testing_logging_in_users:

Logging in Users (Authentication)
.................................

When you want to add application tests for protected pages, you have to
first "log in" as a user. Reproducing the actual steps - such as
submitting a login form - makes a test very slow. For this reason, Symfony
provides a ``loginUser()`` method to simulate logging in during your
functional tests.

Instead of logging in with real users, it's recommended to create a user
only for tests. You can do that with `Doctrine data fixtures`_ to load the
testing users only in the test database.

After loading users in your database, use your user repository to fetch
this user and use
:method:`$client->loginUser() <Symfony\\Bundle\\FrameworkBundle\\KernelBrowser::loginUser>`
to simulate a login request::

    // tests/Controller/ProfileControllerTest.php
    namespace App\Tests\Controller;

    use App\Repository\UserRepository;
    use Symfony\Bundle\FrameworkBundle\Test\WebTestCase;

    class ProfileControllerTest extends WebTestCase
    {
        // ...

        public function testVisitingWhileLoggedIn(): void
        {
            $client = static::createClient();
            $userRepository = static::getContainer()->get(UserRepository::class);

            // retrieve the test user
            $testUser = $userRepository->findOneByEmail('john.doe@example.com');

            // simulate $testUser being logged in
            $client->loginUser($testUser);

            // test e.g. the profile page
            $client->request('GET', '/profile');
            $this->assertResponseIsSuccessful();
            $this->assertSelectorTextContains('h1', 'Hello John!');
        }
    }

You can pass any
:class:`Symfony\\Component\\Security\\Core\\User\\UserInterface` instance to
``loginUser()``. This method creates a special
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\TestBrowserToken` object and
stores it in the session of the test client. If you need to define custom
attributes in this token, you can use the ``tokenAttributes`` argument of the
:method:`Symfony\\Bundle\\FrameworkBundle\\KernelBrowser::loginUser` method.

You can also use an :ref:`in-memory user <security-memory-user-provider>` in your tests
by instantiating :class:`Symfony\\Component\\Security\\Core\\User\\InMemoryUser` directly::

    // tests/Controller/ProfileControllerTest.php
    use Symfony\Component\Security\Core\User\InMemoryUser;

    $client = static::createClient();
    $testUser = new InMemoryUser('admin', 'password', ['ROLE_ADMIN']);
    $client->loginUser($testUser);

Before doing this, you must define the in-memory user in your test environment
configuration to ensure it exists and can be authenticated:

.. code-block:: yaml

    # config/packages/security.yaml
    when@test:
        security:
            providers:
                users_in_memory:
                    memory:
                        users:
                            admin: { password: password, roles: ROLE_ADMIN }

To set a specific firewall (``main`` is set by default)::

    $client->loginUser($testUser, 'my_firewall');

.. _testing_login_user_stateless_access_token:

Logging in Users on Stateless Firewalls
"""""""""""""""""""""""""""""""""""""""

Stateless firewalls don't read the session, so by design ``loginUser()``
doesn't work with them. Instead, add the appropriate token or header in each
``request()`` call.

Stateless firewalls that use the
:doc:`access_token authenticator </security/access_token>` are the only
exception. On those firewalls, the test client also sends the token created by ``loginUser()``
with each request, so you can test your API without faking the identity
provider or signing tokens by hand. This works with any token handler::

    // tests/Controller/Api/ProposalControllerTest.php
    use Symfony\Component\Security\Core\User\InMemoryUser;
    use Symfony\Component\Security\Http\Authenticator\AccessTokenAuthenticator;

    $client = static::createClient();
    $testUser = new InMemoryUser('admin', 'password', ['ROLE_ADMIN']);
    // the second argument is the name of the stateless firewall and the third
    // one defines the token attributes (e.g. the granted OAuth 2.0 scopes)
    $client->loginUser($testUser, 'api', [
        AccessTokenAuthenticator::SCOPE_ATTRIBUTE => ['proposals:read'],
    ]);

    $client->request('GET', '/api/proposals');

Symfony loads the user from the user provider of the firewall, as it does for
a real access token, so the user must exist in that provider. If a request
includes its own access token, Symfony uses that token instead of the one
created by ``loginUser()``.

.. versionadded:: 8.2

    Support for stateless ``access_token`` firewalls in ``loginUser()`` was
    introduced in Symfony 8.2.

.. _testing_setup_the_session:
.. _setup-the-session:

Set Up the Session
..................

The client provides a ``getSession()`` method, which allows you to set up the
session before performing the request::

    // tests/Controller/FormControllerTest.php
    use Symfony\Bundle\FrameworkBundle\Test\WebTestCase;

    class FormControllerTest extends WebTestCase
    {
        public function testSetupCsrfTokenBeforeFormSubmit(): void
        {
            $client = self::createClient();

            $session = $client->getSession();
            $session->set('_csrf/form', 'fhr8d5sha3a69tpv24s5');
            $session->save();

            $client->request('POST', '/form', ['form' => ['_token' => 'fhr8d5sha3a69tpv24s5']]);
        }
    }

Making AJAX Requests
....................

The client provides an
:method:`Symfony\\Component\\BrowserKit\\AbstractBrowser::xmlHttpRequest`
method, which has the same arguments as the ``request()`` method and is
a shortcut to make AJAX requests::

    // the required HTTP_X_REQUESTED_WITH header is added automatically
    $client->xmlHttpRequest('POST', '/submit', ['name' => 'Fabien']);

.. _sending-custom-headers:

Sending Custom HTTP Headers
...........................

If your application behaves according to some HTTP headers, pass them as the
second argument of ``createClient()``::

    $client = static::createClient([], [
        'HTTP_HOST'       => 'en.example.com',
        'HTTP_USER_AGENT' => 'MySuperBrowser/1.0',
    ]);

You can also override HTTP headers on a per-request basis::

    $client->request('GET', '/', [], [], [
        'HTTP_HOST'       => 'en.example.com',
        'HTTP_USER_AGENT' => 'MySuperBrowser/1.0',
    ]);

.. warning::

    The names of your custom headers must follow the syntax defined in
    `section 4.1.18 of RFC 3875`_: replace ``-`` with ``_``, transform it into
    uppercase and prefix the result with ``HTTP_``. For example, if your
    header name is ``X-Session-Token``, pass ``HTTP_X_SESSION_TOKEN``.

Like browsers, the client sends cookies set without a ``Domain`` attribute
only to the host that set them. If you change the host between requests (e.g.
from ``example.com`` to ``admin.example.com``), the client doesn't send those
cookies. For example, the session cookie isn't sent, so the user is no longer
logged in. To share the session between subdomains, set the
:ref:`cookie_domain <reference-framework-session-cookie-domain>` session
option (e.g. to ``.example.com``).

.. versionadded:: 8.2

    Sending cookies without a ``Domain`` attribute only to the host that set
    them was introduced in Symfony 8.2.

Reporting Exceptions
....................

Debugging exceptions in application tests may be difficult because by default
they are caught and you need to look at the logs to see which exception was
thrown. Disabling catching of exceptions in the test client allows the exception
to be reported by PHPUnit::

    $client->catchExceptions(false);

Accessing Internal Objects
..........................

If you use the client to test your application, you might want to access the
client's internal objects::

    $history = $client->getHistory();
    $cookieJar = $client->getCookieJar();

You can also get the objects related to the latest request::

    // the HttpKernel request instance
    $request = $client->getRequest();

    // the BrowserKit request instance
    $request = $client->getInternalRequest();

    // the HttpKernel response instance
    $response = $client->getResponse();

    // the BrowserKit response instance
    $response = $client->getInternalResponse();

    // the Crawler instance
    $crawler = $client->getCrawler();

.. _testing-profiler-data:
.. _speeding-up-tests-by-not-collecting-profiler-data:

Accessing the Profiler Data
...........................

On each request, you can enable :doc:`the Symfony Profiler </profiler>` to
collect data about the internal handling of that request. For example, use it
to verify that a given page runs fewer than a certain number of database
queries or to check the time spent in the framework.

Collecting profiler data can slow down your tests significantly. For this
reason, Symfony keeps the profiler enabled but **disables data collection** by
default in the test environment:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/web_profiler.yaml
        when@test:
            framework:
                profiler: { enabled: true, collect: false }

    .. code-block:: php

        // config/packages/web_profiler.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'when@test' => [
                'framework' => [
                    'profiler' => [
                        'enabled' => true,
                        'collect' => false,
                    ],
                ],
            ],
        ]);

Setting ``collect`` to ``true`` enables profiler data collection for all tests.
If you only need profiler data in a few tests, keep collection disabled and
call ``$client->enableProfiler()`` in those tests. This method doesn't enable
the profiler itself (which must be enabled
:ref:`via configuration <reference-profiler-enabled>`); it only enables data
collection for the next request of the test client.

Then, use the collectors of the profile returned by ``$client->getProfile()``
to check the collected data::

    // tests/Controller/LuckyControllerTest.php
    namespace App\Tests\Controller;

    use Symfony\Bundle\FrameworkBundle\Test\WebTestCase;

    class LuckyControllerTest extends WebTestCase
    {
        public function testRandomNumber(): void
        {
            $client = static::createClient();

            // enable profiler data collection only for the next request;
            // call this method again before each additional request
            $client->enableProfiler();

            $crawler = $client->request('GET', '/lucky/number');

            // ... write some assertions about the Response

            // getProfile() returns false or null when no profile is available
            if ($profile = $client->getProfile()) {
                // check the number of database queries
                $this->assertLessThan(
                    10,
                    $profile->getCollector('db')->getQueryCount()
                );

                // check the time spent in the framework
                $this->assertLessThan(
                    500,
                    $profile->getCollector('time')->getDuration()
                );
            }
        }
    }

If a test fails because of profiling data (e.g. too many database queries),
include the profile token in the error message so you can analyze the request
in the web profiler after the tests finish::

    $this->assertLessThan(
        30,
        $profile->getCollector('db')->getQueryCount(),
        sprintf(
            'Checks that query count is less than 30 (token %s)',
            $profile->getToken()
        )
    );

The profiler information is available even if you
:ref:`insulate the client <testing-multiple-clients>` or if you use an HTTP
layer for your tests. Read the code of the built-in
:ref:`data collectors <profiler-data-collector>` to learn about the
information that each of them provides.

.. _testing-applications-act:

Interacting with the Response
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Like a real browser, the Client and Crawler objects can be used to interact
with the page you're served:

.. _testing-links:

Clicking on Links
.................

Use the ``clickLink()`` method to click on the first link that contains the
given text (or the first clickable image with that ``alt`` attribute)::

    $client = static::createClient();
    $client->request('GET', '/post/hello-world');

    $client->clickLink('Click here');

If you need access to the :class:`Symfony\\Component\\DomCrawler\\Link` object
that provides helpful methods specific to links (such as ``getMethod()`` and
``getUri()``), use the ``Crawler::selectLink()`` method instead::

    $client = static::createClient();
    $crawler = $client->request('GET', '/post/hello-world');

    $link = $crawler->selectLink('Click here')->link();
    // ...

    // use click() if you want to click the selected link
    $client->click($link);

.. _testing-forms:

Submitting Forms
................

Use the ``submitForm()`` method to submit the form that contains the given button::

    $client = static::createClient();
    $client->request('GET', '/post/hello-world');

    $crawler = $client->submitForm('Add comment', [
        'comment_form[content]' => '...',
    ]);

The first argument of ``submitForm()`` is the text content, ``id`` or ``name``
of any ``<button>`` or ``<input type="submit">`` included in the form.
The second optional argument is used to override the default form field values.

.. note::

    Notice that you select form buttons and not forms, as a form can have several
    buttons. If you use the traversing API, remember that you must look for a button.

If you need access to the :class:`Symfony\\Component\\DomCrawler\\Form` object
that provides helpful methods specific to forms (such as ``getUri()``,
``getValues()`` and ``getFiles()``) use the ``Crawler::selectButton()`` method instead::

    $client = static::createClient();
    $crawler = $client->request('GET', '/post/hello-world');

    // select the button
    $buttonCrawlerNode = $crawler->selectButton('submit');

    // retrieve the Form object for the form belonging to this button
    $form = $buttonCrawlerNode->form();

    // set values on a form object
    $form['my_form[name]'] = 'Fabien';
    $form['my_form[subject]'] = 'Symfony rocks!';

    // submit the Form object
    $client->submit($form);

    // optionally, you can combine the last 2 steps by passing an array of
    // field values while submitting the form:
    $client->submit($form, [
        'my_form[name]'    => 'Fabien',
        'my_form[subject]' => 'Symfony rocks!',
    ]);

Based on the form type, you can use different methods to fill in the
input::

    // selects an option or a radio
    $form['my_form[country]']->select('France');

    // ticks a checkbox
    $form['my_form[like_symfony]']->tick();

    // uploads a file
    $form['my_form[photo]']->upload('/path/to/lucas.jpg');

    // In the case of a multiple file upload
    $form['my_form[field][0]']->upload('/path/to/lucas.jpg');
    $form['my_form[field][1]']->upload('/path/to/lisa.jpg');

.. tip::

    Instead of hardcoding the form name as part of the field names (e.g.
    ``my_form[...]`` in previous examples), you can use the
    :method:`Symfony\\Component\\DomCrawler\\Form::getName` method to get the
    form name.

.. tip::

    If you want to select "invalid" select/radio values on purpose, see
    :ref:`components-dom-crawler-invalid`.

.. tip::

    You can get the values that will be submitted by calling the ``getValues()``
    method on the ``Form`` object. The uploaded files are available in a
    separate array returned by ``getFiles()``. The ``getPhpValues()`` and
    ``getPhpFiles()`` methods also return the submitted values, but in the
    PHP format (it converts the keys with square brackets notation - e.g.
    ``my_form[subject]`` - to PHP arrays).

.. tip::

    The ``submit()`` and ``submitForm()`` methods define optional arguments to
    add custom server parameters and HTTP headers when submitting the form::

        $client->submit($form, [], ['HTTP_ACCEPT_LANGUAGE' => 'es']);
        $client->submitForm($button, [], 'POST', ['HTTP_ACCEPT_LANGUAGE' => 'es']);

End to End Tests (E2E)
~~~~~~~~~~~~~~~~~~~~~~

If you need to test the application as a whole, including its JavaScript code,
you can use a real browser instead of the test client. This is called an
**end-to-end test**, and it is an effective way to test the application.

You can achieve this using the Panther component. Learn more about
:doc:`End-to-End testing in Symfony </testing/end_to_end>`.

.. _testing-application-assertions:

Test Assertions Defined by Symfony
----------------------------------

If your tests are based on PHPUnit, you can use any `PHPUnit assertion`_ in
your tests. Symfony also provides many additional assertions.

Response Assertions
~~~~~~~~~~~~~~~~~~~

To use these assertions, your test class must extend
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestCase`, use
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\BrowserKitAssertionsTrait` or
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestAssertionsTrait`.

``assertResponseIsSuccessful(string $message = '', ?bool $verbose = null)``
    Asserts that the response was successful (HTTP status is 2xx).
``assertResponseStatusCodeSame(int $expectedCode, string $message = '', ?bool $verbose = null)``
    Asserts a specific HTTP status code.
``assertResponseRedirects(?string $expectedLocation = null, ?int $expectedCode = null, string $message = '', ?bool $verbose = null)``
    Asserts the response is a redirect response (optionally, you can check
    the target location and status code). The expected location can be either
    an absolute or a relative path.
``assertResponseHasHeader(string $headerName, string $message = '')``/``assertResponseNotHasHeader(string $headerName, string $message = '')``
    Asserts the given header is (not) available on the response, e.g. ``assertResponseHasHeader('content-type');``.
``assertResponseHeaderSame(string $headerName, string $expectedValue, string $message = '')``/``assertResponseHeaderNotSame(string $headerName, string $expectedValue, string $message = '')``
    Asserts the given header does (not) contain the expected value on the
    response, e.g. ``assertResponseHeaderSame('content-type', 'application/octet-stream');``.
``assertResponseHasCookie(string $name, string $path = '/', ?string $domain = null, string $message = '')``/``assertResponseNotHasCookie(string $name, string $path = '/', ?string $domain = null, string $message = '')``
    Asserts the given cookie is present in the response (optionally
    checking for a specific cookie path or domain).
``assertResponseCookieValueSame(string $name, string $expectedValue, string $path = '/', ?string $domain = null, string $message = '')``
    Asserts the given cookie is present and set to the expected value.
``assertResponseFormatSame(?string $expectedFormat, string $message = '', ?bool $verbose = null)``
    Asserts the response format returned by the
    :method:`Symfony\\Component\\HttpFoundation\\Response::getFormat` method
    is the same as the expected value.
``assertResponseIsUnprocessable(string $message = '', ?bool $verbose = null)``
    Asserts the response is unprocessable (HTTP status is 422).

When they fail, these assert methods report what was expected and what happened,
without including the response body. Pass the optional ``verbose`` argument to
get that body too, which is often what you need to understand a failure::

    $this->assertResponseIsSuccessful(verbose: true);

To get verbose output for an entire test suite instead, call the
``setBrowserKitAssertionsAsVerbose()`` method from the
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\BrowserKitAssertionsTrait`
(e.g. in your PHPUnit bootstrap file)::

    BrowserKitAssertionsTrait::setBrowserKitAssertionsAsVerbose(true);

.. versionadded:: 8.2

    Response assertions became non-verbose by default in Symfony 8.2. In earlier
    versions they included the response body and you had to pass ``false`` to
    ``setBrowserKitAssertionsAsVerbose()`` to leave it out.

Request Assertions
~~~~~~~~~~~~~~~~~~

To use these assertions, your test class must extend
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestCase`, use
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\BrowserKitAssertionsTrait` or
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestAssertionsTrait`.

``assertRequestAttributeValueSame(string $name, string $expectedValue, string $message = '')``
    Asserts the given :ref:`request attribute <component-foundation-attributes>`
    is set to the expected value.
``assertRouteSame($expectedRoute, array $parameters = [], string $message = '')``
    Asserts the request matches the given route and optionally route parameters.
``assertSessionHasFlashMessage(string $messageType, string|array $messages = '')``
    Asserts that the session's flash bag contains at least one of the given
    messages for the specified message type.

.. versionadded:: 8.1

    Method ``assertSessionHasFlashMessage`` was introduced in Symfony 8.1.

Browser Assertions
~~~~~~~~~~~~~~~~~~

To use these assertions, your test class must extend
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestCase`, use
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\BrowserKitAssertionsTrait` or
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestAssertionsTrait`.

``assertBrowserHasCookie(string $name, string $path = '/', ?string $domain = null, string $message = '')``/``assertBrowserNotHasCookie(string $name, string $path = '/', ?string $domain = null, string $message = '')``
    Asserts that the test Client does (not) have the given cookie set
    (meaning, the cookie was set by any response in the test).
``assertBrowserCookieValueSame(string $name, string $expectedValue, string $path = '/', ?string $domain = null, string $message = '')``
    Asserts the given cookie in the test Client is set to the expected
    value.
``assertBrowserHistoryIsOnFirstPage(string $message = '')``/``assertBrowserHistoryIsNotOnFirstPage(string $message = '')``
    Asserts that the browser history is (not) on the first page.
``assertBrowserHistoryIsOnLastPage(string $message = '')``/``assertBrowserHistoryIsNotOnLastPage(string $message = '')``
    Asserts that the browser history is (not) on the last page.
``assertThatForClient(Constraint $constraint, string $message = '')``
    Asserts the given Constraint in the Client. Useful for using your custom asserts
    in the same way as built-in asserts (i.e. without passing the Client as argument)::

        // add this method in some custom class imported in your tests
        protected static function assertMyOwnCustomAssert(): void
        {
            self::assertThatForClient(new SomeCustomConstraint());
        }

.. _testing-crawler-assertions:

Crawler Assertions
~~~~~~~~~~~~~~~~~~

To use these assertions, your test class must extend
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestCase`, use
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\DomCrawlerAssertionsTrait` or
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestAssertionsTrait`.

``assertSelectorExists(string $selector, string $message = '')``/``assertSelectorNotExists(string $selector, string $message = '')``
    Asserts that the given selector does (not) match at least one element
    in the response.
``assertSelectorCount(int $expectedCount, string $selector, string $message = '')``
    Asserts that the expected number of selector elements are in the response.
``assertSelectorTextContains(string $selector, string $text, string $message = '')``/``assertSelectorTextNotContains(string $selector, string $text, string $message = '')``
    Asserts that the first element matching the given selector does (not)
    contain the expected text.
``assertAnySelectorTextContains(string $selector, string $text, string $message = '')``/``assertAnySelectorTextNotContains(string $selector, string $text, string $message = '')``
    Asserts that any element matching the given selector does (not)
    contain the expected text.
``assertSelectorTextSame(string $selector, string $text, string $message = '')``
    Asserts that the contents of the first element matching the given
    selector equal the expected text.
``assertAnySelectorTextSame(string $selector, string $text, string $message = '')``
    Asserts that any element matching the given selector equals the
    expected text.
``assertPageTitleSame(string $expectedTitle, string $message = '')``
    Asserts that the ``<title>`` element is equal to the given title.
``assertPageTitleContains(string $expectedTitle, string $message = '')``
    Asserts that the ``<title>`` element contains the given title.
``assertInputValueSame(string $fieldName, string $expectedValue, string $message = '')``/``assertInputValueNotSame(string $fieldName, string $expectedValue, string $message = '')``
    Asserts that the value of the form input with the given name does (not)
    equal the expected value.
``assertCheckboxChecked(string $fieldName, string $message = '')``/``assertCheckboxNotChecked(string $fieldName, string $message = '')``
    Asserts that the checkbox with the given name is (not) checked.
``assertFormValue(string $formSelector, string $fieldName, string $value, string $message = '')``/``assertNoFormValue(string $formSelector, string $fieldName, string $message = '')``
    Asserts that the value of the field of the first form matching the given
    selector does (not) equal the expected value.

.. _mailer-assertions:

Mailer Assertions
~~~~~~~~~~~~~~~~~

To use these assertions, your test class must extend
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\KernelTestCase`, or use
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\MailerAssertionsTrait`.

``assertEmailCount(int $count, ?string $transport = null, string $message = '')``
    Asserts that the expected number of emails was sent.
``assertQueuedEmailCount(int $count, ?string $transport = null, string $message = '')``
    Asserts that the expected number of emails was queued (e.g. using the
    Messenger component).
``assertEmailIsQueued(MessageEvent $event, string $message = '')``/``assertEmailIsNotQueued(MessageEvent $event, string $message = '')``
    Asserts that the given mailer event is (not) queued. Use
    ``getMailerEvent(int $index = 0, ?string $transport = null)`` to
    retrieve a mailer event by index.
``assertEmailAttachmentCount(RawMessage $email, int $count, string $message = '')``
    Asserts that the given email has the expected number of attachments. Use
    ``getMailerMessage(int $index = 0, ?string $transport = null)`` to
    retrieve a specific email by index.
``assertEmailTextBodyContains(RawMessage $email, string $text, string $message = '')``/``assertEmailTextBodyNotContains(RawMessage $email, string $text, string $message = '')``
    Asserts that the text body of the given email does (not) contain the
    expected text.
``assertEmailHtmlBodyContains(RawMessage $email, string $text, string $message = '')``/``assertEmailHtmlBodyNotContains(RawMessage $email, string $text, string $message = '')``
    Asserts that the HTML body of the given email does (not) contain the
    expected text.
``assertEmailHasHeader(RawMessage $email, string $headerName, string $message = '')``/``assertEmailNotHasHeader(RawMessage $email, string $headerName, string $message = '')``
    Asserts that the given email does (not) have the expected header set.
``assertEmailHeaderSame(RawMessage $email, string $headerName, string $expectedValue, string $message = '')``/``assertEmailHeaderNotSame(RawMessage $email, string $headerName, string $expectedValue, string $message = '')``
    Asserts that the given email does (not) have the expected header set to
    the expected value.
``assertEmailAddressContains(RawMessage $email, string $headerName, string $expectedValue, string $message = '')``/``assertEmailAddressNotContains(RawMessage $email, string $headerName, string $expectedValue, string $message = '')``
    Asserts that the given email address (e.g. ``To``, ``Reply-To``) contains
    (or not) the given value. This assertion normalizes addresses like
    ``Jane Smith <jane@example.com>`` into ``jane@example.com``.
``assertEmailSubjectContains(RawMessage $email, string $expectedValue, string $message = '')``/``assertEmailSubjectNotContains(RawMessage $email, string $expectedValue, string $message = '')``
    Asserts that the subject of the given email does (not) contain the
    expected subject.

Notifier Assertions
~~~~~~~~~~~~~~~~~~~

To use these assertions, your test class must extend
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\KernelTestCase`, or use
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\NotificationAssertionsTrait`.

``assertNotificationCount(int $count, ?string $transportName = null, string $message = '')``
    Asserts that the given number of notifications has been created
    (in total or for the given transport).
``assertQueuedNotificationCount(int $count, ?string $transportName = null, string $message = '')``
    Asserts that the given number of notifications are queued
    (in total or for the given transport).
``assertNotificationIsQueued(MessageEvent $event, string $message = '')``
    Asserts that the given notification is queued.
``assertNotificationIsNotQueued(MessageEvent $event, string $message = '')``
    Asserts that the given notification is not queued.
``assertNotificationSubjectContains(MessageInterface $notification, string $text, string $message = '')``
    Asserts that the given text is included in the subject of
    the given notification.
``assertNotificationSubjectNotContains(MessageInterface $notification, string $text, string $message = '')``
    Asserts that the given text is not included in the subject of
    the given notification.
``assertNotificationTransportIsEqual(MessageInterface $notification, string $transportName, string $message = '')``
    Asserts that the name of the transport for the given notification
    is the same as the given text.
``assertNotificationTransportIsNotEqual(MessageInterface $notification, string $transportName, string $message = '')``
    Asserts that the name of the transport for the given notification
    is not the same as the given text.

HttpClient Assertions
~~~~~~~~~~~~~~~~~~~~~

To use these assertions, your test class must extend
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestCase`, use
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\HttpClientAssertionsTrait` or
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestAssertionsTrait`.

.. tip::

    For all the following assertions, ``$client->enableProfiler()`` must be
    called before the code that will trigger HTTP request(s).

``assertHttpClientRequest(string $expectedUrl, string $expectedMethod = 'GET', string|array|null $expectedBody = null, array $expectedHeaders = [], string $httpClientId = 'http_client')``
    Asserts that the given URL has been called using, if specified,
    the given method, body and headers. By default it will check on the HttpClient,
    but you can also pass a specific HttpClient ID.
    (It will succeed if the request has been made multiple times.)

``assertNotHttpClientRequest(string $unexpectedUrl, string $expectedMethod = 'GET', string $httpClientId = 'http_client')``
    Asserts that the given URL has not been called using GET or the specified method.
    By default it will check on the HttpClient, but an HttpClient ID can be specified.

``assertHttpClientRequestCount(int $count, string $httpClientId = 'http_client')``
    Asserts that the given number of requests has been made on the HttpClient.
    By default it will check on the HttpClient, but you can also pass a specific
    HttpClient ID.

.. _testing-webhook-assertions:

Webhook Assertions
~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The webhook assertions were introduced in Symfony 8.2.

To use these assertions, your test class must extend
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\KernelTestCase`, or use
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebhookAssertionsTrait`. They
check the webhooks sent through the ``webhook.transport`` service, so they
require the :doc:`Webhook component </webhook>` and the HttpClient component.

``assertWebhookCount(int $count, ?string $url = null, string $message = '')``
    Asserts that the given number of webhooks has been sent (in total or to
    the given URL).
``assertWebhookSent(string $url, ?string $event = null, ?array $payload = null, string $message = '')``
    Asserts that a webhook has been sent to the given URL and, if specified,
    with the given event name and payload.
``assertWebhookNotSent(string $url, ?string $event = null, ?array $payload = null, string $message = '')``
    Asserts that no webhook has been sent to the given URL or, if specified,
    with the given event name and payload.
``getSentWebhooks(?string $url = null)``
    Returns the sent webhooks (in total or to the given URL) as
    :class:`Symfony\\Component\\Webhook\\Messenger\\SendWebhookMessage`
    objects, ordered from oldest to newest.

Console Assertions
~~~~~~~~~~~~~~~~~~

Check out :ref:`Console documentation <console-testing-commands>` for more
information about how to run commands in tests.

``assertCommandIsSuccessful(ExecutionResult $result, string $message = '')``
    Asserts that the command finished successfully.
``assertCommandFailed(ExecutionResult $result, string $message = '')``
    Asserts that the command failed.
``assertCommandIsInvalid(ExecutionResult $result, string $message = '')``
    Asserts that the command finished with an invalid code.
``assertCommandResultEquals(ExecutionResult $result, ?int $expectedStatusCode = null, ?string $expectedOutput = null, ?string $expectedErrorOutput = null, ?string $expectedDisplay = null, string $message = '')``
    Asserts that the command finished with the expected status code, output,
    error output and display, depending on your needs.

.. versionadded:: 8.1

    The Console assertions were introduced in Symfony 8.1.

.. _testing-debug-class-loader-deprecations:

Reporting Deprecations Triggered When Loading Classes
-----------------------------------------------------

.. versionadded:: 8.2

    The ``DebugClassLoaderIssueTriggerResolver`` class was introduced in
    Symfony 8.2.

The :class:`Symfony\\Component\\ErrorHandler\\DebugClassLoader` triggers
deprecations when your classes are loaded. For example, when they extend a
class marked as ``@final``, when they override a method without the return
type that the parent method will add, or when they don't define an argument
that the parent method will require in the next major version.

PHPUnit can ignore deprecations depending on whether your code or third-party
code triggers them. However, these deprecations are triggered inside
``DebugClassLoader``, so PHPUnit can't tell which of your classes caused them.
PHPUnit considers them indirect deprecations and hides them when using the
``ignoreIndirectDeprecations`` option, even if you must change your code to
fix them.

If you use PHPUnit 13.1 or higher, register the issue trigger resolver provided
by the PHPUnit Bridge to fix this:

.. code-block:: xml

    <!-- phpunit.dist.xml -->
    <phpunit>
        <!-- ... -->
        <!-- ignoreSuppressionOfDeprecations is required because DebugClassLoader
             triggers deprecations with the @ operator -->
        <source
            ignoreIndirectDeprecations="true"
            ignoreSuppressionOfDeprecations="true"
        >
            <!-- PHPUnit uses this to tell your code apart from third-party code -->
            <include>
                <directory>src</directory>
            </include>
            <issueTriggerResolvers>
                <issueTriggerResolver
                    className="Symfony\Bridge\PhpUnit\DebugClassLoaderIssueTriggerResolver"
                />
            </issueTriggerResolvers>
        </source>
    </phpunit>

This resolver tells PHPUnit that the class being loaded is the one that caused
the deprecation. Deprecations about code of your dependencies (e.g. extending a
``@final`` or deprecated class) are reported as **direct deprecations** and
deprecations about your own class (e.g. a missing argument that the parent
method will require) are reported as **self deprecations**.

Don't use the ``ignoreDirectDeprecations`` or ``ignoreSelfDeprecations``
options, because they hide deprecations that require changes in your code.

.. note::

    The ``ignoreSuppressionOfDeprecations`` option also makes PHPUnit report
    other deprecations silenced with the ``@`` operator. They are still
    filtered by the other options of the ``<source>`` element.

Reporting Deprecations in Configuration Files
---------------------------------------------

When a configuration file uses a deprecated option, the code that triggers
the deprecation often lives in a third-party package. If you enable
``ignoreIndirectDeprecations``, PHPUnit may hide the warning even though you
need to update your configuration.

With PHPUnit 13.1 or higher, register the following resolver to attribute
these deprecations to the file being loaded. Include your configuration files
in PHPUnit's source list so it recognizes them as part of your application.
For example, for YAML files:

.. code-block:: xml

    <!-- phpunit.dist.xml -->
    <phpunit>
        <!-- ... -->
        <source ignoreIndirectDeprecations="true" ignoreSuppressionOfDeprecations="true">
            <include>
                <directory>src</directory>
                <directory suffix=".yaml" includeInCodeCoverage="false">config</directory>
            </include>
            <issueTriggerResolvers>
                <issueTriggerResolver
                    className="Symfony\Bridge\PhpUnit\ConfigLoaderIssueTriggerResolver"
                />
            </issueTriggerResolvers>
        </source>
    </phpunit>

.. versionadded:: 8.3

    The ``ConfigLoaderIssueTriggerResolver`` class was introduced in Symfony 8.3.

Learn more
----------

.. toctree::
    :maxdepth: 1
    :glob:

    testing/*
    /components/dom_crawler
    /components/css_selector

.. _`PHPUnit`: https://phpunit.de/
.. _`official PHPUnit documentation`: https://docs.phpunit.de/
.. _`Writing Tests for PHPUnit`: https://docs.phpunit.de/en/13.1/writing-tests-for-phpunit.html
.. _`PHPUnit documentation`: https://docs.phpunit.de/en/13.1/configuration.html
.. _`unit test`: https://en.wikipedia.org/wiki/Unit_testing
.. _`DAMADoctrineTestBundle`: https://github.com/dmaicher/doctrine-test-bundle
.. _`Doctrine data fixtures`: https://symfony.com/doc/current/bundles/DoctrineFixturesBundle/index.html
.. _`DoctrineFixturesBundle documentation`: https://symfony.com/doc/current/bundles/DoctrineFixturesBundle/index.html
.. _`SymfonyMakerBundle`: https://symfony.com/doc/current/bundles/SymfonyMakerBundle/index.html
.. _`PHPUnit assertion`: https://docs.phpunit.de/en/13.1/assertions.html
.. _`section 4.1.18 of RFC 3875`: https://tools.ietf.org/html/rfc3875#section-4.1.18
