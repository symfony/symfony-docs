Security
========

Symfony provides many tools to secure your application. Some HTTP-related
security tools, like :doc:`secure session cookies </session>` and
:doc:`CSRF protection </security/csrf>` are provided by default. The
SecurityBundle, which you will learn about in this guide, provides all
authentication and authorization features needed to secure your
application.

.. _security-installation:

To get started, install the SecurityBundle:

.. code-block:: terminal

    $ composer require symfony/security-bundle

If you have :ref:`Symfony Flex <symfony-flex>` installed, this also
creates a ``security.yaml`` configuration file for you:

.. code-block:: yaml

    # config/packages/security.yaml
    security:
        # https://symfony.com/doc/current/security.html#registering-the-user-hashing-passwords
        password_hashers:
            Symfony\Component\Security\Core\User\PasswordAuthenticatedUserInterface: 'auto'
        # https://symfony.com/doc/current/security.html#where-do-users-come-from-user-providers
        providers:
            users_in_memory: { memory: null }
        firewalls:
            dev:
                # 'assets/' is for AssetMapper, 'build/' for Webpack Encore.
                # (Note: no regex delimiters needed; Symfony adds `{}` automatically.)
                pattern: ^/(_profiler|_wdt|assets|build)/
                security: false
            main:
                lazy: true
                provider: users_in_memory

                # activate different ways to authenticate
                # https://symfony.com/doc/current/security.html#firewalls-authentication

                # https://symfony.com/doc/current/security/impersonating_user.html
                # switch_user: true

        # A simple way to control access for large sections of your site
        # Note: Only the *first* access control that matches will be used
        access_control:
            # - { path: ^/admin, roles: ROLE_ADMIN }
            # - { path: ^/profile, roles: ROLE_USER }

That's a lot of config! In the next sections, the three main elements are
discussed:

`The User`_ (``providers``)
    Any secured section of your application needs some concept of
    a user. The user provider loads users from any storage (e.g. the
    database) based on a "user identifier" (e.g. the user's email address);

`The Firewall`_ & `Authenticating Users`_ (``firewalls``)
    The firewall is the core of securing your application. Every request
    within the firewall is checked to see if it needs an authenticated user. The
    firewall also takes care of authenticating this user (e.g. using a
    login form);

`Access Control (Authorization)`_ (``access_control``)
    Using access control and the authorization checker, you control the
    required permissions to perform a specific action or visit a specific
    URL.

.. _create-user-class:
.. _a-create-your-user-class:

The User
--------

Permissions in Symfony are always linked to a user object. If you need to
secure (parts of) your application, you need to create a user class. This
is a class that implements :class:`Symfony\\Component\\Security\\Core\\User\\UserInterface`.
This is often a Doctrine entity, but you can also use a dedicated
Security user class.

The easiest way to generate a user class is using the ``make:user`` command
from the `MakerBundle`_:

.. code-block:: terminal

    $ php bin/console make:user
     The name of the security user class (e.g. User) [User]:
     > User

     Do you want to store user data in the database (via Doctrine)? (yes/no) [yes]:
     > yes

     Enter a property name that will be the unique "display" name for the user (e.g. email, username, uuid) [email]:
     > email

     Will this app need to hash/check user passwords? Choose No if passwords are not needed or will be checked/hashed by some other system (e.g. a single sign-on server).

     Does this app need to hash/check user passwords? (yes/no) [yes]:
     > yes

     created: src/Entity/User.php
     created: src/Repository/UserRepository.php
     updated: src/Entity/User.php
     updated: config/packages/security.yaml

.. code-block:: php

    // src/Entity/User.php
    namespace App\Entity;

    use App\Repository\UserRepository;
    use Doctrine\ORM\Mapping as ORM;
    use Symfony\Component\Security\Core\User\PasswordAuthenticatedUserInterface;
    use Symfony\Component\Security\Core\User\UserInterface;

    #[ORM\Entity(repositoryClass: UserRepository::class)]
    #[ORM\Table(name: '`user`')]
    #[ORM\UniqueConstraint(name: 'UNIQ_IDENTIFIER_EMAIL', fields: ['email'])]
    class User implements UserInterface, PasswordAuthenticatedUserInterface
    {
        #[ORM\Id]
        #[ORM\GeneratedValue]
        #[ORM\Column]
        private ?int $id = null;

        #[ORM\Column(length: 180)]
        private ?string $email = null;

        /**
         * @var list<string> The user roles
         */
        #[ORM\Column]
        private array $roles = [];

        /**
         * @var string The hashed password
         */
        #[ORM\Column]
        private ?string $password = null;

        public function getId(): ?int
        {
            return $this->id;
        }

        public function getEmail(): ?string
        {
            return $this->email;
        }

        public function setEmail(string $email): static
        {
            $this->email = $email;

            return $this;
        }

        /**
         * A visual identifier that represents this user.
         *
         * @see UserInterface
         */
        public function getUserIdentifier(): string
        {
            return (string) $this->email;
        }

        /**
         * @see UserInterface
         */
        public function getRoles(): array
        {
            $roles = $this->roles;
            // guarantee every user at least has ROLE_USER
            $roles[] = 'ROLE_USER';

            return array_unique($roles);
        }

        /**
         * @param list<string> $roles
         */
        public function setRoles(array $roles): static
        {
            $this->roles = $roles;

            return $this;
        }

        /**
         * @see PasswordAuthenticatedUserInterface
         */
        public function getPassword(): ?string
        {
            return $this->password;
        }

        public function setPassword(string $password): static
        {
            $this->password = $password;

            return $this;
        }

        // [...]
    }

.. tip::

    You can pass either ``--with-uuid`` or ``--with-ulid`` to ``make:user``.
    Using Symfony's :doc:`Uid Component </components/uid>`, this
    generates a ``User`` entity with the ``id`` type as :ref:`Uuid <uuid>` or
    :ref:`Ulid <ulid>` instead of ``int``.

If your user is a Doctrine entity, like in the example above, make sure
to create the tables by :ref:`creating and running a migration <doctrine-creating-the-database-tables-schema>`:

.. code-block:: terminal

    $ php bin/console make:migration
    $ php bin/console doctrine:migrations:migrate

.. tip::

    Passing ``--formatted`` to ``make:migration`` generates a nice and tidy
    migration file.

.. _where-do-users-come-from-user-providers:
.. _security-user-providers:

Loading the User: The User Provider
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Besides creating the entity, the ``make:user`` command also adds config
for a user provider in your security configuration:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            providers:
                app_user_provider:
                    entity:
                        class: App\Entity\User
                        property: email

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Entity\User;

        return App::config([
            'security' => [
                // ...

                'providers' => [
                    'app_user_provider' => [
                        'entity' => [
                            'class' => User::class,
                            'property' => 'email',
                        ],
                    ],
                ],
            ],
        ]);

This user provider knows how to (re)load users from a storage (e.g. a database)
based on a "user identifier" (e.g. the user's email address or username).
The configuration above uses Doctrine to load the ``User`` entity using the
``email`` property as "user identifier".

User providers are used in a couple of places during the security lifecycle:

**Load the User based on an identifier**
    During login (or any other authenticator), the provider loads the user
    based on the user identifier. Some other features, like
    :doc:`user impersonation </security/impersonating_user>` and
    :doc:`Remember Me </security/remember_me>` also use this.

**Reload the User from the session**
    At the beginning of each request, the user is loaded from the
    session (unless your firewall is ``stateless``). The provider
    "refreshes" the user (e.g. the database is queried again for fresh
    data) to make sure all user information is up to date (and if
    necessary, the user is de-authenticated/logged out if something
    changed). See :ref:`user_session_refresh` for more information about
    this process.

Symfony comes with several built-in user providers:

:ref:`Entity User Provider <security-entity-user-provider>`
    Loads users from a database using :doc:`Doctrine </doctrine>`;
:ref:`LDAP User Provider <security-ldap-user-provider>`
    Loads users from an LDAP server;
:ref:`Memory User Provider <security-memory-user-provider>`
    Loads users from a configuration file;
:ref:`Chain User Provider <security-chain-user-provider>`
    Merges two or more user providers into a new user provider.
    Since each firewall has exactly *one* user provider, you can use this
    to chain multiple providers together.

The built-in user providers cover the most common needs for applications, but you
can also create your own :ref:`custom user provider <security-custom-user-provider>`.

.. note::

    Sometimes, you need to inject the user provider in another class (e.g.
    in your custom authenticator). All user providers follow this pattern
    for their service ID: ``security.user.provider.concrete.<your-provider-name>``
    (where ``<your-provider-name>`` is the configuration key, e.g.
    ``app_user_provider``). If you only have one user provider, you can autowire
    it using the :class:`Symfony\\Component\\Security\\Core\\User\\UserProviderInterface`
    type-hint.

.. _security-encoding-user-password:

Registering the User: Hashing Passwords
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Many applications require a user to log in with a password. For these
applications, the SecurityBundle provides password hashing and verification
functionality.

First, make sure your User class implements the
:class:`Symfony\\Component\\Security\\Core\\User\\PasswordAuthenticatedUserInterface`::

    // src/Entity/User.php

    // ...
    use Symfony\Component\Security\Core\User\PasswordAuthenticatedUserInterface;

    class User implements UserInterface, PasswordAuthenticatedUserInterface
    {
        // ...

        /**
         * @see PasswordAuthenticatedUserInterface
         */
        public function getPassword(): ?string
        {
            return $this->password;
        }

        // ...
    }

Then, configure which password hasher should be used for this class. If your
``security.yaml`` file wasn't already pre-configured, then ``make:user`` should
have done this for you:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...
            password_hashers:
                # Use native password hasher, which auto-selects and migrates the best
                # possible hashing algorithm (which currently is "bcrypt")
                Symfony\Component\Security\Core\User\PasswordAuthenticatedUserInterface: 'auto'

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Symfony\Component\Security\Core\User\PasswordAuthenticatedUserInterface;

        return App::config([
            'security' => [
                // ...

                // Use native password hasher, which auto-selects and migrates the best
                // possible hashing algorithm (currently this is "bcrypt")
                'password_hashers' => [
                    PasswordAuthenticatedUserInterface::class => 'auto',
                ],
            ],
        ]);

Now that Symfony knows *how* you want to hash the passwords, you can use the
``UserPasswordHasherInterface`` service to do this before saving your users to
the database::

    // src/Controller/RegistrationController.php
    namespace App\Controller;

    // ...
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\PasswordHasher\Hasher\UserPasswordHasherInterface;

    class RegistrationController extends AbstractController
    {
        public function index(UserPasswordHasherInterface $passwordHasher): Response
        {
            // ... e.g. get the user data from a registration form
            $user = new User(...);
            $plaintextPassword = ...;

            // hash the password (based on the security.yaml config for the $user class)
            $hashedPassword = $passwordHasher->hashPassword(
                $user,
                $plaintextPassword
            );
            $user->setPassword($hashedPassword);

            // ...
        }
    }

.. note::

    If your user class is a Doctrine entity and you hash user passwords, the
    Doctrine repository class related to the user class must implement the
    :class:`Symfony\\Component\\Security\\Core\\User\\PasswordUpgraderInterface`.

.. _security-make-registration-form:

.. tip::

    The ``make:registration-form`` maker command can help you set up the
    registration controller and add features like email address
    verification using the `SymfonyCastsVerifyEmailBundle`_.

    .. code-block:: terminal

        $ composer require symfonycasts/verify-email-bundle
        $ php bin/console make:registration-form

You can also manually hash a password by running:

.. code-block:: terminal

    $ php bin/console security:hash-password

To avoid passing the plaintext password as a command argument, pass ``-`` to read
it from the standard input instead:

.. code-block:: terminal

    $ echo \$PASSWORD | php bin/console security:hash-password --no-interaction -

.. versionadded:: 8.1

    The support for reading the password from the standard input was introduced
    in Symfony 8.1.

Read more about all available hashers (including specific hashers) and password
migration in :doc:`/security/passwords`.

.. _firewalls-authentication:
.. _a-authentication-firewalls:

The Firewall
------------

The ``firewalls`` section of ``config/packages/security.yaml`` is the *most*
important section. A "firewall" is your authentication system: the firewall
defines which parts of your application are secured and *how* your users
will be able to authenticate (e.g. login form, API token, etc).

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...
            firewalls:
                # the order in which firewalls are defined is very important, as the
                # request will be handled by the first firewall whose pattern matches
                dev:
                    # Ensure dev tools and static assets are always allowed
                    pattern: ^/(_profiler|_wdt|assets|build)/
                    security: false
                # a firewall with no pattern should be defined last because it will match all requests
                main:
                    lazy: true
                    # provider that you set earlier inside providers
                    provider: app_user_provider

                    # activate different ways to authenticate
                    # https://symfony.com/doc/current/security.html#firewalls-authentication

                    # https://symfony.com/doc/current/security/impersonating_user.html
                    # switch_user: true

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                // ...

                'firewalls' => [
                    // the order in which firewalls are defined is very important, as the
                    // request will be handled by the first firewall whose pattern matches
                    'dev' => [
                        // Ensure dev tools and static assets are always allowed
                        'pattern' => '^/(_profiler|_wdt|assets|build)/',
                        'security' => false,
                    ],

                    // a firewall with no pattern should be defined last because it will match all requests
                    'main' => [
                        'lazy' => true,
                        // provider that you set earlier inside providers
                        'provider' => 'app_user_provider',

                        // activate different ways to authenticate
                        // https://symfony.com/doc/current/security.html#firewalls-authentication

                        // https://symfony.com/doc/current/security/impersonating_user.html
                        // 'switch_user' => true,
                    ],
                ],
            ],
        ]);

Only one firewall is active on each request: Symfony uses the ``pattern`` key
to find the first match (you can also
:doc:`match by host or other things </security/firewall_restriction>`).
Here, all real URLs are handled by the ``main`` firewall (no ``pattern`` key means
it matches *all* URLs).

