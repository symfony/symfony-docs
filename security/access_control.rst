.. _security-access-control-explanation:

How Does the Security access_control Work?
==========================================

For each incoming request, Symfony checks each ``access_control`` entry
to find *one* that matches the current request. As soon as it finds a matching
``access_control`` entry, it stops - only the **first** matching ``access_control``
is used to enforce access.

Each ``access_control`` has several options that configure two different
things:

#. :ref:`should the incoming request match this access control entry <security-access-control-matching-options>`
#. :ref:`once it matches, should some sort of access restriction be enforced <security-access-control-enforcement-options>`:

.. _security-access-control-matching-options:

1. Matching Options
-------------------

Symfony uses :class:`Symfony\\Component\\HttpFoundation\\ChainRequestMatcher` for
each ``access_control`` entry, which determines which implementation of
:class:`Symfony\\Component\\HttpFoundation\\RequestMatcherInterface` should be used
on this request. The following ``access_control`` options are used for matching:

* ``path``: a regular expression (without delimiters)
* ``ip`` or ``ips``: netmasks are also supported (can be a comma-separated string)
* ``port``: an integer
* ``host``: a regular expression
* ``methods``: one or many HTTP methods
* ``request_matcher``: a service implementing ``RequestMatcherInterface``
* ``request_attributes``: an array of :ref:`request attribute <accessing-request-data>`
  names (e.g. ``_controller`` or ``_format``) and the regular expressions
  (without delimiters) that their values must match

  .. versionadded:: 8.3

      The ``request_attributes`` option was introduced in Symfony 8.3.

  .. deprecated:: 8.3

      The ``attributes`` (or ``attribute``) option was deprecated in
      Symfony 8.3. Use ``request_attributes`` instead; a rule can't define both.

* ``route``: a regular expression (without delimiters) that the route name must
  match; it's a shortcut for the ``_route`` request attribute

Regular expressions can match any part of the value. For example, ``route: login``
also matches a route called ``admin_login_as``. Add the ``^`` and ``$`` anchors
to match the whole value (e.g. ``route: ^login$``).

Take the following ``access_control`` entries as an example:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        parameters:
            env(TRUSTED_IPS): '10.0.0.1, 10.0.0.2'

        security:
            # ...
            access_control:
                - { path: '^/admin', is_granted: ROLE_USER_PORT, ip: 127.0.0.1, port: 8080 }
                - { path: '^/admin', is_granted: ROLE_USER_IP, ip: 127.0.0.1 }
                - { path: '^/admin', is_granted: ROLE_USER_HOST, host: symfony\.com$ }
                - { path: '^/admin', is_granted: ROLE_USER_METHOD, methods: [POST, PUT] }

                # ips can be comma-separated, which is especially useful when using env variables
                - { path: '^/admin', is_granted: ROLE_USER_IP, ips: '%env(TRUSTED_IPS)%' }
                - { path: '^/admin', is_granted: ROLE_USER_IP, ips: [127.0.0.1, ::1, '%env(TRUSTED_IPS)%'] }

                # for custom matching needs, use a request matcher service
                - { is_granted: ROLE_USER, request_matcher: App\Security\RequestMatcher\MyRequestMatcher }

                # values are regular expressions: without ^ and $, 'json'
                # would also match other formats, like 'jsonld'
                - { request_attributes: { _format: '^json$' }, is_granted: ROLE_API_USER }

                # "route" is a shortcut for the "_route" request attribute
                - { route: '^admin$', is_granted: ROLE_ADMIN }

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Security\RequestMatcher\MyRequestMatcher;

        return App::config([
            'parameters' => [
                'env(TRUSTED_IPS)' => '10.0.0.1, 10.0.0.2',
            ],
            'security' => [
                'access_control' => [
                    ['path' => '^/admin', 'is_granted' => 'ROLE_USER_PORT', 'ips' => ['127.0.0.1'], 'port' => 8080],
                    ['path' => '^/admin', 'is_granted' => 'ROLE_USER_IP', 'ips' => ['127.0.0.1']],
                    ['path' => '^/admin', 'is_granted' => 'ROLE_USER_HOST', 'host' => 'symfony\.com$'],
                    ['path' => '^/admin', 'is_granted' => 'ROLE_USER_METHOD', 'methods' => ['POST', 'PUT']],

                    // ips can be comma-separated, which is especially useful when using env variables
                    ['path' => '^/admin', 'is_granted' => 'ROLE_USER_IP', 'ips' => env('TRUSTED_IPS')],
                    ['path' => '^/admin', 'is_granted' => 'ROLE_USER_IP', 'ips' => ['127.0.0.1', '::1', env('TRUSTED_IPS')]],

                    // for custom matching needs, use a request matcher service
                    ['is_granted' => 'ROLE_USER', 'request_matcher' => MyRequestMatcher::class],

                    // values are regular expressions: without ^ and $, 'json'
                    // would also match other formats, like 'jsonld'
                    ['request_attributes' => ['_format' => '^json$'], 'is_granted' => 'ROLE_API_USER'],

                    // "route" is a shortcut for the "_route" request attribute
                    ['route' => '^admin$', 'is_granted' => 'ROLE_ADMIN'],
                ],
            ],
        ]);

