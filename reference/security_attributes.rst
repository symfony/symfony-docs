Built-in Security Attributes
============================

Symfony grants or denies access by checking a *security attribute*: a role
such as ``ROLE_ADMIN``, a special attribute such as ``IS_AUTHENTICATED``, an
expression or a closure. You check them with the ``isGranted()`` and
``denyAccessUnlessGranted()`` methods, the ``#[IsGranted]`` attribute, the
``is_granted()`` Twig function and the ``roles`` option of
:ref:`access_control <security-authorization-access-control>` rules, and
:doc:`voters </security/voters>` decide whether the current user has them.

This article lists the attributes decided by the voters that Symfony provides.
Your own voters and third-party bundles add others.

.. tip::

    When no voter supports an attribute, access is denied unless the
    :ref:`allow_if_all_abstain <security-voters-change-strategy>` option is
    enabled. A misspelled attribute denies access instead of throwing an
    error.

Roles
-----

.. _reference-security-attributes-role:

``ROLE_*``
~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\RoleVoter`
(:class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\RoleHierarchyVoter`
when the ``role_hierarchy`` option is set)

Grants access when the user has the role. The voter decides every attribute
that starts with ``ROLE_``: it denies access when the user doesn't have the
role and abstains on the other attributes.

Use roles to give permissions to groups of users (e.g. ``ROLE_ADMIN`` or
``ROLE_EDITOR``). Users have the roles returned by the ``getRoles()`` method of
the user class, plus the ones they inherit from the
:ref:`role hierarchy <security-role-hierarchy>`::

    // src/Controller/AdminController.php
    // ...

    #[IsGranted('ROLE_ADMIN')]
    public function dashboard(): Response
    {
        // ...
    }

.. warning::

    The voter ignores the subject: it grants
    ``isGranted('ROLE_EDITOR', $post)`` to every editor, whatever the post.
    When the permission depends on the object being accessed (e.g. only the
    author of a post can edit it), write a :doc:`voter </security/voters>`
    instead.

.. _reference-security-attributes-role-allowed-to-switch:

``ROLE_ALLOWED_TO_SWITCH``
~~~~~~~~~~~~~~~~~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\RoleVoter`
(:class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\RoleHierarchyVoter`
when the ``role_hierarchy`` option is set)

The role that users need to :doc:`impersonate </security/impersonating_user>`
other users. It's a regular role: give it to users in ``getRoles()`` or through
the role hierarchy. The ``role`` option of ``switch_user`` replaces it with
another attribute, such as one decided by your own voter, which receives the
user to impersonate as the subject.

Authentication Status
---------------------

These attributes depend on how the current user logged in, not on who they
are. They aren't roles, so ``getRoles()`` and the role hierarchy can't give
them.

.. note::

    The ``isGrantedForUser()`` method and the ``is_granted_for_user()`` Twig
    function can't check these attributes, except ``PUBLIC_ACCESS``: they don't
    know how that user logged in, so the voter throws an exception.

.. _reference-security-attributes-is-authenticated:

``IS_AUTHENTICATED``
~~~~~~~~~~~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\AuthenticatedVoter`

Grants access when the user is logged in, however they logged in (including
with a :doc:`remember me cookie </security/remember_me>`). Use it when any
logged-in user can access a resource, regardless of their roles:

.. code-block:: html+twig

    {% if is_granted('IS_AUTHENTICATED') %}
        <a href="{{ logout_path() }}">Log out</a>
    {% else %}
        <a href="{{ path('app_login') }}">Log in</a>
    {% endif %}

.. _reference-security-attributes-is-authenticated-fully:

``IS_AUTHENTICATED_FULLY``
~~~~~~~~~~~~~~~~~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\AuthenticatedVoter`

Grants access when the user is logged in, unless they were logged in with a
:doc:`remember me cookie </security/remember_me>`. Use it to keep someone else
using the computer of a remembered user away from personal data (e.g. the order
history or the saved addresses). When a remembered user is denied access,
Symfony asks them to log in (e.g. redirects them to the login form) instead of
returning a 403 error. Users keep this attribute for the whole session; for
sensitive actions such as changing the password, require a recent login with
`IS_AUTHENTICATED_RECENTLY`_::

    // src/Controller/AccountController.php
    // ...

    // remembered users must log in again to see their orders
    #[IsGranted('IS_AUTHENTICATED_FULLY')]
    public function orders(): Response
    {
        // ...
    }