The ``dev`` firewall is really a fake firewall: it makes sure that you
don't accidentally block Symfony's dev tools - which live under URLs like
``/_profiler`` and ``/_wdt``.

.. tip::

    When matching several routes, instead of creating a long regex you can also
    use an array of simpler regexes to match each route:

    .. configuration-block::

        .. code-block:: yaml

            # config/packages/security.yaml
            security:
                # ...
                firewalls:
                    dev:
                        pattern:
                            - ^/_profiler/
                            - ^/_wdt/
                            - ^/assets/
                            - ^/build/
            # ...

        .. code-block:: php

            // config/packages/security.php
            namespace Symfony\Component\DependencyInjection\Loader\Configurator;

            return App::config([
                'security' => [
                    // ...
                    'firewalls' => [
                        'dev' => [
                            'pattern' => [
                                '^/_profiler/',
                                '^/_wdt/',
                                '^/assets/',
                                '^/build/',
                            ],
                        ],
                    ],
                ],
            ]);

A firewall can have many modes of authentication; in other words, it enables many
ways to ask the question "Who are you?". Often, the user is unknown (i.e. not logged in)
when they first visit your website. If you visit your homepage right now, you *will*
have access and you'll see that you're visiting a page behind the firewall in the toolbar:

.. image:: /_images/security/anonymous_wdt.png
   :alt: The Symfony profiler toolbar where the Security information shows "Authenticated: no" and "Firewall name: main"

Visiting a URL under a firewall doesn't necessarily require you to be authenticated
(e.g. the login form has to be accessible or some parts of your application
are public). On the other hand, all pages that you want to be *aware* of a logged-in
user have to be under the same firewall. So if you want to display a *"You are logged in
as ..."* message on every page, they all have to be included in the same firewall.

You'll learn how to restrict access to URLs, controllers or
anything else within your firewall in the :ref:`access control
<security-access-control>` section.

.. tip::

    The ``lazy`` anonymous mode prevents the session from being started if
    there is no need for authorization (i.e. explicit check for a user
    privilege). This is important to keep requests cacheable (see
    :doc:`/http_cache`).

.. note::

    If you do not see the toolbar, install the :doc:`profiler </profiler>`
    with:

    .. code-block:: terminal

        $ composer require --dev symfony/profiler-pack

.. _security-firewall-route-option:

Selecting the Firewall from the Route
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Instead of relying on the ``pattern`` option of the firewalls, a route can
define which firewall handles it with the ``firewall`` option. This lets you
keep the security setup of some feature (e.g. a bundle or an application module)
next to its routes:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/OrderController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Routing\Attribute\Route;

        class OrderController extends AbstractController
        {
            #[Route('/api/orders', name: 'api_orders', firewall: 'api_jwt')]
            public function orders(): Response
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/routes.yaml
        api_orders:
            path: /api/orders
            controller: App\Controller\OrderController::orders
            firewall: api_jwt

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        use App\Controller\OrderController;

        return Routes::config([
            'api_orders' => [
                'path' => '/api/orders',
                'controller' => [OrderController::class, 'orders'],
                'firewall' => 'api_jwt',
            ],
        ]);

The ``firewall`` option is also supported when importing routes and in the
``#[Route]`` attribute applied to controller classes, so you can select the
firewall of a whole group of routes at once.

The firewall must be defined under the ``firewalls`` option of the security
configuration. Symfony uses it *instead of* checking the request matching
options (``pattern``, ``host``, etc.) of the firewalls. If the firewall doesn't
exist, Symfony throws an exception instead of using the firewall that matches
the request. You can also disable security for a route by selecting a firewall
defined with ``security: false``.

Internally, this option is stored as the ``_firewall`` route default. That's
why ``_firewall`` can't be used as a parameter in the route path or host
(otherwise, the URL could select the firewall). Run the ``debug:router``
command with the route name to see its firewall in the route defaults.

:ref:`Access control <security-access-control>` rules don't change: they
still match requests by path, route, etc. and apply to the firewall that
handles the request, no matter how it was selected.

.. versionadded:: 8.2

    The ``firewall`` route option was introduced in Symfony 8.2.

Fetching the Firewall Configuration for a Request
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you need to get the configuration of the firewall that matched a given request,
use the :class:`Symfony\\Bundle\\SecurityBundle\\Security` service::

    // src/Service/ExampleService.php
    // ...

    use Symfony\Bundle\SecurityBundle\Security;
    use Symfony\Component\HttpFoundation\RequestStack;

    class ExampleService
    {
        public function __construct(
            // Avoid calling getFirewallConfig() in the constructor: auth may not
            // be complete yet. Instead, store the entire Security object.
            private Security $security,
            private RequestStack $requestStack,
        ) {
        }

        public function someMethod(): void
        {
            $request = $this->requestStack->getCurrentRequest();
            $firewallName = $this->security->getFirewallConfig($request)?->getName();

            // ...
        }
    }

.. _security-firewall-listeners:

Adding Custom Listeners to the Firewall
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

On each request, the firewall calls a list of listeners: one loads the user
from the session, another one runs the authenticators, another one applies the
``access_control`` rules, etc. Bundles that extend the security system (e.g. to
add two-factor authentication) can add their own listeners to this list. A
firewall listener implements
:class:`Symfony\\Component\\Security\\Http\\Firewall\\FirewallListenerInterface`,
usually by extending
:class:`Symfony\\Component\\Security\\Http\\Firewall\\AbstractListener`::

    // src/Security/OAuthTokenRefreshListener.php
    namespace App\Security;

    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\HttpKernel\Event\RequestEvent;
    use Symfony\Component\Security\Http\Attribute\FirewallListenerOrder;
    use Symfony\Component\Security\Http\Firewall\AbstractListener;
    use Symfony\Component\Security\Http\Firewall\ContextListener;

    // 'before' and 'after' accept a service ID or a class name, or an array
    // of them to reference several listeners
    #[FirewallListenerOrder(after: ContextListener::class)]
    class OAuthTokenRefreshListener extends AbstractListener
    {
        public function supports(Request $request): ?bool
        {
            // return false to skip this listener for the current request
            return $request->hasPreviousSession();
        }

        public function authenticate(RequestEvent $event): void
        {
            // ... refresh the expired OAuth token of the user loaded from the session
        }
    }

To add the listener to a firewall, create a security factory that implements
:class:`Symfony\\Bundle\\SecurityBundle\\DependencyInjection\\Security\\Factory\\FirewallListenerFactoryInterface`
and register it in the ``build()`` method of your bundle with the
``addAuthenticatorFactory()`` method of the security extension.

Firewall listeners run in the order of their ``getPriority()`` method (the
higher the number, the earlier the listener runs). Many listeners keep the
default ``0`` priority defined by ``AbstractListener``, so use the
``#[FirewallListenerOrder]`` attribute to run your listener ``before`` or
``after`` other listeners with the same priority. Symfony resolves these
constraints when compiling the container:

* Priorities always apply, including the default ``0``. Constraints only
  change the order of listeners with the same priority, and a constraint that
  contradicts the priorities makes the compilation fail;
* Constraints on listeners that aren't enabled in the firewall (e.g. the
  ``switch_user`` listener) are ignored;
* The firewall calls the logout listener before the first listener with a
  lower priority (or after all listeners in ``lazy`` firewalls), so listeners
  with the same priority as the logout listener can't run after it.

.. versionadded:: 8.2

    The ``#[FirewallListenerOrder]`` attribute was introduced in Symfony 8.2.

.. _security-authenticators:

Authenticating Users
--------------------

During authentication, the system tries to find a matching user for the
visitor of the webpage. Traditionally, this was done using a login form or
an HTTP basic dialog in the browser. However, the SecurityBundle comes with
many other authenticators:

* `Form Login`_
* `JSON Login`_
* `HTTP Basic`_
* `Login Link`_
* :doc:`Access Tokens </security/access_token>`
* `X.509 Client Certificates`_
* `Remote users`_
* :doc:`Custom Authenticators </security/custom_authenticator>`

To run extra checks on the user with any of these authenticators (e.g. to
block banned users), use a :doc:`user checker </security/user_checkers>`.

.. tip::

    If a request isn't authenticated and you don't know why, open the
    **Security** panel of the :doc:`profiler </profiler>`. It shows which
    authenticators skipped the request and
    :ref:`why they did it <security-unsupported-reasons>`.

.. tip::

    If your application logs users in via a third-party service such as
    Google, Facebook or Twitter (social login), check out the `HWIOAuthBundle`_
    community bundle or `Oauth2-client`_ package.

.. _security-form-login:

Form Login
~~~~~~~~~~

Most websites have a login form where users authenticate using an
identifier (e.g. email address or username) and a password. This
functionality is provided by the built-in :class:`Symfony\\Component\\Security\\Http\\Authenticator\\FormLoginAuthenticator`.

You can run the following command to create everything needed to add a login
form in your application:

.. code-block:: terminal

    $ php bin/console make:security:form-login

This command will create the required controller and template and it will also
update the security configuration. Alternatively, if you prefer to make these
changes manually, follow the next steps.

First, create a controller for the login form:

.. code-block:: terminal

    $ php bin/console make:controller Login

     created: src/Controller/LoginController.php
     created: templates/login/index.html.twig

.. code-block:: php

    // src/Controller/LoginController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Routing\Attribute\Route;

    class LoginController extends AbstractController
    {
        #[Route('/login', name: 'app_login')]
        public function index(): Response
        {
            return $this->render('login/index.html.twig', [
                'controller_name' => 'LoginController',
            ]);
        }
    }

Then, enable the ``FormLoginAuthenticator`` using the ``form_login`` setting:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            firewalls:
                main:
                    # ...
                    form_login:
                        # "app_login" is the name of the route created previously
                        login_path: app_login
                        check_path: app_login

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                // ...

                'firewalls' => [
                    'main' => [
                        'form_login' => [
                            // "app_login" is the name of the route created previously
                            'login_path' => 'app_login',
                            'check_path' => 'app_login',
                        ],
                    ],
                ],
            ],
        ]);

.. note::

    The ``login_path`` and ``check_path`` support URLs and route names (but
    cannot have mandatory wildcards - e.g. ``/login/{foo}`` where ``foo``
    has no default value).

Once enabled, the security system redirects unauthenticated visitors to the
``login_path`` when they try to access a secured place (this behavior can
be customized using :ref:`authentication entry points <security-entry-point>`).

Edit the login controller to render the login form:

.. code-block:: diff

      // ...
    + use Symfony\Component\Security\Http\Authentication\AuthenticationUtils;

      class LoginController extends AbstractController
      {
          #[Route('/login', name: 'app_login')]
    -     public function index(): Response
    +     public function index(AuthenticationUtils $authenticationUtils): Response
          {
    +         // get the login error if there is one
    +         $error = $authenticationUtils->getLastAuthenticationError();
    +
    +         // last username entered by the user
    +         $lastUsername = $authenticationUtils->getLastUsername();
    +
              return $this->render('login/index.html.twig', [
    -             'controller_name' => 'LoginController',
    +             'last_username' => $lastUsername,
    +             'error'         => $error,
              ]);
          }
      }

Don't let this controller confuse you. Its job is only to *render* the form.
The ``FormLoginAuthenticator`` will handle the form *submission* automatically.
If the user submits an invalid email or password, that authenticator will store
the error and redirect back to this controller, where we read the error (using
``AuthenticationUtils``) so that it can be displayed back to the user.

Finally, create or update the template:

.. code-block:: html+twig

    {# templates/login/index.html.twig #}
    {% extends 'base.html.twig' %}

    {# ... #}

    {% block body %}
        {% if error %}
            <div>{{ error.messageKey|trans(error.messageData, 'security') }}</div>
        {% endif %}

        <form action="{{ path('app_login') }}" method="post">
            <label for="username">Email:</label>
            <input type="text" id="username" name="_username" value="{{ last_username }}" required>

            <label for="password">Password:</label>
            <input type="password" id="password" name="_password" required>

            {# If you want to control the URL the user is redirected to on success
            <input type="hidden" name="_target_path" value="/account"> #}

            <button type="submit">login</button>
        </form>
    {% endblock %}

.. warning::

    The ``error`` variable passed into the template is an instance
    of :class:`Symfony\\Component\\Security\\Core\\Exception\\AuthenticationException`.
    It may contain sensitive information about the authentication failure.
    *Never* use ``error.message``: use the ``messageKey`` property instead,
    as shown in the example. This message is always safe to display.

The form can look like anything, but it usually follows some conventions:

* The ``<form>`` element sends a ``POST`` request to the ``app_login`` route, since
  that's what you configured as the ``check_path`` under the ``form_login`` key in
  ``security.yaml``;
* The username (or whatever your user's "identifier" is, like an email) field has
  the name ``_username`` and the password field has the name ``_password``.

.. tip::

    Actually, all of this can be configured under the ``form_login`` key. See
    :ref:`reference-security-firewall-form-login` for more details.

.. danger::

    This login form is currently not protected against CSRF attacks. Read
    :ref:`form_login-csrf` on how to protect your login form.

When you submit the form, the security system automatically
reads the ``_username`` and ``_password`` POST parameters, loads the user via
the user provider, checks the user's credentials and either authenticates the
user or sends them back to the login form where the error can be displayed.

To review the whole process:

#. The user tries to access a resource that is protected (e.g. ``/admin``);
#. The firewall initiates the authentication process by redirecting the
   user to the login form (``/login``);
#. The ``/login`` page renders the login form via the route and controller
   created in this example;
#. The user submits the login form to ``/login``;
#. The security system (i.e. the ``FormLoginAuthenticator``) intercepts the
   request, checks the user's submitted credentials, authenticates the user if
   they are correct, and sends the user back to the login form if they are not.

.. seealso::

    You can customize the responses on a successful or failed login
    attempt. See :doc:`/security/form_login`.

.. _form_login-csrf:

CSRF Protection in Login Forms
..............................

`Login CSRF attacks`_ can be prevented using the same technique of adding hidden
CSRF tokens into the login forms. The Security component already provides CSRF
protection, but you need to configure some options before using it.

First, you need to enable CSRF on the form login:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            firewalls:
                secured_area:
                    # ...
                    form_login:
                        # ...
                        enable_csrf: true

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'firewalls' => [
                    'secured_area' => [
                        'form_login' => [
                            'enable_csrf' => true,
                        ],
                    ],
                ],
            ],
        ]);

.. _csrf-login-template:

Then, use the ``csrf_token()`` function in the Twig template to generate a CSRF
token and store it as a hidden field of the form. By default, the HTML field
must be called ``_csrf_token`` and the string used to generate the value must
be ``authenticate``:

.. code-block:: html+twig

    {# templates/login/index.html.twig #}

    {# ... #}
    <form action="{{ path('app_login') }}" method="post">
        {# ... the login fields #}

        <input type="hidden" name="_csrf_token" data-controller="csrf-protection" value="{{ csrf_token('authenticate') }}">

        <button type="submit">login</button>
    </form>

After this, you have protected your login form against CSRF attacks.

.. tip::

    You can change the name of the field by setting ``csrf_parameter`` and change
    the token ID by setting ``csrf_token_id`` in your configuration. See
    :ref:`reference-security-firewall-form-login` for more details.

.. _security-json-login:

JSON Login
~~~~~~~~~~

Some applications provide an API that is secured using tokens. These
applications may use an endpoint that provides these tokens based on a
username (or email) and password. The JSON login authenticator helps you create
this functionality.

Enable the authenticator using the ``json_login`` setting:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            firewalls:
                main:
                    # ...
                    json_login:
                        # api_login is a route we will create below
                        check_path: api_login

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'firewalls' => [
                    'main' => [
                        'json_login' => [
                            // api_login is a route we will create below
                            'check_path' => 'api_login',
                        ],
                    ],
                ],
            ],
        ]);

.. note::

    The ``check_path`` supports URLs and route names (but cannot have
    mandatory wildcards - e.g. ``/login/{foo}`` where ``foo`` has no
    default value).

The authenticator runs when a client requests the ``check_path``. First,
create a controller for this path:

.. code-block:: terminal

    $ php bin/console make:controller --no-template ApiLogin

     created: src/Controller/ApiLoginController.php

.. code-block:: php

    // src/Controller/ApiLoginController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Routing\Attribute\Route;

    class ApiLoginController extends AbstractController
    {
        #[Route('/api/login', name: 'api_login')]
        public function index(): Response
        {
            return $this->json([
                'message' => 'Welcome to your new controller!',
                'path' => 'src/Controller/ApiLoginController.php',
            ]);
        }
    }

This login controller will be called after the authenticator successfully
authenticates the user. You can get the authenticated user, generate a
token (or anything else you need to return) and return the JSON response:

.. code-block:: diff

      // ...
    + use App\Entity\User;
    + use Symfony\Component\Security\Http\Attribute\CurrentUser;

      class ApiLoginController extends AbstractController
      {
    -     #[Route('/api/login', name: 'api_login')]
    +     #[Route('/api/login', name: 'api_login', methods: ['POST'])]
    -     public function index(): Response
    +     public function index(#[CurrentUser] ?User $user): Response
          {
    +         if (null === $user) {
    +             return $this->json([
    +                 'message' => 'missing credentials',
    +             ], Response::HTTP_UNAUTHORIZED);
    +         }
    +
    +         $token = ...; // somehow create an API token for $user
    +
              return $this->json([
    -             'message' => 'Welcome to your new controller!',
    -             'path' => 'src/Controller/ApiLoginController.php',
    +             'user'  => $user->getUserIdentifier(),
    +             'token' => $token,
              ]);
          }
      }

.. note::

    The ``#[CurrentUser]`` can only be used in controller arguments to
    retrieve the authenticated user. In services, you would use
    :method:`Symfony\\Bundle\\SecurityBundle\\Security::getUser`.

To summarize the process:

#. A client (e.g. the front-end) makes a *POST request* with the
   ``Content-Type: application/json`` header to ``/api/login`` with
   ``username`` (even if your identifier is actually an email) and
   ``password`` keys:

   .. code-block:: json

        {
            "username": "dunglas@example.com",
            "password": "MyPassword"
        }
#. The security system intercepts the request, checks the user's submitted
   credentials and authenticates the user. If the credentials are incorrect,
   an HTTP 401 Unauthorized JSON response is returned, otherwise your
   controller is run;
#. Your controller creates the correct response:

   .. code-block:: json

        {
            "user": "dunglas@example.com",
            "token": "45be42..."
        }

.. tip::

    The JSON request format can be configured under the ``json_login`` key.
    See :ref:`reference-security-firewall-json-login` for more details.

.. _security-http_basic:

HTTP Basic
~~~~~~~~~~

`HTTP Basic authentication`_ is a standardized HTTP authentication
framework. It asks for credentials (username and password) using a dialog in
the browser and the HTTP basic authenticator of Symfony will verify these
credentials.

Add the ``http_basic`` key to your firewall to enable HTTP Basic
authentication:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            firewalls:
                main:
                    # ...
                    http_basic:
                        realm: Secured Area

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'firewalls' => [
                    'main' => [
                        'http_basic' => [
                            'realm' => 'Secured Area',
                        ],
                    ],
                ],
            ],
        ]);

Now, whenever an unauthenticated user tries to visit a protected
page, Symfony will inform the browser that it needs to start HTTP basic
authentication (using the ``WWW-Authenticate`` response header). Then, the
authenticator verifies the credentials and authenticates the user.

.. note::

    You cannot use :ref:`log out <security-logging-out>` with the HTTP
    basic authenticator. Even if you log out from Symfony, your browser
    "remembers" your credentials and will send them on every request.

Login Link
~~~~~~~~~~

Login links are a passwordless authentication mechanism. The user will
receive a short-lived link (e.g. via email) which will authenticate them to the
website.

You can learn all about this authenticator in :doc:`/security/login_link`.

Access Tokens
~~~~~~~~~~~~~

Access Tokens are often used in API contexts.
The user receives a token from an authorization server
which authenticates them.

You can learn all about this authenticator in :doc:`/security/access_token`.

OpenID Connect
~~~~~~~~~~~~~~

OpenID Connect delegates the authentication to an identity provider: the user
is redirected to it, authenticates there and comes back to your application
with an authorization code, which Symfony exchanges for tokens to log in the
user.

You can learn all about this authenticator in :doc:`/security/oidc_login`.

.. _security-x509-client-certificates:

X.509 Client Certificates
~~~~~~~~~~~~~~~~~~~~~~~~~

When using client certificates, your web server does all the authentication
itself. The X.509 authenticator provided by Symfony extracts the email from
the "distinguished name" (DN) of the client certificate. Then, it uses this
email as the user identifier in the user provider.

First, configure your web server to enable client certificate verification
and to expose the certificate's DN to the Symfony application:

.. configuration-block::

    .. code-block:: nginx

        server {
            # ...

            ssl_client_certificate /path/to/my-custom-CA.pem;

            # enable client certificate verification
            ssl_verify_client optional;
            ssl_verify_depth 1;

            location / {
                # pass the DN as "SSL_CLIENT_S_DN" to the application
                fastcgi_param SSL_CLIENT_S_DN $ssl_client_s_dn;

                # ...
            }
        }

    .. code-block:: apache

        # ...
        SSLCACertificateFile "/path/to/my-custom-CA.pem"
        SSLVerifyClient optional
        SSLVerifyDepth 1

        # pass the DN to the application
        SSLOptions +StdEnvVars

    .. code-block:: caddy

        tls {
            client_auth {
                mode verify_if_given # check the Caddy documentation for more information
                trusted_ca_cert_file /path/to/my-custom-CA.pem
            }
        }

        route {
            # Other configuration options go here

            php_fastcgi unix//var/run/php/php-fpm.sock {
                env SSL_CLIENT_S_DN {tls_client_subject}

                # Environment variables for other certificate fields that you might need.
                # They are not used by Symfony, but you can use them in your application.
                # See all placeholders: https://caddyserver.com/docs/caddyfile/concepts#placeholders
                env SSL_CLIENT_S_FINGERPRINT {tls_client_fingerprint}
                env SSL_CLIENT_S_CERTIFICATE {tls_client_certificate_der_base64}
                env SSL_CLIENT_S_ISSUER {tls_client_issuer}
                env SSL_CLIENT_S_SERIAL {tls_client_serial}
                env SSL_CLIENT_S_VERSION {tls_version}
            }
        }

Then, enable the X.509 authenticator using ``x509`` on your firewall:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            firewalls:
                main:
                    # ...
                    x509:
                        provider: your_user_provider

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'firewalls' => [
                    'main' => [
                        'x509' => [
                            'provider' => 'your_user_provider',
                        ],
                    ],
                ],
            ],
        ]);

By default, Symfony extracts the email address from the DN in two different
ways:

#. First, it tries the ``SSL_CLIENT_S_DN_Email`` server parameter, which is
   exposed by Apache;
#. If it is not set (e.g. when using Nginx), it uses ``SSL_CLIENT_S_DN`` and
   matches the value following ``emailAddress``.

You can customize the name of some parameters under the ``x509`` key.
See :ref:`the x509 configuration reference <reference-security-firewall-x509>`
for more details.

.. _security-remote-users:

Remote Users
~~~~~~~~~~~~

Besides client certificate authentication, there are more web server
modules that pre-authenticate a user (e.g. Kerberos). The remote user
authenticator provides a basic integration for these services.

These modules often expose the authenticated user in the ``REMOTE_USER``
environment variable. The remote user authenticator uses this value as the
user identifier to load the corresponding user.

Enable remote user authentication using the ``remote_user`` key:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            firewalls:
                main:
                    # ...
                    remote_user:
                        provider: your_user_provider

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'firewalls' => [
                    'main' => [
                        'remote_user' => [
                            'provider' => 'your_user_provider',
                        ],
                    ],
                ],
            ],
        ]);

.. tip::

    You can customize the name of this server variable under the
    ``remote_user`` key. See
    :ref:`the configuration reference <reference-security-firewall-remote-user>`
    for more details.

.. _security-login-throttling:

Limiting Login Attempts
~~~~~~~~~~~~~~~~~~~~~~~

Symfony provides basic protection against `brute force login attacks`_ thanks to
the :doc:`Rate Limiter component </rate_limiter>`. If you haven't used this
component in your application yet, install it before using this feature:

.. code-block:: terminal

    $ composer require symfony/rate-limiter

Then, enable this feature using the ``login_throttling`` setting:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:

            firewalls:
                # ...

                main:
                    # ...

                    # by default, the feature allows 5 login attempts per minute
                    login_throttling: null

                    # configure the maximum login attempts
                    login_throttling:
                        max_attempts: 3          # per minute ...
                        # interval: '15 minutes' # ... or in a custom period

                    # use a custom rate limiter via its service ID
                    login_throttling:
                        limiter: app.my_login_rate_limiter

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'firewalls' => [
                    'main' => [
                        // by default, the feature allows 5 login attempts per minute
                        'login_throttling' => null,

                        // configure the maximum login attempts
                        'login_throttling' => [
                            'max_attempts' => 3, // per minute ...
                            'interval' => '15 minutes', // ... or in a custom period
                        ],

                        // use a custom rate limiter via its service ID
                        'login_throttling' => [
                            'limiter' => 'app.my_login_rate_limiter',
                        ],
                    ],
                ],
            ],
        ]);

.. note::

    The value of the ``interval`` option must be a number followed by any of the
    units accepted by the `PHP date relative formats`_ (e.g. ``3 seconds``,
    ``10 hours``, ``1 day``, etc.)

Internally, Symfony uses the :doc:`Rate Limiter component </rate_limiter>`
which by default uses Symfony's cache to store the previous login attempts.
You can configure the cache pool or provide a
:ref:`custom storage service <rate-limiter-storage>`:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            firewalls:
                main:
                    login_throttling:
                        # use a specific cache pool for storing limiter state
                        cache_pool: 'cache.rate_limiter'
                        # or use a custom storage service (takes precedence over cache_pool)
                        # storage_service: 'app.my_custom_storage'

    .. code-block:: php

        // config/packages/security.php
        use Symfony\Config\SecurityConfig;

        return static function (SecurityConfig $security): void {
            $mainFirewall = $security->firewall('main');

            $mainFirewall->loginThrottling()
                // use a specific cache pool for storing limiter state
                ->cachePool('cache.rate_limiter')
                // or use a custom storage service (takes precedence over cache_pool)
                // ->storageService('app.my_custom_storage')
            ;
        };

Login attempts are limited to ``max_attempts`` (default: 5)
failed requests for ``IP address + username`` and ``5 * max_attempts``
failed requests for ``IP address``. The second limit prevents an attacker
who uses multiple usernames from bypassing the first limit, without
disrupting normal users on big networks (such as offices).

Before using the username in the first limit, Symfony trims and case-folds it,
and removes accents as well as invisible and control characters. This way, all
variants of a username share the same limit. This matters because your user
provider might match those variants to the same user (e.g. because of the
collation of a database column). Removing the accents of precomposed characters
(such as ``é``) requires the ``intl`` PHP extension or the
``symfony/polyfill-intl-normalizer`` package. Folding ``ß`` to ``ss`` requires
the ``mbstring`` PHP extension.

.. tip::

    Limiting the failed login attempts is only one basic protection against
    brute force attacks. The `OWASP Brute Force Attacks`_ guidelines mention
    several other protections that you should consider depending on the
    level of protection required.