For each incoming request, Symfony will decide which ``access_control``
to use based on the URI, the client's IP address, the incoming host name,
and the request method. Remember, the first rule that matches is used, and
if ``ip``, ``port``, ``host`` or ``method`` are not specified for an entry, that
``access_control`` will match any ``ip``, ``port``, ``host`` or ``method``.
See the following examples:

Example #1:
  * **URI** ``/admin/user``
  * **IP**: ``127.0.0.1``, **Port**: ``80``, **Host**: ``example.com``, **Method**: ``GET``
  * **Rule applied**: rule #2 (``ROLE_USER_IP``)
  * **Why?** The URI matches ``path`` and the IP matches ``ip``.
Example #2:
  * **URI** ``/admin/user``
  * **IP**: ``127.0.0.1``, **Port**: ``80``, **Host**: ``symfony.com``, **Method**: ``GET``
  * **Rule applied**: rule #2 (``ROLE_USER_IP``)
  * **Why?** The ``path`` and ``ip`` still match. This would also match the
    ``ROLE_USER_HOST`` entry, but *only* the **first** ``access_control`` match is used.
Example #3:
  * **URI** ``/admin/user``
  * **IP**: ``127.0.0.1``, **Port**: ``8080``, **Host**: ``symfony.com``, **Method**: ``GET``
  * **Rule applied**: rule #1 (``ROLE_USER_PORT``)
  * **Why?** The ``path``, ``ip`` and ``port`` match.
Example #4:
  * **URI** ``/admin/user``
  * **IP**: ``168.0.0.1``, **Port**: ``80``, **Host**: ``symfony.com``, **Method**: ``GET``
  * **Rule applied**: rule #3 (``ROLE_USER_HOST``)
  * **Why?** The ``ip`` matches neither the first rule nor the second rule,
    so the third rule (which matches) is used.
Example #5:
  * **URI** ``/admin/user``
  * **IP**: ``168.0.0.1``, **Port**: ``80``, **Host**: ``symfony.com``, **Method**: ``POST``
  * **Rule applied**: rule #3 (``ROLE_USER_HOST``)
  * **Why?** The third rule still matches. This would also match the fourth rule
    (``ROLE_USER_METHOD``), but only the **first** matched ``access_control`` is used.
Example #6:
  * **URI** ``/admin/user``
  * **IP**: ``168.0.0.1``, **Port**: ``80``, **Host**: ``example.com``, **Method**: ``POST``
  * **Rule applied**: rule #4 (``ROLE_USER_METHOD``)
  * **Why?** The ``ip`` and ``host`` don't match the first three entries, but
    the fourth - ``ROLE_USER_METHOD`` - matches and is used.
Example #7:
  * **URI** ``/foo``
  * **IP**: ``127.0.0.1``, **Port**: ``80``, **Host**: ``symfony.com``, **Method**: ``POST``
  * **Rule applied**: matches no entries
  * **Why?** This doesn't match any ``access_control`` rules, since its URI
    doesn't match any of the ``path`` values.

.. warning::

    Matching the URI is done without ``$_GET`` parameters.
    :ref:`Deny access in PHP code <security-securing-controller>` if you want
    to disallow access based on ``$_GET`` parameter values.