.. seealso::

    Read more about
    :ref:`forcing remembered users to log in again <security-remember-me-authorization>`.

.. _reference-security-attributes-is-authenticated-recently:

``IS_AUTHENTICATED_RECENTLY``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\AuthenticatedVoter`

Grants access when the user logged in less than two hours ago, unless they
were logged in with a :doc:`remember me cookie </security/remember_me>`. The
``recent_authentication_lifetime`` option changes this duration. Use it for
sensitive actions that users shouldn't perform long after they proved who they
are (e.g. changing their password, deleting their account or paying). When it's
denied, you can
:ref:`ask users to authenticate again <security-re-authentication>`::

    // src/Controller/AccountController.php
    // ...

    // users must have logged in less than two hours ago
    #[IsGranted('IS_AUTHENTICATED_RECENTLY')]
    public function changePassword(): Response
    {
        // ...
    }

.. seealso::

    Read more about
    :ref:`requiring a recent authentication <security-recent-authentication>`.

.. versionadded:: 8.2

    The ``IS_AUTHENTICATED_RECENTLY`` attribute was introduced in Symfony 8.2.

.. _reference-security-attributes-is-authenticated-very-recently:

``IS_AUTHENTICATED_VERY_RECENTLY``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\AuthenticatedVoter`

Works like `IS_AUTHENTICATED_RECENTLY`_, but grants access only for five
minutes after the user logged in. The ``very_recent_authentication_lifetime``
option changes this duration. Use it for the most critical actions (e.g.
changing the two-factor authentication settings): users usually have to
authenticate again right before performing them::

    // src/Controller/AccountController.php
    // ...

    // users must have logged in less than five minutes ago
    #[IsGranted('IS_AUTHENTICATED_VERY_RECENTLY')]
    public function twoFactorSettings(): Response
    {
        // ...
    }

.. versionadded:: 8.2

    The ``IS_AUTHENTICATED_VERY_RECENTLY`` attribute was introduced in
    Symfony 8.2.

.. _reference-security-attributes-is-authenticated-remembered:

``IS_AUTHENTICATED_REMEMBERED``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\AuthenticatedVoter`

Grants access when the user is logged in, including with a
:doc:`remember me cookie </security/remember_me>`. It grants access to the
same users as `IS_AUTHENTICATED`_; its name makes clear, next to
`IS_AUTHENTICATED_FULLY`_, that remembered users are accepted.

.. _reference-security-attributes-is-impersonator:

``IS_IMPERSONATOR``
~~~~~~~~~~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\AuthenticatedVoter`

Grants access while the current user is
:doc:`impersonated </security/impersonating_user>` by another user. Use it to
show a link to exit the impersonation, or to forbid actions that only the user
themselves may perform::

    // src/Controller/MessageController.php
    // ...

    public function privateMessages(): Response
    {
        // impersonators can help users, but can't read their private messages
        if ($this->isGranted('IS_IMPERSONATOR')) {
            throw $this->createAccessDeniedException();
        }

        // ...
    }

.. _reference-security-attributes-is-remembered:

``IS_REMEMBERED``
~~~~~~~~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\AuthenticatedVoter`

Grants access only when the user was logged in with a
:doc:`remember me cookie </security/remember_me>`. Unlike
`IS_AUTHENTICATED_REMEMBERED`_, it denies access to users who logged in another
way (e.g. with the login form), even when they checked the remember me
checkbox. Use it to show content to remembered users only, such as a way to log
in with another account:

.. code-block:: html+twig

    {% if is_granted('IS_REMEMBERED') %}
        <p>
            Not {{ app.user.userIdentifier }}?
            <a href="{{ path('app_login') }}">Log in with another account</a>
        </p>
    {% endif %}

.. _reference-security-attributes-public-access:

``PUBLIC_ACCESS``
~~~~~~~~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\AuthenticatedVoter`