If you need a more complex limiting algorithm, create a class that implements
:class:`Symfony\\Component\\HttpFoundation\\RateLimiter\\RequestRateLimiterInterface`
(or use
:class:`Symfony\\Component\\Security\\Http\\RateLimiter\\DefaultLoginRateLimiter`)
and set the ``limiter`` option to its service ID:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        framework:
            rate_limiter:
                # define 2 rate limiters (one for username+IP, the other for IP)
                username_ip_login:
                    policy: token_bucket
                    limit: 5
                    rate: { interval: '5 minutes' }

                ip_login:
                    policy: sliding_window
                    limit: 50
                    interval: '15 minutes'

        services:
            # our custom login rate limiter
            app.login_rate_limiter:
                class: Symfony\Component\Security\Http\RateLimiter\DefaultLoginRateLimiter
                arguments:
                    # globalFactory is the limiter for IP
                    $globalFactory: '@limiter.ip_login'
                    # localFactory is the limiter for username+IP
                    $localFactory: '@limiter.username_ip_login'
                    $secret: '%kernel.secret%'

        security:
            firewalls:
                main:
                    # use a custom rate limiter via its service ID
                    login_throttling:
                        limiter: app.login_rate_limiter

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Symfony\Component\Security\Http\RateLimiter\DefaultLoginRateLimiter;

        return App::config([
            'framework' => [
                'rate_limiter' => [
                    // define 2 rate limiters (one for username+IP, the other for IP)
                    'username_ip_login' => [
                        'policy' => 'token_bucket',
                        'limit' => 5,
                        'rate' => ['interval' => '5 minutes'],
                    ],
                    'ip_login' => [
                        'policy' => 'sliding_window',
                        'limit' => 50,
                        'interval' => '15 minutes',
                    ],
                ],
            ],
            new ServicesConfig(
                services: [
                    // our custom login rate limiter
                    'app.login_rate_limiter' => [
                        'class' => DefaultLoginRateLimiter::class,
                        'arguments' => [
                            // globalFactory is the limiter for IP
                            '$globalFactory' => service('limiter.ip_login'),
                            // localFactory is the limiter for username+IP
                            '$localFactory' => service('limiter.username_ip_login'),
                            // secret is the app secret
                            '$secret' => param('kernel.secret'),
                        ],
                    ],
                ],
            ),
            'security' => [
                'firewalls' => [
                    'main' => [
                        // use a custom rate limiter via its service ID
                        'login_throttling' => [
                            'limiter' => 'app.login_rate_limiter',
                        ],
                    ],
                ],
            ],
        ]);

.. _security-login-timing:

Login Timing and User Enumeration
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A login with an unknown username would fail faster than a login with a wrong
password, because only the second one hashes the password. Attackers could
measure this difference to find out which usernames exist in your application.
That's why, when the user doesn't exist, Symfony hashes the submitted password
anyway, with the :ref:`password hasher <security-encoding-user-password>`
configured for your user class, so both logins take about the same time.
Symfony does the same for users who have no password and for users who your
:doc:`user checker </security/user_checkers>` rejects before checking the
password (e.g. users with a disabled account).

This applies to form login, JSON login, HTTP basic authentication and
:doc:`custom authenticators </security/custom_authenticator>` that use password
credentials. Symfony doesn't hash the password in the following cases:

* when using :doc:`LDAP authentication </security/ldap>`, because the LDAP
  server checks the password, unless you enable the
  :ref:`ldap_users_only <security-ldap-users-only>` option;
* when your user class has no password hasher configured;
* when the :ref:`expose_security_errors <reference-security-expose-security-errors>`
  option is set to ``'all'``, because error messages already reveal whether the
  user exists.

For users rejected by the user checker, Symfony only hashes the password when
``expose_security_errors`` is set to ``'none'``, its default value.

This removes the biggest timing difference, but other steps, such as loading
the user, can still take a different amount of time.
:ref:`Login throttling <security-login-throttling>` runs before this hashing and
remains the main protection against password guessing.

.. versionadded:: 8.2

    This login timing protection was introduced in Symfony 8.2.

Customize Successful and Failed Authentication Behavior
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you want to customize how the successful or failed authentication process is
handled, you don't have to overwrite the respective listeners globally. Instead,
you can set custom success and failure handlers by implementing the
:class:`Symfony\\Component\\Security\\Http\\Authentication\\AuthenticationSuccessHandlerInterface`
or the
:class:`Symfony\\Component\\Security\\Http\\Authentication\\AuthenticationFailureHandlerInterface`.

Read :ref:`how to customize your success handler <login-link_customize-success-handler>`
for more information about this.

The services configured in the ``success_handler`` and ``failure_handler``
options can be :doc:`decorated </service_container/decoration>` (e.g. to add
some logic to a handler provided by a bundle). Right before calling a handler,
Symfony passes it the authenticator options with its ``setOptions()`` method
and, for success handlers, the firewall name with its ``setFirewallName()``
method. These methods aren't part of the handler interfaces, so Symfony only
calls them when they exist. That's why your decorator must define them and
forward the calls to the decorated handler::

    // src/Security/Authentication/AuditAuthenticationSuccessHandler.php
    namespace App\Security\Authentication;

    use Symfony\Component\DependencyInjection\Attribute\AsDecorator;
    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Security\Core\Authentication\Token\TokenInterface;
    use Symfony\Component\Security\Http\Authentication\AuthenticationSuccessHandlerInterface;

    #[AsDecorator('acme_security.authentication_success_handler')]
    class AuditAuthenticationSuccessHandler implements AuthenticationSuccessHandlerInterface
    {
        public function __construct(
            private AuthenticationSuccessHandlerInterface $handler,
        ) {
        }

        // without these methods, the decorated handler doesn't receive the options
        // and firewall name; e.g. if it extends DefaultAuthenticationSuccessHandler,
        // it ignores the target path stored in the session and redirects to "/"
        public function setOptions(array $options): void
        {
            if (method_exists($this->handler, 'setOptions')) {
                $this->handler->setOptions($options);
            }
        }

        public function setFirewallName(string $firewallName): void
        {
            if (method_exists($this->handler, 'setFirewallName')) {
                $this->handler->setFirewallName($firewallName);
            }
        }

        public function onAuthenticationSuccess(Request $request, TokenInterface $token): ?Response
        {
            // ... e.g. log the successful login

            return $this->handler->onAuthenticationSuccess($request, $token);
        }
    }

Decorators of failure handlers only need to forward the ``setOptions()`` call.

.. versionadded:: 8.2

    Support for decorating custom authentication success and failure handlers
    was introduced in Symfony 8.2.

Login Programmatically
----------------------

You can log in a user programmatically using the ``login()`` method of the
:class:`Symfony\\Bundle\\SecurityBundle\\Security` helper::

    // src/Controller/SecurityController.php
    namespace App\Controller;

    use App\Security\Authenticator\ExampleAuthenticator;
    use Symfony\Bundle\SecurityBundle\Security;
    use Symfony\Component\Security\Http\Authenticator\Passport\Badge\RememberMeBadge;

    class SecurityController
    {
        public function someAction(Security $security): Response
        {
            // get the user to be authenticated
            $user = ...;

            // log the user in on the current firewall
            $security->login($user);

            // if the firewall has more than one authenticator, you must pass it explicitly
            // by using the name of built-in authenticators...
            $security->login($user, 'form_login');
            // ...or the service id of custom authenticators
            $security->login($user, ExampleAuthenticator::class);

            // you can also log in on a different firewall...
            $security->login($user, 'form_login', 'other_firewall');

            // ... add badges...
            $security->login($user, 'form_login', 'other_firewall', [new RememberMeBadge()->enable()]);

            // ... and also add passport attributes
            $security->login($user, 'form_login', 'other_firewall', [new RememberMeBadge()->enable()], ['referer' => 'https://oauth.example.com']);

            // use the redirection logic applied to regular login
            $redirectResponse = $security->login($user);
            return $redirectResponse;

            // or use a custom redirection logic (e.g. redirect users to their account page)
            // return new RedirectResponse('...');
        }
    }

.. _security-logging-out:

Logging Out
-----------

To enable logging out, activate the ``logout`` config parameter under your firewall:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            firewalls:
                main:
                    # ...
                    logout:
                        path: /logout

                        # where to redirect after logout
                        # target: app_any_route

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'firewalls' => [
                    'main' => [
                        'logout' => [
                            'path' => '/logout',

                            // where to redirect after logout
                            // 'target' => 'app_any_route',
                        ],
                    ],
                ],
            ],
        ]);

Symfony will then un-authenticate users navigating to the configured ``path``,
and redirect them to the configured ``target``.

.. tip::

    If you need to reference the logout path, you can use the ``_logout_<firewallname>``
    route name (e.g. ``_logout_main``).

If your project does not use :ref:`Symfony Flex <symfony-flex>`, import the
security route loader in your routes. It defines the logout routes and the other
routes that your firewalls need:

.. configuration-block::

    .. code-block:: yaml

        # config/routes/security.yaml
        _security:
            resource: security.route_loader
            type: service

    .. code-block:: php

        // config/routes/security.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return Routes::config([
            '_security' => [
                'resource' => 'security.route_loader',
                'type' => 'service',
            ],
        ]);

This loader also defines the routes needed by other authenticators, such as
:doc:`OpenID Connect login </security/oidc_login>` and the
:doc:`access token authenticator </security/access_token>`, so you only need
this one import.

.. versionadded:: 8.2

    The ``security.route_loader`` service was introduced in Symfony 8.2.

.. deprecated:: 8.2

    The ``security.route_loader.logout`` service was deprecated in Symfony 8.2
    in favor of ``security.route_loader``.

.. _security-logout-form:

Logging Out with a Form
~~~~~~~~~~~~~~~~~~~~~~~

A logout link is a ``GET`` request, which browsers, crawlers, corporate proxies
and link-preview bots follow on their own, logging users out without them asking
for it. Restricting the logout route to ``POST`` prevents this.

Declare the route yourself, with the methods you want to allow, and point the
``path`` option at it by name. Otherwise the route generated from the ``path``
option accepts every method, and the ``GET`` remains available:

.. configuration-block::

    .. code-block:: yaml

        # config/routes.yaml
        app_logout:
            path: /logout
            methods: [POST]

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return Routes::config([
            'app_logout' => [
                'path' => '/logout',
                'methods' => ['POST'],
            ],
        ]);

Then point the ``path`` option at that route:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            firewalls:
                main:
                    # ...
                    logout:
                        path: app_logout

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'firewalls' => [
                    'main' => [
                        'logout' => [
                            'path' => 'app_logout',
                        ],
                    ],
                ],
            ],
        ]);

The ``logout_button()`` Twig function renders a form with a button that sends
the logout request with ``POST``:

.. code-block:: twig

    {{ logout_button() }}

    {# the label of the button defaults to "Log out" #}
    {{ logout_button('Sign out') }}

    {# add HTML attributes to the button and to the form #}
    {{ logout_button(attr: {class: 'btn-link'}, formAttr: {class: 'd-inline'}) }}

When the firewall sets :ref:`enable_csrf <reference-security-logout-csrf>`, the
form also contains a CSRF token. The name of its field comes from the
``csrf_parameter`` option and the token comes from the firewall's
``csrf_token_manager``, so you don't have to add anything to the template. The
second argument of the function is the same optional firewall key that
``logout_path()`` takes.

To write the HTML of the form yourself, use the ``logout_form()`` function. It
returns the ``action`` and the hidden ``fields`` of the form:

.. code-block:: html+twig

    {% set logout = logout_form() %}

    <form method="post" action="{{ logout.action }}">
        {% for name, value in logout.fields %}
            <input type="hidden" name="{{ name }}" value="{{ value }}">
        {% endfor %}

        <button>Log out</button>
    </form>

.. note::

    ``logout_path()`` and ``logout_url()`` are unchanged and still suit a link
    on a route that accepts ``GET``. When CSRF protection is enabled they carry
    the token in the query string, which a form sends as a hidden field instead.

.. versionadded:: 8.2

    The ``logout_button()`` and ``logout_form()`` functions were introduced in
    Symfony 8.2.

.. _security-logout-without-redirect:

Building the Logout Response Yourself
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Set the ``target`` option to ``null`` to disable the redirection. Symfony still
un-authenticates the user, but it lets the request continue, so you can return
any response you want.

In this case, the ``path`` option must reference one of your own routes, because
Symfony needs a controller to build the response. This is convenient when logging
out from an API, where the logout response is defined next to the login one:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            firewalls:
                main:
                    json_login:
                        check_path: app_login
                    logout:
                        path: app_logout
                        target: null

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'firewalls' => [
                    'main' => [
                        'json_login' => [
                            'check_path' => 'app_login',
                        ],
                        'logout' => [
                            'path' => 'app_logout',
                            'target' => null,
                        ],
                    ],
                ],
            ],
        ]);

Then, return the response from the controller of the logout route::

    // src/Controller/AuthController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\JsonResponse;
    use Symfony\Component\Routing\Attribute\Route;

    class AuthController extends AbstractController
    {
        #[Route('/logout', name: 'app_logout')]
        public function logout(): JsonResponse
        {
            return $this->json(null);
        }
    }

.. warning::

    When ``target`` is ``null``, no response is set on the
    :class:`Symfony\\Component\\Security\\Http\\Event\\LogoutEvent`, so the other
    logout listeners cannot modify it.

.. versionadded:: 8.2

    The support for the ``null`` value of the ``target`` option was introduced
    in Symfony 8.2.

Logout Programmatically
~~~~~~~~~~~~~~~~~~~~~~~

You can log out the user programmatically using the ``logout()`` method of the
:class:`Symfony\\Bundle\\SecurityBundle\\Security` helper::

    // src/Controller/SecurityController.php
    namespace App\Controller;

    use Symfony\Bundle\SecurityBundle\Security;

    class SecurityController
    {
        public function someAction(Security $security): Response
        {
            // log out the user on the current firewall
            $response = $security->logout();

            // you can also disable the CSRF protection
            $response = $security->logout(false);

            // ... return $response (if set) or e.g. redirect to the homepage
        }
    }

The user will be logged out from the firewall of the request. If the request is
not behind a firewall, a ``\LogicException`` will be thrown.

Customizing Logout
~~~~~~~~~~~~~~~~~~