.. _security-access-control-enforcement-options:

2. Access Enforcement
---------------------

Once Symfony has decided which ``access_control`` entry matches (if any),
it then *enforces* access restrictions based on the ``is_granted``, ``allow_if``
and ``requires_channel`` options:

* ``is_granted`` If the user isn't granted the given attribute, then access is
  denied (internally, an :class:`Symfony\\Component\\Security\\Core\\Exception\\AccessDeniedException`
  is thrown). The attribute is a role (e.g. ``ROLE_ADMIN``) or another
  security attribute (e.g. ``IS_AUTHENTICATED_FULLY`` or ``PUBLIC_ACCESS``);

  .. versionadded:: 8.3

      The ``is_granted`` option was introduced in Symfony 8.3.

* ``allow_if`` If the expression returns false, then access is denied;

* ``requires_channel`` If the incoming request's channel (e.g. ``http``)
  does not match this value (e.g. ``https``), the user will be redirected
  (e.g. redirected from ``http`` to ``https``, or vice versa).

The ``is_granted`` option takes a single attribute (not a list or a
comma-separated string) and can't be combined with ``allow_if``. To require
any of several roles, use a :ref:`role hierarchy <security-role-hierarchy>` or
call ``is_granted()`` in an :ref:`allow_if expression <security-allow-if>`
(e.g. ``is_granted('ROLE_ACCOUNTANT') or is_granted('ROLE_AUDITOR')``), which
can also combine a role with other conditions.

.. deprecated:: 8.3

    The ``roles`` (or ``role``) option was deprecated in Symfony 8.3. Use
    ``is_granted`` for a single role, and move several roles, or roles defined
    next to ``allow_if``, into the ``allow_if`` expression. A rule can't define
    both ``roles`` and ``is_granted``.

    With the ``unanimous`` :ref:`strategy <security-voters-change-strategy>`,
    ``roles`` requires all the listed roles, so combine them with ``and``
    instead of ``or``.

.. tip::

    Internally, the value of ``is_granted`` is passed in the ``$attributes``
    argument of each voter in the application, with the
    :class:`Symfony\\Component\\HttpFoundation\\Request` as ``$subject``. You
    can learn how to use your custom attributes by reading
    :ref:`security/custom-voter`.

.. tip::

    If access is denied, the system will try to authenticate the user if not
    already (e.g. redirect the user to the login page). If the user is already
    logged in, the 403 "access denied" error page will be shown. See
    :doc:`/controller/error_pages` for more information.

Matching access_control by IP
-----------------------------

Certain situations may arise when you need to have an ``access_control``
entry that *only* matches requests coming from some IP address or range.
For example, this *could* be used to deny access to a URL pattern to all
requests *except* those from a trusted, internal server. If your application
runs behind a reverse proxy or a load balancer,
:doc:`configure the trusted proxies </deployment/proxies>` so Symfony uses the
real IP address of the client.

.. warning::

    As you'll read in the explanation below the example, the ``ips`` option
    does not restrict access to a specific IP address. Instead, using the
    ``ips`` key means that the ``access_control`` entry will only match this IP address,
    and users accessing it from a different IP address will continue down
    the ``access_control`` list.

Here is an example of how you configure some example ``/internal*`` URL
pattern so that it is only accessible by requests from the local server itself:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...
            access_control:
                #
                # the 'ips' option supports IP addresses and subnet masks
                - { path: '^/internal', is_granted: PUBLIC_ACCESS, ips: [127.0.0.1, ::1, 192.168.0.1/24] }
                - { path: '^/internal', is_granted: ROLE_NO_ACCESS }

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'access_control' => [
                    // the 'ips' option supports IP addresses and subnet masks
                    ['path' => '^/internal', 'is_granted' => 'PUBLIC_ACCESS', 'ips' => ['127.0.0.1', '::1', '192.168.0.1/24']],
                    ['path' => '^/internal', 'is_granted' => 'ROLE_NO_ACCESS'],
                ],
            ],
        ]);

Here is how it works when the path is ``/internal/something`` coming from
the external IP address ``10.0.0.1``:

* The first access control rule is ignored as the ``path`` matches but the
  IP address does not match either of the IPs listed;