Grants access to everyone, including users who aren't logged in. Use it in
:ref:`access_control <security-authorization-access-control>` to open URLs
that a later rule would protect (e.g. the login page of an admin area), because
Symfony only applies the first rule that matches the request. With a
:ref:`lazy firewall <reference-security-lazy>`, checking this attribute doesn't
load the user from the session.

.. warning::

    This attribute only grants access when it's the only attribute checked:
    the voter ignores it when other attributes are checked at the same time.

.. seealso::

    Read more about
    :ref:`allowing access to users who aren't logged in <security-allow-unsecured-access>`.

OAuth 2.0 Scopes
----------------

.. _reference-security-attributes-oauth2-scope:

``OAUTH2_SCOPE()``
~~~~~~~~~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Http\\Authorization\\OAuth2ScopeVoter`

Grants access when the :doc:`access token </security/access_token>` that
authenticated the user was granted all the scopes listed between the
parentheses, separated by spaces (e.g.
``OAUTH2_SCOPE(profile:read profile:write)``). Use it in APIs to reject a valid
token when it doesn't allow the requested action, even if the user behind it
could perform that action::

    // src/Controller/OrderController.php
    // ...

    #[IsGranted('OAUTH2_SCOPE(orders:read)')]
    public function list(): Response
    {
        // ...
    }

To accept any of several scopes, check them in an
:ref:`expression <reference-security-attributes-expression>` or a
:ref:`closure <reference-security-attributes-closure>`. Scopes aren't roles:
``getRoles()`` and the role hierarchy can't give them, and users who didn't
authenticate with an access token never have them. When a missing scope denies
access, Symfony responds with the ``insufficient_scope`` error of `RFC 6750`_.

.. seealso::

    Read more about
    :ref:`requiring OAuth 2.0 scopes <security-access-token-scopes>`.

.. versionadded:: 8.2

    The ``OAUTH2_SCOPE()`` attribute was introduced in Symfony 8.2.

Expressions
-----------

.. _reference-security-attributes-expression:

``Expression`` Objects
~~~~~~~~~~~~~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\ExpressionVoter`

Grants access when the
:class:`Symfony\\Component\\ExpressionLanguage\\Expression` evaluates to
``true``. Use it for a one-off rule that combines several checks, without
writing a voter. The expression can use
:ref:`variables and functions <security-expression-variables>` such as
``user``, ``subject`` and ``is_granted()``::

    // src/Controller/PostController.php
    // ...

    #[IsGranted(
        new Expression('is_granted("ROLE_ADMIN") or user === subject.getAuthor()'),
        'post',
    )]
    public function edit(Post $post): Response
    {
        // ...
    }

In ``access_control`` rules, the :ref:`allow_if <security-allow-if>` option
checks an expression. This voter requires the ExpressionLanguage component.

.. seealso::

    Read more in :doc:`/security/expressions`.

Closures
--------

.. _reference-security-attributes-closure:

``Closure`` Objects
~~~~~~~~~~~~~~~~~~~

**Voter**: :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\ClosureVoter`

Grants access when the closure returns ``true``. It's the PHP alternative to
expressions: your IDE and static analysis tools check its code. The closure
receives two arguments: an
:class:`Symfony\\Component\\Security\\Http\\Attribute\\IsGrantedContext`
object, which holds the token and the user and has an ``isGranted()`` method
to check other attributes, and the subject::

    // src/Controller/PostController.php
    // ...

    public function edit(Post $post): Response
    {
        $this->denyAccessUnlessGranted(
            static function (IsGrantedContext $context, Post $post): bool {
                return $context->isGranted('ROLE_ADMIN')
                    || $context->user === $post->getAuthor();
            },
            $post,
        );

        // ...
    }

The ``#[IsGranted]`` attribute also accepts closures on PHP 8.5 and higher
(see :doc:`/security/expressions`). Closures can't be used in
``access_control`` rules.

.. _`RFC 6750`: https://datatracker.ietf.org/doc/html/rfc6750#section-3.1