In some cases you need to run extra logic upon logout (e.g. invalidate
some tokens) or want to customize what happens after a logout. During
logout, a :class:`Symfony\\Component\\Security\\Http\\Event\\LogoutEvent`
is dispatched. Register an :doc:`event listener or subscriber </event_dispatcher>`
to execute custom logic::

    // src/EventListener/LogoutSubscriber.php
    namespace App\EventListener;

    use Symfony\Component\EventDispatcher\EventSubscriberInterface;
    use Symfony\Component\HttpFoundation\RedirectResponse;
    use Symfony\Component\Routing\Generator\UrlGeneratorInterface;
    use Symfony\Component\Security\Http\Event\LogoutEvent;

    class LogoutSubscriber implements EventSubscriberInterface
    {
        public function __construct(
            private UrlGeneratorInterface $urlGenerator
        ) {
        }

        public static function getSubscribedEvents(): array
        {
            return [LogoutEvent::class => 'onLogout'];
        }

        public function onLogout(LogoutEvent $event): void
        {
            // get the security token of the session that is about to be logged out
            $token = $event->getToken();

            // get the current request
            $request = $event->getRequest();

            // get the current response, if it is already set by another listener
            $response = $event->getResponse();

            // configure a custom logout response to the homepage
            $response = new RedirectResponse(
                $this->urlGenerator->generate('homepage'),
                RedirectResponse::HTTP_SEE_OTHER
            );
            $event->setResponse($response);
        }
    }

Customizing Logout Path
~~~~~~~~~~~~~~~~~~~~~~~

Another option is to configure ``path`` as a route name. This can be useful
if you want logout URIs to be dynamic (e.g. translated according to the
current locale). In that case, you have to create this route yourself:

.. configuration-block::

    .. code-block:: yaml

        # config/routes.yaml
        app_logout:
            path:
                en: /logout
                fr: /deconnexion
            methods: GET

    .. code-block:: php

        // config/routes.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return Routes::config([
            'app_logout' => [
                'path' => [
                    'en' => '/logout',
                    'fr' => '/deconnexion',
                ],
                'methods' => ['GET'],
            ],
        ]);

Then, pass the route name to the ``path`` option:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            firewalls:
                main:
                    # ...
                    logout:
                        path: app_logout

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\Routing\Loader\Configurator;

        return [
            Routes::config([
                'firewalls' => [
                    'main' => [
                        'logout' => [
                            'path' => 'app_logout',
                        ],
                    ],
                ],
            ]),
        ];

.. _retrieving-the-user-object:

Fetching the User Object
------------------------

Fetching the User from a Controller
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To get the authenticated user in a :doc:`controller </controller>`, add a
``#[CurrentUser]`` attribute to a controller argument typed with a class
representing your users (commonly ``User``). Make the argument nullable to allow
anonymous access, or non-nullable to automatically deny access when no user is
authenticated (Symfony will throw a ``403`` error).

The ``getUser()`` shortcut from the base controller also works, but ``#[CurrentUser]``
is preferred because it provides proper type-hinting without a ``@var`` annotation,
works in any controller (not only those extending ``AbstractController``), and
makes the dependency on the authenticated user explicit in the method signature:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/ProfileController.php
        namespace App\Controller;

        use App\Entity\User;
        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\Security\Http\Attribute\CurrentUser;

        class ProfileController
        {
            // usually you'll want to make sure the user is authenticated first,
            // see "Authorization" below
            #[IsGranted('IS_AUTHENTICATED_FULLY')]
            public function index(#[CurrentUser] User $user): Response
            {
                // ... call here any methods you've added to your User class
                return new Response('Well hi there '.$user->getFirstName());
            }
        }

    .. code-block:: php

        // src/Controller/ProfileController.php
        namespace App\Controller;

        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;

        class ProfileController extends AbstractController
        {
            public function index(): Response
            {
                // usually you'll want to make sure the user is authenticated first,
                // see "Authorization" below
                $this->denyAccessUnlessGranted('IS_AUTHENTICATED_FULLY');

                /** @var \App\Entity\User $user */
                $user = $this->getUser();

                // ... call here any methods you've added to your User class
                return new Response('Well hi there '.$user->getFirstName());
            }
        }

.. tip::

    You can apply the ``#[CurrentUser]`` attribute to a union of different user classes::

        #[CurrentUser] Admin|Customer|User $user

Fetching the User from a Service
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you need to get the logged-in user from a service, use the
:class:`Symfony\\Bundle\\SecurityBundle\\Security` service::

    // src/Service/ExampleService.php
    // ...

    use Symfony\Bundle\SecurityBundle\Security;

    class ExampleService
    {
        // avoid calling getUser() in the constructor: auth may not
        // be complete yet. Instead, inject the entire Security object.
        public function __construct(
            private Security $security,
        ){
        }

        public function someMethod(): void
        {
            // returns User object or null if not authenticated
            $user = $this->security->getUser();

            // ...
        }
    }

Fetch the User in a Template
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

In a Twig template, the user object is available via the ``app.user`` variable
thanks to the :ref:`Twig global app variable <twig-app-variable>`:

.. code-block:: html+twig

    {% if is_granted('IS_AUTHENTICATED_FULLY') %}
        <p>Email: {{ app.user.email }}</p>
    {% endif %}

.. _denying-access-roles-and-other-authorization:
.. _security-access-control:

Access Control (Authorization)
------------------------------

Users can now log in to your app using your login form. Great! Now, you need to learn
how to deny access and work with the User object. This is called **authorization**,
and its job is to decide if a user can access some resource (a URL, a model object,
a method call, ...).

The process of authorization has two different sides:

#. The user receives a specific role when logging in (e.g. ``ROLE_ADMIN``).
#. You add code so that a resource (e.g. URL, controller) requires a specific
   "attribute" (e.g. a role like ``ROLE_ADMIN``) in order to be accessed.

Roles
~~~~~

When a user logs in, Symfony calls the ``getRoles()`` method on your ``User``
object to determine which roles this user has. In the ``User`` class that
was generated earlier, the roles are an array that's stored in the
database and every user is *always* given at least one role: ``ROLE_USER``::

    // src/Entity/User.php

    // ...
    class User implements UserInterface, PasswordAuthenticatedUserInterface
    {
        /**
         * @var list<string> The user roles
         */
        #[ORM\Column]
        private array $roles = [];

        // ...
        public function getRoles(): array
        {
            $roles = $this->roles;
            // guarantee every user at least has ROLE_USER
            $roles[] = 'ROLE_USER';

            return array_unique($roles);
        }
    }

This is a nice default, but you can use *any* logic to determine which roles
a user should have. The only rule is that every role **must start with** the
``ROLE_`` prefix - otherwise, things won't work as expected. Other than that,
a role is only a string and you can invent any role you need (e.g. ``ROLE_PRODUCT_ADMIN``).

You'll use these roles next to grant access to specific sections of your site.

.. _security-role-hierarchy:

Hierarchical Roles
..................

Instead of giving many roles to each user, you can define role inheritance
rules by creating a role hierarchy:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            role_hierarchy:
                ROLE_ADMIN:       ROLE_USER
                ROLE_SUPER_ADMIN: [ROLE_ADMIN, ROLE_ALLOWED_TO_SWITCH]

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'role_hierarchy' => [
                    'ROLE_ADMIN' => ['ROLE_USER'],
                    'ROLE_SUPER_ADMIN' => ['ROLE_ADMIN', 'ROLE_ALLOWED_TO_SWITCH'],
                ],
            ],
        ]);

Users with the ``ROLE_ADMIN`` role will also have the ``ROLE_USER`` role.
Users with ``ROLE_SUPER_ADMIN`` will automatically have ``ROLE_ADMIN``,
``ROLE_ALLOWED_TO_SWITCH`` and ``ROLE_USER`` (inherited from
``ROLE_ADMIN``).

.. warning::

    For role hierarchy to work, do not use ``$user->getRoles()`` manually.
    For example, in a controller extending from the :ref:`base controller <the-base-controller-class-services>`::

        // BAD - $user->getRoles() will not know about the role hierarchy
        $hasAccess = in_array('ROLE_ADMIN', $user->getRoles());

        // GOOD - use of the normal security methods
        $hasAccess = $this->isGranted('ROLE_ADMIN');
        $this->denyAccessUnlessGranted('ROLE_ADMIN');

.. note::

    The ``role_hierarchy`` values are static - you can't, for example, store the
    role hierarchy in a database. If you need that, create a custom
    :doc:`security voter </security/voters>` that looks for the user roles
    in the database.

If several roles share the same parents, use the ``*`` placeholder character
instead of listing each role:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            role_hierarchy:
                ROLE_*: ROLE_USER
                ROLE_*_MODERATOR: ROLE_MODERATOR

                ROLE_BLOG_*: ROLE_BLOG_READER
                ROLE_BLOG_MODERATOR: [ROLE_BLOG_DELETE_POST, ROLE_BLOG_LOCK_POST]

                ROLE_SHOP_*: ROLE_SHOP_USER
                ROLE_SHOP_MODERATOR: [ROLE_SHOP_DELETE_ITEM, ROLE_SHOP_DELETE_REVIEW]

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                // ...

                'role_hierarchy' => [
                    'ROLE_*' => ['ROLE_USER'],
                    'ROLE_*_MODERATOR' => ['ROLE_MODERATOR'],

                    'ROLE_BLOG_*' => ['ROLE_BLOG_READER'],
                    'ROLE_BLOG_MODERATOR' => [
                        'ROLE_BLOG_DELETE_POST',
                        'ROLE_BLOG_LOCK_POST',
                    ],

                    'ROLE_SHOP_*' => ['ROLE_SHOP_USER'],
                    'ROLE_SHOP_MODERATOR' => [
                        'ROLE_SHOP_DELETE_ITEM',
                        'ROLE_SHOP_DELETE_REVIEW',
                    ],
                ],
            ],
        ]);

With this configuration:

* Having any role grants ``ROLE_USER``;
* All moderators have ``ROLE_MODERATOR``;
* Anyone with a ``ROLE_BLOG_*`` role can access the blog;
* Anyone with a ``ROLE_SHOP_*`` role can access the shop.

Even if a role is not explicitly defined in the hierarchy, if it's matched by a
placeholder it inherits the roles of that placeholder:

* Users with ``ROLE_BLOG_ADMIN`` will also have ``ROLE_BLOG_READER``;
* Users with ``ROLE_NEWS_MODERATOR`` will also have ``ROLE_MODERATOR``.

.. warning::

    The ``*`` placeholder character can only be used after a ``_`` and before
    a ``_`` or the end of the role name. That means role names like
    ``ROLE_BLOG*`` and ``ROLE_*BLOG`` are not considered valid placeholders.

.. versionadded:: 8.2

    The placeholder syntax was introduced in Symfony 8.2.

To inspect the resulting hierarchy, run the ``debug:roles`` command:

.. code-block:: terminal

    # displays the whole role hierarchy
    $ php bin/console debug:roles

    # displays the roles that the given roles reach
    $ php bin/console debug:roles ROLE_USER

    # displays the reachable roles as an inheritance tree instead of a flat list
    $ php bin/console debug:roles ROLE_USER --tree

.. versionadded:: 8.2

    The ``debug:roles`` command was introduced in Symfony 8.2.

.. tip::

    To help debug your role hierarchy, you can generate a visual representation
    of it as an SVG or PNG image. First, install the free and open-source
    `Mermaid CLI`_, which provides the ``mmdc`` command, and then run:

    .. code-block:: terminal

        # the mermaid format always dumps the whole role hierarchy
        # (it doesn't accept role names as arguments)
        $ php bin/console debug:roles --format=mermaid | mmdc -o roles.svg

        # change the orientation of the graph (TB, TD, BT, RL or LR; default: TB)
        $ php bin/console debug:roles --format=mermaid --direction=LR | mmdc -o roles.svg

    You can then open the ``roles.svg`` file to see the generated graph.

.. deprecated:: 8.2

    The ``debug:security:role-hierarchy`` command was deprecated in Symfony 8.2.
    Use the ``debug:roles --format=mermaid`` command instead.

Programmatic Access to Role Hierarchy
"""""""""""""""""""""""""""""""""""""

You can inject the :class:`Symfony\\Component\\Security\\Core\\Role\\RoleHierarchyInterface`
service to programmatically access the role hierarchy. This is useful when you need
to retrieve all reachable roles (child roles) or parent roles for a given set of roles::

    use Symfony\Component\Security\Core\Role\RoleHierarchyInterface;

    class RoleService
    {
        public function __construct(
            private RoleHierarchyInterface $roleHierarchy,
        ) {
        }

        public function getAccessibleRoles(array $roles): array
        {
            // get all child roles (roles that are inherited by the given roles)
            // e.g., ['ROLE_ADMIN'] returns ['ROLE_ADMIN', 'ROLE_USER']
            return $this->roleHierarchy->getReachableRoleNames($roles);
        }

        public function getParentRoles(array $roles): array
        {
            // get all parent roles (roles that inherit the given roles)
            // e.g., ['ROLE_USER'] returns ['ROLE_USER', 'ROLE_ADMIN', 'ROLE_SUPER_ADMIN']
            return $this->roleHierarchy->getParentRoleNames($roles);
        }
    }

.. versionadded:: 8.1

    The ``getParentRoleNames()`` method was introduced in Symfony 8.1.

.. _security-role-authorization:

Add Code to Deny Access
~~~~~~~~~~~~~~~~~~~~~~~

There are **two** ways to deny access to something:

#. :ref:`access_control in security.yaml <security-authorization-access-control>`
   allows you to protect URL patterns (e.g. ``/admin/*``). Simpler, but less flexible;

#. :ref:`in your controller (or other code) <security-securing-controller>`.

.. _security-authorization-access-control:

Securing URL patterns (access_control)
......................................

The most basic way to secure part of your app is to secure an entire URL pattern
in ``security.yaml``. For example, to require ``ROLE_ADMIN`` for all URLs that
start with ``/admin``, you can:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            firewalls:
                # ...
                main:
                    # ...

            access_control:
                # require ROLE_ADMIN for /admin*
                - { path: '^/admin', roles: ROLE_ADMIN }

                # the 'path' value can be any valid regular expression
                # (this one will match URLs like /api/post/7298 and /api/comment/528491)
                - { path: ^/api/(post|comment)/\d+$, roles: ROLE_USER }

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'firewalls' => [
                    'main' => [
                        // ...
                    ],
                ],
                'access_control' => [
                    // require ROLE_ADMIN for /admin*
                    ['path' => '^/admin', 'roles' => 'ROLE_ADMIN'],

                    // the 'path' value can be any valid regular expression
                    // (this one will match URLs like /api/post/7298 and /api/comment/528491)
                    ['path' => '^/api/(post|comment)/\d+$', 'roles' => 'ROLE_USER'],
                ],
            ],
        ]);

You can define as many URL patterns as you need - each is a regular expression.
**BUT**, only **one** will be matched per request: Symfony starts at the top of
the list and stops when it finds the first match:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...

            access_control:
                # matches /admin/users/*
                - { path: '^/admin/users', roles: ROLE_SUPER_ADMIN }

                # matches /admin/* except for anything matching the above rule
                - { path: '^/admin', roles: ROLE_ADMIN }

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                // ...

                'access_control' => [
                    // matches /admin/users/*
                    ['path' => '^/admin/users', 'roles' => 'ROLE_SUPER_ADMIN'],

                    // matches /admin/* except for anything matching the above rule
                    ['path' => '^/admin', 'roles' => 'ROLE_ADMIN'],
                ],
            ],
        ]);

Prepending the path with ``^`` means that only URLs *beginning* with the
pattern are matched. For example, a path of ``/admin`` (without the ``^``)
would match ``/admin/foo`` but would also match URLs like ``/foo/admin``.

Each ``access_control`` can also match on IP address, hostname and HTTP methods.
It can also be used to redirect a user to the ``https`` version of a URL pattern.
For more complex needs, you can also use a service implementing ``RequestMatcherInterface``.

See :doc:`/security/access_control`.

.. _security-securing-controller:

Securing Controllers and Other Code
...................................

You can deny access from inside a controller::

    // src/Controller/AdminController.php
    // ...

    public function adminDashboard(): Response
    {
        $this->denyAccessUnlessGranted('ROLE_ADMIN');

        // or add an optional message - seen by developers
        $this->denyAccessUnlessGranted('ROLE_ADMIN', null, 'User tried to access a page without having ROLE_ADMIN');
    }

If access is not granted, a special
:class:`Symfony\\Component\\Security\\Core\\Exception\\AccessDeniedException`
is thrown and no more code in your controller is called. Then, one of two things
will happen:

1) If the user isn't logged in yet, they will be asked to log in (e.g. redirected
   to the login page).

2) If the user *is* logged in, but does *not* have the ``ROLE_ADMIN`` role, they'll
   be shown the 403 access denied page (which you can
   :ref:`customize <controller-error-pages-by-status-code>`).

To customize both responses for a firewall, read
:doc:`how to customize access denied responses </security/access_denied_handler>`.

.. _security-securing-controller-annotations:
.. _security-securing-controller-attributes:

Another way to secure one or more controller actions is to use the ``#[IsGranted]`` attribute.
In the following example, all controller actions will require the
``ROLE_ADMIN`` permission, except for ``adminDashboard()``, which will require
the ``ROLE_SUPER_ADMIN`` permission:

.. code-block:: php-attributes

    // src/Controller/AdminController.php
    // ...

    use Symfony\Component\Security\Http\Attribute\IsGranted;

    #[IsGranted('ROLE_ADMIN')]
    class AdminController extends AbstractController
    {
        // Optionally, you can set a custom message that will be displayed to the user
        #[IsGranted('ROLE_SUPER_ADMIN', message: 'You are not allowed to access the admin dashboard.')]
        public function adminDashboard(): Response
        {
            // ...
        }
    }

You can pass any controller argument as the voter subject by referencing its name.
Symfony resolves it automatically from the controller method signature:

.. code-block:: php-attributes

    // src/Controller/PostController.php
    // ...

    use App\Entity\Post;
    use Symfony\Component\Security\Http\Attribute\IsGranted;

    class PostController extends AbstractController
    {
        #[Route('/posts/{id}/edit', name: 'post_edit')]
        // 'post' refers to the $post parameter of the controller method
        #[IsGranted('edit', 'post')]
        public function edit(Post $post): Response
        {
            // ...
        }
    }

For rules that are too simple to need a voter, ``#[IsGranted]`` also accepts
:doc:`security expressions and closures </security/expressions>`.

If the subject is an argument that uses ``#[MapRequestPayload]``,
``#[MapQueryString]`` or ``#[MapUploadedFile]``, Symfony maps and validates
that argument before calling the voter, so the voter receives the mapped value:

.. code-block:: php-attributes

    // src/Controller/PostController.php
    // ...

    use App\Dto\PostDto;
    use Symfony\Component\HttpKernel\Attribute\MapRequestPayload;
    use Symfony\Component\Security\Http\Attribute\IsGranted;

    class PostController extends AbstractController
    {
        #[Route('/posts', name: 'post_create', methods: ['POST'])]
        // denies anonymous users before the request payload is decoded
        #[IsGranted('IS_AUTHENTICATED')]
        // maps and validates $post (an invalid payload returns a 422 response
        // by default) and then calls the voter with the PostDto object
        #[IsGranted('POST_CREATE', 'post')]
        public function create(#[MapRequestPayload] PostDto $post): Response
        {
            // ...
        }
    }

Access checks run in the order of their attributes. Symfony maps the argument
only when a check needs it, which happens when the check subject is the
argument name, a closure or an expression that uses ``args``.

.. versionadded:: 8.2

    Passing ``#[MapRequestPayload]``, ``#[MapQueryString]`` and
    ``#[MapUploadedFile]`` arguments as the voter subject was introduced in
    Symfony 8.2.

If you want to use a custom status code instead of the default one (which
is 403), this can be done by setting the ``statusCode`` argument::

    // src/Controller/AdminController.php
    // ...

    use Symfony\Component\Security\Http\Attribute\IsGranted;

    #[IsGranted('ROLE_ADMIN', statusCode: 423)]
    class AdminController extends AbstractController
    {
        // ...
    }

The exception thrown is the :class:`Symfony\\Component\\HttpKernel\\Exception\\HttpException`
subclass that matches the given status code. For example, the code above throws a
:class:`Symfony\\Component\\HttpKernel\\Exception\\LockedHttpException` and
``statusCode: 404`` throws a :class:`Symfony\\Component\\HttpKernel\\Exception\\NotFoundHttpException`.
This works for the most common status codes (400, 403, 404, 423, 429, 503, etc.).
Check out the `HttpKernel Exception namespace`_ for the full list of exceptions.
Status codes without a dedicated exception class throw the generic ``HttpException``.

.. versionadded:: 8.2

    Support for throwing the ``HttpException`` subclass that matches the status
    code was introduced in Symfony 8.2. Previously, the generic ``HttpException``
    was always thrown. Existing ``catch (HttpException $e)`` blocks and ``instanceof``
    checks keep working, because the thrown exception is a subclass of it.

You can also set the internal exception code of the
:class:`Symfony\\Component\\Security\\Core\\Exception\\AccessDeniedException`
that is thrown with the ``exceptionCode`` argument::

    // src/Controller/AdminController.php
    // ...

    use Symfony\Component\Security\Http\Attribute\IsGranted;

    #[IsGranted('ROLE_ADMIN', statusCode: 403, exceptionCode: 10010)]
    class AdminController extends AbstractController
    {
        // ...
    }

You can also extend the ``IsGranted`` attribute to create meaningful shortcuts::

    // src/Security/Attribute/IsAdmin.php
    // ...

    use Symfony\Component\Security\Http\Attribute\IsGranted;

    class IsAdmin extends IsGranted
    {
        public function __construct()
        {
            return parent::__construct('ROLE_ADMIN');
        }
    }

You can restrict access validation to specific HTTP methods
by using the ``methods`` argument::

    // src/Controller/AdminController.php
    // ...

    use Symfony\Component\Security\Http\Attribute\IsGranted;

    #[IsGranted('ROLE_ADMIN', methods: 'POST')]
    class AdminController extends AbstractController
    {
        // You can also specify an array of methods
        #[IsGranted('ROLE_SUPER_ADMIN', methods: ['GET', 'PUT'])]
        public function adminDashboard(): Response
        {
            // ...
        }
    }

.. _security-template:

Access Control in Templates
...........................

If you want to check if the current user has a certain role, you can use
the built-in ``is_granted()`` helper function in any Twig template:

.. code-block:: html+twig

    {% if is_granted('ROLE_ADMIN') %}
        <a href="...">Delete</a>
    {% endif %}

.. _security-isgranted:

Similarly, if you want to check if a specific user has a certain role, you can use
the built-in ``is_granted_for_user()`` helper function:

.. code-block:: html+twig

    {% if is_granted_for_user(user, 'ROLE_ADMIN') %}
        <a href="...">Delete</a>
    {% endif %}

Pass ``null`` instead of a user to check what an anonymous user (i.e. someone
who is not logged in) is allowed to do. Symfony votes on the attribute with a
token that has no user and no roles, which is exactly what your voters see
during a request made by an anonymous user.

This is useful when the current user is logged in but you need to know what
other visitors can see. For example, to show a "public" label to an editor
if the post is visible to anyone:

.. code-block:: html+twig

    {% if is_granted_for_user(null, 'view', post) %}
        <span class="badge">Public</span>
    {% endif %}

.. versionadded:: 8.2

    Support for passing ``null`` as the user was introduced in Symfony 8.2.

Symfony also provides the ``access_decision()`` and ``access_decision_for_user()``
Twig functions to check authorization and to retrieve the reasons for denying
permission in :ref:`your custom security voters <creating-the-custom-voter>`:

.. code-block:: html+twig

    {% set voter_decision = access_decision('post_edit', post) %}
    {% if voter_decision.isGranted %}
        {# ... #}
    {% else %}
        {# before showing voter messages to end users, make sure it's safe to do so #}
        <p>{{ voter_decision.message }}</p>
    {% endif %}

    {% set voter_decision = access_decision_for_user(anotherUser, 'post_edit', post) %}
    {% if voter_decision.isGranted %}
        {# ... #}
    {% else %}
        <p>The {{ anotherUser.name }} user doesn't have sufficient permission:</p>
        {# before showing voter messages to end users, make sure it's safe to do so #}
        <p>{{ voter_decision.message }}</p>
    {% endif %}

.. _security-isgrantedforuser:

Securing Other Services
.......................

You can check access *anywhere* in your code by injecting the ``Security``
service. For example, suppose you have a ``SalesReportManager`` service and you
want to include extra details only for users that have a ``ROLE_SALES_ADMIN`` role:

.. code-block:: diff

      // src/SalesReport/SalesReportManager.php

      // ...
      use Symfony\Component\Security\Core\Exception\AccessDeniedException;
    + use Symfony\Bundle\SecurityBundle\Security;

      class SalesReportManager
      {
    +     public function __construct(
    +         private Security $security,
    +     ) {
    +     }

          public function generateReport(): void
          {
              $salesData = [];

    +         if ($this->security->isGranted('ROLE_SALES_ADMIN')) {
    +             $salesData['top_secret_numbers'] = rand();
    +         }

              // ...
          }

          // ...
      }


.. tip::

    The ``isGranted()`` method checks authorization for the currently logged-in user.
    If you need to check authorization for a different user or when the user session
    is unavailable (e.g., in a CLI context such as a message queue or cron job), you
    can use the ``isGrantedForUser()`` method to explicitly set the target user.

    Pass ``null`` as the user to check what an anonymous user (i.e. someone who
    is not logged in) is allowed to do. Unlike calling ``isGranted()`` when
    nobody is logged in, ``isGrantedForUser()`` never reads the current session,
    so it works the same during a request and in a CLI context. For example, a
    command that generates a sitemap can use it to include only the contents
    that anonymous users can see::

        // is this post readable by someone who is not logged in?
        $this->security->isGrantedForUser(null, 'view', $post);

    .. versionadded:: 8.2

        Support for passing ``null`` as the user was introduced in Symfony 8.2.

You can also use the ``getAccessDecision()`` and ``getAccessDecisionForUser()``
methods to check authorization and retrieve the reasons for denying
permission in :ref:`your custom security voters <creating-the-custom-voter>`::

    // src/SalesReport/SalesReportManager.php

    // ...
    use Symfony\Bundle\SecurityBundle\Security;

    class SalesReportManager
    {
        public function __construct(
            private Security $security,
        ) {
        }

        public function generateReport(): void
        {
            $voterDecision = $this->security->getAccessDecision('ROLE_SALES_ADMIN');
            if ($voterDecision->isGranted) {
                // ...
            } else {
                // do something with $voterDecision->getMessage()
            }

            // ...
        }

        // ...
    }

If you're using the :ref:`default services.yaml configuration <service-container-services-load-example>`,
Symfony will automatically pass the ``security.helper`` to your service
thanks to autowiring and the ``Security`` type-hint.

You can also use a lower-level
:class:`Symfony\\Component\\Security\\Core\\Authorization\\AuthorizationCheckerInterface`
service. It does the same thing as ``Security``, but allows you to type-hint a
more-specific interface.

.. _security-allow-unsecured-access:

Allowing Unsecured Access (i.e. Anonymous Users)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When a visitor isn't yet logged in to your website, they are treated as
"unauthenticated" and don't have any roles. This will block them from
visiting your pages if you defined an ``access_control`` rule.

In the ``access_control`` configuration, you can use the ``PUBLIC_ACCESS``
security attribute to allow unauthenticated access to some routes (e.g.
the login page):

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:

            # ...
            access_control:
                # allow unauthenticated users to access the login form
                - { path: ^/admin/login, roles: PUBLIC_ACCESS }

                # but require authentication for all other admin routes
                - { path: ^/admin, roles: ROLE_ADMIN }

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                // ...
                'access_control' => [
                    // allow unauthenticated users to access the login form
                    ['path' => '^/admin/login', 'roles' => 'PUBLIC_ACCESS'],

                    // but require authentication for all other admin routes
                    ['path' => '^/admin', 'roles' => 'ROLE_ADMIN'],
                ],
            ],
        ]);

Granting Anonymous Users Access in a Custom Voter
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you're using a :doc:`custom voter </security/voters>`, you can allow
anonymous users access by checking if there is no user set on the token::

    // src/Security/PostVoter.php
    namespace App\Security;

    // ...
    use Symfony\Component\Security\Core\Authentication\Token\TokenInterface;
    use Symfony\Component\Security\Core\Authorization\Voter\Vote;
    use Symfony\Component\Security\Core\Authorization\Voter\Voter;
    use Symfony\Component\Security\Core\User\UserInterface;

    class PostVoter extends Voter
    {
        // ...

        protected function voteOnAttribute(string $attribute, $subject, TokenInterface $token, ?Vote $vote = null): bool
        {
            // ...

            if (!$token->getUser() instanceof UserInterface) {
                // the user is not authenticated, e.g. only allow them to
                // see public posts
                return $subject->isPublic();
            }
        }
    }

Setting Individual User Permissions
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Most applications require more specific access rules. For instance, a user
should only be able to edit their *own* comments on a blog. Voters allow you
to write *any* business logic you need to determine access. Using
these voters is similar to the role-based access checks implemented in the
previous chapters. Read :doc:`/security/voters` to learn how to implement
your own voter.

.. _checking-to-see-if-a-user-is-logged-in-is-authenticated-fully:

Checking to see if a User is Logged In
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you *only* want to check if a user is logged in (you don't care about roles),
you have the following two options.

Firstly, if you've given *every* user ``ROLE_USER``, you can check for that role.

Secondly, you can use the special "attribute" ``IS_AUTHENTICATED`` in place of a role::

    // ...

    public function adminDashboard(): Response
    {
        $this->denyAccessUnlessGranted('IS_AUTHENTICATED');

        // ...
    }

You can use ``IS_AUTHENTICATED`` anywhere roles are used, like in
``access_control`` or in Twig.

``IS_AUTHENTICATED`` isn't a role, but it kind of acts like one, and every
user that has logged in will have this. Actually, there are some special attributes
like this:

* ``IS_AUTHENTICATED_FULLY``: This is similar to ``IS_AUTHENTICATED_REMEMBERED``,
  but stronger. Users who are logged in only because of a "remember me cookie"
  will have ``IS_AUTHENTICATED_REMEMBERED`` but will not have ``IS_AUTHENTICATED_FULLY``.

* ``IS_AUTHENTICATED_RECENTLY`` and ``IS_AUTHENTICATED_VERY_RECENTLY``: These
  are stronger than ``IS_AUTHENTICATED_FULLY``. Users only have them when they
  entered their credentials a short time ago. See
  :ref:`security-recent-authentication`.

* ``IS_REMEMBERED``: *Only* users authenticated using the
  :doc:`remember me functionality </security/remember_me>` (i.e. a
  remember-me cookie).

* ``IS_IMPERSONATOR``: When the current user is
  :doc:`impersonating </security/impersonating_user>` another user in this
  session, this attribute will match.

See :doc:`/reference/security_attributes` for all the attributes that
Symfony provides.

.. _security-recent-authentication:

Requiring a Recent Authentication
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``IS_AUTHENTICATED_RECENTLY`` and ``IS_AUTHENTICATED_VERY_RECENTLY``
    attributes were introduced in Symfony 8.2.

Users have ``IS_AUTHENTICATED_FULLY`` for the whole session, no matter how
long ago they logged in. Some sensitive actions (changing the password or the
email address, deleting the account, paying, etc.) should also require that
users authenticated a short time ago. This is also known as *sudo mode*::

    // src/Controller/AccountController.php
    // ...

    // denied to users who authenticated more than two hours ago
    #[IsGranted('IS_AUTHENTICATED_RECENTLY')]
    public function deleteAccount(): Response
    {
        // ...
    }

Like the other ``IS_AUTHENTICATED_*`` attributes, you can use it in
``access_control``, in Twig templates and in
:doc:`security expressions </security/expressions>`. Users logged in with a
:doc:`remember me cookie </security/remember_me>` never have it.

Some applications also ask users for their credentials again before the most
critical actions (e.g. changing the two-factor authentication settings or
deleting a project). For those actions, use ``IS_AUTHENTICATED_VERY_RECENTLY``,
which users only have for five minutes after they authenticate, so they
usually need to authenticate again right before the action. Change both
durations (in seconds) with these options:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...
            recent_authentication_lifetime: 3600
            very_recent_authentication_lifetime: 60

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                // ...
                'recent_authentication_lifetime' => 3600,
                'very_recent_authentication_lifetime' => 60,
            ],
        ]);

.. _security-re-authentication:

Asking Users to Authenticate Again
..................................

.. versionadded:: 8.2

    The ``re_authentication_entry_point`` option was introduced in Symfony 8.2.

When these attributes are denied, users get a 403 error by default (users
logged in with a remember me cookie get the login page instead, as anonymous
users do). Instead, you can ask them to authenticate again. Create a service
that implements
:class:`Symfony\\Component\\Security\\Http\\EntryPoint\\ReAuthenticationEntryPointInterface`
and returns the response that starts the new authentication::

    // src/Security/ConfirmPasswordEntryPoint.php
    namespace App\Security;

    use Symfony\Component\HttpFoundation\RedirectResponse;
    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Routing\Generator\UrlGeneratorInterface;
    use Symfony\Component\Security\Core\Authentication\Token\TokenInterface;
    use Symfony\Component\Security\Http\EntryPoint\ReAuthenticationEntryPointInterface;

    final class ConfirmPasswordEntryPoint implements ReAuthenticationEntryPointInterface
    {
        public function __construct(
            private UrlGeneratorInterface $urlGenerator,
        ) {
        }

        public function startReAuthentication(
            Request $request,
            TokenInterface $token,
        ): Response {
            // this page displays a password form that submits to the check_path
            // of form_login; after logging in again, users are redirected to the
            // page that was denied to them
            return new RedirectResponse(
                $this->urlGenerator->generate('app_confirm_password')
            );
        }
    }

Then, set this service in the ``re_authentication_entry_point`` option of the
firewall:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...
            firewalls:
                main:
                    form_login:
                        # ...
                    re_authentication_entry_point: App\Security\ConfirmPasswordEntryPoint

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Security\ConfirmPasswordEntryPoint;

        return App::config([
            'security' => [
                // ...
                'firewalls' => [
                    'main' => [
                        'form_login' => [
                            // ...
                        ],
                        're_authentication_entry_point' => ConfirmPasswordEntryPoint::class,
                    ],
                ],
            ],
        ]);

This entry point is only used when the voter that denied access asks for a new
authentication. The built-in voter does it for ``IS_AUTHENTICATED_RECENTLY``
and ``IS_AUTHENTICATED_VERY_RECENTLY`` (also when they are checked inside a
security expression) and
:ref:`your own voters <security-re-authentication-voters>` can do it too.
When several attributes are checked at once (e.g. an ``access_control`` rule
with several roles), users still get the 403 error. This option can't be used
in :ref:`stateless firewalls <reference-security-stateless>`.

If the entry point of the firewall already implements this interface, you don't
need to set this option. That's the case of
:ref:`form_login <security-re-authentication-form-login>` and of
``oidc_login``, which redirects users to the OpenID Connect provider with the
``prompt=login`` parameter (so the provider asks for the credentials again) and
the ``id_token_hint`` parameter (so the provider knows which user to
authenticate).

.. tip::

    Providers can ignore the ``prompt`` parameter. Set the ``max_age`` option
    of ``oidc_login`` to force them to authenticate users again, because
    Symfony checks the ``auth_time`` claim of the ID token against that value.
    This option applies to all logins, not only to the new authentication.

Users logged in with a remember me cookie also authenticate again with this
entry point when they're denied ``IS_AUTHENTICATED_FULLY``. With
``oidc_login``, the provider asks these users for their credentials even if
their session at the provider is still active.

.. _security-re-authentication-form-login:

Asking Users for Their Password Again with ``form_login``
.........................................................

.. versionadded:: 8.2

    The re-authentication support of ``form_login`` was introduced in
    Symfony 8.2.

When ``form_login`` is the entry point of the firewall, it sends users back to
the login form to type their password again. Symfony stores their identifier as
the last username, so the form only needs to ask for the password. After
logging in again, users are redirected to the page that was denied to them,
unless the ``_target_path`` parameter or the ``always_use_default_target_path``
option :doc:`redirects them elsewhere </security/form_login>`. Set the
``re_authentication_entry_point`` option only if you want to display a
different page instead.

.. tip::

    Symfony only redirects users back to pages requested with safe HTTP methods
    such as ``GET``. If the action that requires a recent authentication is
    submitted with ``POST`` (e.g. a form that deletes the account), also
    require the recent authentication on the page that displays that form.
    Otherwise, after typing their password again, users are redirected to the
    default target path and must submit the action again.

Call
:method:`Symfony\\Component\\Security\\Http\\Authentication\\AuthenticationUtils::getReAuthenticationAttribute`
to adapt the login page when users authenticate again (e.g. to tell them why
they must type their password again)::

    // src/Controller/LoginController.php
    // ...

    #[Route('/login', name: 'app_login')]
    public function index(AuthenticationUtils $authenticationUtils): Response
    {
        // the denied attribute (e.g. 'IS_AUTHENTICATED_RECENTLY') or null in a
        // regular login; it's kept after a wrong password and removed after a
        // successful login
        $deniedAttribute = $authenticationUtils->getReAuthenticationAttribute();

        return $this->render('login/index.html.twig', [
            'last_username' => $authenticationUtils->getLastUsername(),
            'error' => $authenticationUtils->getLastAuthenticationError(),
            'denied_attribute' => $deniedAttribute,
        ]);
    }

The form must still submit the ``_username`` field. If you don't want to
display it during a re-authentication, render it as a hidden field whose value
is ``last_username``.

Customizing the Recent Authentication Check
...........................................

.. versionadded:: 8.2

    The ``isAuthenticatedRecently()`` and ``isAuthenticatedVeryRecently()``
    methods and the authentication proofs were introduced in Symfony 8.2.

The trust resolver service decides if users have these attributes. By default,
it only checks the time since users last authenticated. To check other things
(e.g. the authentication method used), extend
:class:`Symfony\\Component\\Security\\Core\\Authentication\\AuthenticationTrustResolver`
and override its ``isAuthenticatedRecently()`` or
``isAuthenticatedVeryRecently()`` methods::

    // src/Security/BankTrustResolver.php
    namespace App\Security;

    use Symfony\Component\Security\Core\Authentication\AuthenticationMethod;
    use Symfony\Component\Security\Core\Authentication\AuthenticationTrustResolver;
    use Symfony\Component\Security\Core\Authentication\Token\TokenInterface;

    final class BankTrustResolver extends AuthenticationTrustResolver
    {
        public function isAuthenticatedVeryRecently(
            ?TokenInterface $token = null,
        ): bool {
            if (!$this->isFullFledged($token)) {
                return false;
            }

            // keys are the authentication methods used (named as in RFC 8176)
            // and values are the Unix timestamps of their last use
            $proofs = $token->getAuthenticationProofs();

            // require a hardware key used at any time during this session and
            // any authentication method used in the last five minutes
            return isset($proofs[AuthenticationMethod::HARDWARE_KEY])
                && time() - max($proofs) <= 300;
        }
    }

Then, replace the ``security.authentication.trust_resolver`` service with your
own class:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            # ...
            security.authentication.trust_resolver:
                class: App\Security\BankTrustResolver
                arguments:
                    - '%security.recent_authentication_lifetime%'
                    - '%security.very_recent_authentication_lifetime%'
                    - '@clock'

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Security\BankTrustResolver;

        return function (ContainerConfigurator $container): void {
            $container->services()
                // ...
                ->set('security.authentication.trust_resolver', BankTrustResolver::class)
                    ->args([
                        param('security.recent_authentication_lifetime'),
                        param('security.very_recent_authentication_lifetime'),
                        service('clock'),
                    ]);
        };

The built-in authenticators store the following authentication methods in the
token:

* ``form_login`` and ``json_login``: ``AuthenticationMethod::PASSWORD``;
* ``oidc_login``: the methods of the ``amr`` claim of the ID token, with the
  time of its ``auth_time`` claim;
* ``login_link``: ``AuthenticationMethod::UNSPECIFIED``;
* ``remember_me`` and the non-interactive authenticators (e.g. ``http_basic``
  and ``access_token``): nothing, so their users never have these attributes.

Custom authenticators only store methods when they are interactive (e.g. when
they extend ``AbstractLoginFormAuthenticator``). They store
``AuthenticationMethod::UNSPECIFIED`` unless they add an
:ref:`AuthenticationMethodBadge <security-passport-badges>` to the passport
with the methods they checked. When the same user authenticates
again during the session, the new token keeps the methods stored by the
previous one. This way, you can still check a second factor used when logging
in, even after users confirm their password hours later.

.. _security-re-authentication-voters:

Asking for a New Authentication from Your Own Voters
....................................................

.. versionadded:: 8.2

    The ``requestReAuthentication()`` method was introduced in Symfony 8.2.

When users could get the attribute denied by one of your own
:doc:`voters </security/voters>` after authenticating again, call
``requestReAuthentication()`` on the vote before returning ``false``. This way,
the firewall asks them to authenticate again instead of returning a 403 error::

    // src/Security/Voter/HardwareKeyVoter.php
    namespace App\Security\Voter;

    use Symfony\Component\Security\Core\Authentication\AuthenticationMethod;
    use Symfony\Component\Security\Core\Authentication\Token\TokenInterface;
    use Symfony\Component\Security\Core\Authorization\Voter\Vote;
    use Symfony\Component\Security\Core\Authorization\Voter\Voter;

    final class HardwareKeyVoter extends Voter
    {
        protected function supports(string $attribute, mixed $subject): bool
        {
            return 'IS_HARDWARE_KEY_AUTHENTICATED' === $attribute;
        }

        protected function voteOnAttribute(
            string $attribute,
            mixed $subject,
            TokenInterface $token,
            ?Vote $vote = null,
        ): bool {
            $proofs = $token->getAuthenticationProofs();
            if (isset($proofs[AuthenticationMethod::HARDWARE_KEY])) {
                return true;
            }

            // this is ignored if the firewall doesn't define a
            // re-authentication entry point
            $vote?->requestReAuthentication($attribute);

            return false;
        }
    }

Always pass the denied attribute to this method. The checks made by the voter
on other attributes (e.g. with ``isGranted()``) end up in the same access
decision, so the firewall only asks for a new authentication when the attribute
passed to ``requestReAuthentication()`` is the one that was denied. If you use
an :ref:`access decision strategy <security-voters-change-strategy>` other than
``affirmative``, other voters can still deny the same attribute after users
authenticate again.

The re-authentication entry point can read the denied attribute from the
``SecurityRequestAttributes::RE_AUTHENTICATION_ATTRIBUTE`` request attribute.
Use it to ask for the right authentication method (e.g. with the
``acr_values`` parameter of an OpenID Connect provider).

.. _user_session_refresh:

Understanding How Users Are Refreshed from the Session
------------------------------------------------------

At the end of every request (unless your firewall is ``stateless``), your
``User`` object is serialized to the session. At the beginning of the next
request, it's deserialized and then passed to your user provider to "refresh" it
(e.g. Doctrine queries for a fresh user).

Then, the two User objects (the original from the session and the refreshed User
object) are "compared" to see if they are "equal". By default, the core
``AbstractToken`` class compares the return values of the ``getPassword()``,
``getSalt()`` and ``getUserIdentifier()`` methods. If any of these are different,
your user will be logged out. This is a security measure to make sure that malicious
users can be de-authenticated if core user data changes.

Storing the (plain or hashed) password in the session can be a security risk.
To mitigate this, implement the ``__serialize()`` magic method in your user class
to exclude or transform the password before storing the serialized user object
in the session.

Two strategies are supported:

#. Remove the password completely. After unserialization, ``getPassword()`` returns
   ``null`` and Symfony refreshes the user without checking the password. Use this
   only if you store plaintext passwords (not recommended).
#. Hash the password using the ``crc32c`` algorithm. Symfony will hash the password
   of the refreshed user and compare it to the session value. This approach avoids
   storing the real hash and lets you invalidate sessions on password change.

   Example (assuming the password is stored in a private property called ``password``)::

       public function __serialize(): array
       {
           $data = (array) $this;
           $data["\0".self::class."\0password"] = hash('crc32c', $this->password);

           return $data;
       }

If you're having problems authenticating, it could be that you *are* authenticating
successfully, but you immediately lose authentication after the first redirect.

In that case, review the serialization logic (e.g. the ``__serialize()`` or
``serialize()`` methods) on your user class (if you have any) to make sure
that all the necessary fields are serialized and that all the fields that
don't need to be serialized are excluded (e.g. Doctrine relations).

Comparing Users Manually with EquatableInterface
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Or, if you need more control over the "compare users" process, make your User class
implement :class:`Symfony\\Component\\Security\\Core\\User\\EquatableInterface`.
Then, your ``isEqualTo()`` method will be called when comparing users instead
of the core logic.

.. _security-check-refreshed-user-event:

Adding Checks to the User Comparison
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The core comparison ignores the status of the account, so if an administrator
disables an account during a session, that user stays logged in until they log
out. Checks like this usually live in the
:doc:`user checker </security/user_checkers>` of the firewall, which also
applies them when users log in. Enable the
:ref:`user_checker_on_refresh <security-user-checker-on-refresh>` option of the
firewall to also run that checker every time the user is refreshed.

For checks that don't belong in a user checker, or when the user checker of the
firewall is not safe to run on every request, listen to the
:class:`Symfony\\Component\\Security\\Http\\Event\\CheckRefreshedUserEvent`.
Symfony dispatches this event after refreshing the user from the session, which
happens on every request of a stateful firewall, so keep its listeners fast and
free of side effects. Unlike ``EquatableInterface``, this event doesn't replace
the core comparison: it contains the result of that comparison (or of your
``isEqualTo()`` method) and listeners can change it::

    // src/EventListener/DisabledUserListener.php
    namespace App\EventListener;

    use App\Entity\User;
    use Symfony\Component\EventDispatcher\Attribute\AsEventListener;
    use Symfony\Component\Security\Core\Exception\DisabledException;
    use Symfony\Component\Security\Http\Event\CheckRefreshedUserEvent;

    final class DisabledUserListener
    {
        #[AsEventListener]
        public function onCheckRefreshedUser(CheckRefreshedUserEvent $event): void
        {
            $user = $event->getRefreshedUser();

            if ($user instanceof User && !$user->isEnabled()) {
                // the optional exception explains why the user was logged out
                $event->setUserChanged(true, new DisabledException());
            }
        }
    }

The event provides the security token (``getToken()``), the user stored in the
session (``getOriginalUser()``) and the user returned by the user provider
(``getRefreshedUser()``). Calling ``setUserChanged(true)`` logs the user out,
while ``setUserChanged(false)`` keeps the user logged in and discards any
exception set before, even if the core comparison or a previous listener
decided otherwise.

The exception passed to ``setUserChanged()`` is available in the
``getException()`` method of the
:class:`Symfony\\Component\\Security\\Http\\Event\\TokenDeauthenticatedEvent`.
For example, a listener of that event can store the exception in the session
to display it later on the login page.

The listener of the example above runs for all firewalls. To run it only for
one firewall, register it on the
:ref:`firewall event dispatcher <security-security-events>` (e.g.
``#[AsEventListener(dispatcher: 'security.event_dispatcher.main')]``).

.. versionadded:: 8.2

    The ``CheckRefreshedUserEvent``, the ``user_checker_on_refresh`` option and
    the ``getException()`` method of ``TokenDeauthenticatedEvent`` were
    introduced in Symfony 8.2.

.. _security-security-events:

Security Events
---------------

During the authentication process, multiple events are dispatched that allow you
to hook into the process or customize the response sent back to the user. You
can do this by creating an :doc:`event listener or subscriber </event_dispatcher>`
for these events.

.. tip::

    Every Security firewall has its own event dispatcher
    (``security.event_dispatcher.FIREWALLNAME``). Events are dispatched on
    both the global and the firewall-specific dispatcher. You can register
    on the firewall dispatcher if you want your listener to only be
    called for a specific firewall. For instance, if you have an ``api``
    and a ``main`` firewall, use this configuration to register only on the
    logout event in the ``main`` firewall:

    .. configuration-block::

        .. code-block:: yaml

            # config/services.yaml
            services:
                # ...

                App\EventListener\LogoutSubscriber:
                    tags:
                        - name: kernel.event_subscriber
                          dispatcher: security.event_dispatcher.main

        .. code-block:: php

            // config/services.php
            namespace Symfony\Component\DependencyInjection\Loader\Configurator;

            use App\EventListener\LogoutSubscriber;

            return [
                'services' => [
                    LogoutSubscriber::class => [
                        'tags' => [
                            ['kernel.event_subscriber' => ['dispatcher' => 'security.event_dispatcher.main']],
                        ],
                    ],
                ],
            ]);

Authentication Events
~~~~~~~~~~~~~~~~~~~~~

.. raw:: html

    <object data="_images/security/security_events.svg" type="image/svg+xml"
        alt="A flow diagram showing the authentication events that are described in this section in a request-response cycle."
    ></object>

:class:`Symfony\\Component\\Security\\Http\\Event\\CheckPassportEvent`
    Dispatched after the authenticator created the :ref:`security passport <security-passport>`.
    Listeners of this event do the actual authentication checks (like
    checking the passport, validating the CSRF token, etc.)

:class:`Symfony\\Component\\Security\\Http\\Event\\AuthenticationTokenCreatedEvent`
    Dispatched after the passport was validated and the authenticator
    created the security token (and user). This can be used in advanced use cases
    where you need to modify the created token (e.g. for multi-factor
    authentication).

:class:`Symfony\\Component\\Security\\Core\\Event\\AuthenticationSuccessEvent`
    Dispatched when authentication is nearing success. This is the last
    event that can make an authentication fail by throwing an
    ``AuthenticationException``.

:class:`Symfony\\Component\\Security\\Http\\Event\\LoginSuccessEvent`
    Dispatched after authentication was fully successful. Listeners to this
    event can modify the response sent back to the user.

:class:`Symfony\\Component\\Security\\Http\\Event\\LoginFailureEvent`
    Symfony dispatches this event when an ``AuthenticationException`` interrupts
    authentication. Listeners can modify the error response sent to the user.

    Symfony also dispatches this event when an unexpected error interrupts
    authentication, such as a timeout from an identity provider. In that case,
    ``$event->getException()`` returns an ``AuthenticationServiceException``.
    Use ``$event->getException()->getPrevious()`` to inspect the original error.
    Symfony rethrows it after dispatching the event, even if a listener sets
    a response. Exceptions that implement ``HttpExceptionInterface`` or
    ``RequestExceptionInterface`` bypass this event.

    If your listener counts failed login attempts to lock accounts, skip
    ``AuthenticationServiceException`` to avoid locking users out during an
    outage. Symfony also keeps the remember-me cookie in this case.

    .. versionadded:: 8.3

        Symfony 8.3 introduced support for reporting unexpected authentication
        errors through ``LoginFailureEvent``.

Other Events
~~~~~~~~~~~~

:class:`Symfony\\Component\\Security\\Http\\Event\\InteractiveLoginEvent`
    Dispatched after authentication was fully successful only when the authenticator
    implements :class:`Symfony\\Component\\Security\\Http\\Authenticator\\InteractiveAuthenticatorInterface`,
    which indicates login requires explicit user action (e.g. a login form).
    Listeners to this event can't modify the response sent back to the user.
    Listen to ``LoginSuccessEvent`` to do that.

:class:`Symfony\\Component\\Security\\Http\\Event\\LogoutEvent`
    Dispatched just before a user logs out of your application. See
    :ref:`security-logging-out`.

:class:`Symfony\\Component\\Security\\Http\\Event\\CheckRefreshedUserEvent`
    Dispatched after refreshing the user from the session, to decide whether
    it must be deauthenticated. See :ref:`security-check-refreshed-user-event`.

:class:`Symfony\\Component\\Security\\Http\\Event\\TokenDeauthenticatedEvent`
    Dispatched when a user is deauthenticated, for instance because the
    password was changed. See :ref:`user_session_refresh`.

:class:`Symfony\\Component\\Security\\Http\\Event\\SwitchUserEvent`
    Dispatched just before a user starts or stops impersonating another user.
    See :doc:`/security/impersonating_user`.

Frequently Asked Questions
--------------------------

**Can I have Multiple Firewalls?**
    Yes! However, each firewall is like a separate security system: being authenticated
    in one firewall doesn't make you authenticated in another one. Each firewall can have
    multiple ways of allowing authentication (e.g. form login and API key authentication).
    If you want to share authentication between firewalls, you have to explicitly
    specify the same :ref:`reference-security-firewall-context` for different firewalls.

**Security doesn't seem to work on my Error Pages**
    As routing is done *before* security, 404 error pages are not covered by
    any firewall. This means you can't check for security or even access the
    user object on these pages. See :doc:`/controller/error_pages`
    for more details.

**My Authentication Doesn't Seem to Work: No Errors, but I'm Never Logged In**
    Sometimes authentication may be successful, but after redirecting, you're
    logged out immediately due to a problem loading the ``User`` from the session.
    To see if this is an issue, check your log file (``var/log/dev.log``) for
    the log message.

**Cannot refresh token because user has changed**
    If you see this, there are two possible causes. First, there may be a problem
    loading your User from the session. See :ref:`user_session_refresh`. Second,
    if certain user information was changed in the database since the last page
    refresh, Symfony will purposely log out the user for security reasons.

Learn More
----------

Authentication (Identifying/Logging in the User)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. toctree::
    :maxdepth: 1

    security/passwords
    security/ldap
    security/remember_me
    security/impersonating_user
    security/user_checkers
    security/firewall_restriction
    security/csrf
    security/form_login
    security/custom_authenticator

Authorization (Denying Access)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. toctree::
    :maxdepth: 1

    security/voters
    security/access_control
    security/expressions
    security/access_denied_handler

.. _`HWIOAuthBundle`: https://github.com/hwi/HWIOAuthBundle
.. _`OWASP Brute Force Attacks`: https://owasp.org/www-community/controls/Blocking_Brute_Force_Attacks
.. _`brute force login attacks`: https://owasp.org/www-community/controls/Blocking_Brute_Force_Attacks
.. _`MakerBundle`: https://symfony.com/doc/current/bundles/SymfonyMakerBundle/index.html
.. _`SymfonyCastsVerifyEmailBundle`: https://github.com/symfonycasts/verify-email-bundle
.. _`HTTP Basic authentication`: https://en.wikipedia.org/wiki/Basic_access_authentication
.. _`Login CSRF attacks`: https://en.wikipedia.org/wiki/Cross-site_request_forgery#Forging_login_requests
.. _`PHP date relative formats`: https://www.php.net/manual/en/datetime.formats.php#datetime.formats.relative
.. _`Oauth2-client`: https://github.com/thephpleague/oauth2-client
.. _`Mermaid CLI`: https://github.com/mermaid-js/mermaid-cli
.. _`HttpKernel Exception namespace`: https://github.com/symfony/symfony/tree/{version}/src/Symfony/Component/HttpKernel/Exception