* The second access control rule is enabled (the only restriction being the
  ``path``) and so it matches. If you make sure that no users ever have
  ``ROLE_NO_ACCESS``, then access is denied (``ROLE_NO_ACCESS`` can be anything
  that does not match an existing role; it only serves as a trick to always
  deny access).

But if the same request comes from ``127.0.0.1`` or ``::1`` (the IPv6 loopback
address):

* Now, the first access control rule is enabled as both the ``path`` and the
  ``ip`` match: access is allowed as the user always has the
  ``PUBLIC_ACCESS`` role.

* The second access rule is not examined as the first rule matched.

.. _security-allow-if:

Securing by an Expression
~~~~~~~~~~~~~~~~~~~~~~~~~

Once an ``access_control`` entry is matched, you can deny access via the
``is_granted`` key or use more complex logic with an expression in the
``allow_if`` key:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...
            access_control:
                -
                    path: ^/_internal/secure
                    allow_if: "is_granted('ROLE_ADMIN') or '127.0.0.1' == request.getClientIp() or request.headers.has('X-Secure-Access')"

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'access_control' => [
                    [
                        'path' => '^/_internal/secure',
                        'allow_if' => 'is_granted("ROLE_ADMIN") or "127.0.0.1" == request.getClientIp() or request.headers.has("X-Secure-Access")',
                    ],
                ],
            ],
        ]);

In this case, when the user tries to access any URL starting with
``/_internal/secure``, they will only be granted access if the user has the
``ROLE_ADMIN`` role, if the IP address is ``127.0.0.1`` or if the request
includes the ``X-Secure-Access`` header.

.. note::

    Internally, the expression of ``allow_if`` is passed to the voters like
    the attribute of ``is_granted``, and the built-in
    :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\ExpressionVoter`
    evaluates it.

Inside the expression, you have access to a number of different variables
and functions including ``request``, which is the Symfony
:class:`Symfony\\Component\\HttpFoundation\\Request` object (see
:ref:`component-http-foundation-request`).

For a list of the other functions and variables, see
:ref:`functions and variables <security-expression-variables>`.

.. tip::

    The ``allow_if`` expressions can also contain custom functions registered
    with :ref:`expression providers <components-expression-language-provider>`.

Restrict to a Port
------------------

Add the ``port`` option to any ``access_control`` entries to require users to
access those URLs via a specific port. This could be useful, for example, for
``localhost:8080``.

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...
            access_control:
                - { path: ^/cart/checkout, is_granted: PUBLIC_ACCESS, port: 8080 }

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'access_control' => [
                    ['path' => '^/cart/checkout', 'is_granted' => 'PUBLIC_ACCESS', 'port' => 8080],
                ],
            ],
        ]);

.. _security-access-control-channel:

Forcing a Channel (http, https)
-------------------------------

You can also require a user to access a URL via SSL; use the
``requires_channel`` argument in any ``access_control`` entries. If this
``access_control`` is matched and the request is using the ``http`` channel,
the user will be redirected to ``https``:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            # ...
            access_control:
                - { path: ^/cart/checkout, is_granted: PUBLIC_ACCESS, requires_channel: https }

    .. code-block:: php

        // config/packages/security.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'security' => [
                'access_control' => [
                    ['path' => '^/cart/checkout', 'is_granted' => 'PUBLIC_ACCESS', 'requires_channel' => 'https'],
                ],
            ],
        ]);

The best policy is to force HTTPS on all URLs. You can do that in your web
server configuration or by adding the ``requires_channel`` option to every
``access_control`` entry, including a catch-all entry for all other URLs
(e.g. ``{ path: '^/', is_granted: PUBLIC_ACCESS, requires_channel: https }``).

To simplify development, use an environment variable for this option (e.g.
``requires_channel: '%env(REQUIRED_SCHEME)%'``). In your ``.env`` file, set
``REQUIRED_SCHEME`` to ``http`` by default and override it to ``https`` in
production.

You can also force HTTPS per route with the
:ref:`schemes option of the routes <routing-force-https>`.

.. note::

    If your application runs behind a reverse proxy or load balancer, configure
    it as explained in :doc:`/deployment/proxies` to avoid infinite redirect
    loops when forcing HTTPS.
