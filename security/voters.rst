.. _security/custom-voter:

How to Use Voters to Check User Permissions
===========================================

Voters are Symfony's most powerful way of managing permissions. They allow you
to centralize all permission logic, then reuse it in many places.

However, if you don't reuse permissions or your rules are basic, you can always
put that logic directly into your controller instead. Here's an example of how
this could look if you want to make a route accessible to the "owner" only::

    // src/Controller/PostController.php
    // ...

    // inside your controller action
    if ($post->getOwner() !== $this->getUser()) {
        throw $this->createAccessDeniedException();
    }

For basic rules like this one, you can also pass
:doc:`a security expression or a closure </security/expressions>` to the
``#[IsGranted]`` attribute.

In that sense, the following example used throughout this page is a minimal
example for voters.

Here's how Symfony works with voters: Symfony calls the voters one after another
each time you use the ``isGranted()`` method on Symfony's authorization checker
or call ``denyAccessUnlessGranted()`` in a controller (which uses the
authorization checker) or when Symfony checks
:ref:`access controls <security-access-control-enforcement-options>`.

Ultimately, Symfony takes the responses from the voters and makes the final
decision (to allow or deny access to the resource) according to
:ref:`the strategy defined in the application <security-voters-change-strategy>`,
which can be: affirmative, consensus, unanimous or priority. Depending on the
strategy, Symfony may make the decision without calling all the voters.

The Voter Interface
-------------------

A voter is a service implementing
:class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\VoterInterface`.
Its ``vote()`` method receives the token, the subject and the attributes being
checked, and returns one of three constants::

    use Symfony\Component\Security\Core\Authentication\Token\TokenInterface;

    interface VoterInterface
    {
        public const ACCESS_GRANTED = 1;  // the voter allows access
        public const ACCESS_ABSTAIN = 0;  // the voter has no opinion
        public const ACCESS_DENIED = -1;  // the voter denies access

        public function vote(TokenInterface $token, mixed $subject, array $attributes): int;
    }

In most cases, extend the abstract
:class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\Voter` class
instead. It implements ``vote()`` and only asks for two methods::

    use Symfony\Component\Security\Core\Authentication\Token\TokenInterface;
    use Symfony\Component\Security\Core\Authorization\Voter\CacheableVoterInterface;
    use Symfony\Component\Security\Core\Authorization\Voter\Vote;
    use Symfony\Component\Security\Core\Authorization\Voter\VoterInterface;

    abstract class Voter implements VoterInterface, CacheableVoterInterface
    {
        // return false to make the voter ignore this attribute and subject
        abstract protected function supports(string $attribute, mixed $subject): bool;

        // called only when supports() returned true: true grants, false denies
        abstract protected function voteOnAttribute(string $attribute, mixed $subject, TokenInterface $token, ?Vote $vote = null): bool;
    }

.. versionadded:: 7.3

    The ``$vote`` argument of the ``voteOnAttribute()`` method was introduced
    in Symfony 7.3.

``Voter::vote()`` returns ``ACCESS_ABSTAIN`` when ``supports()`` returns
``false`` for every attribute, ``ACCESS_GRANTED`` as soon as
``voteOnAttribute()`` returns ``true`` for one of them, and ``ACCESS_DENIED``
otherwise.

.. tip::

    ``supports()`` doesn't receive the token and ``voteOnAttribute()`` returns
    a boolean, so a ``Voter`` subclass can't abstain depending on the token
    (e.g. on the current user). Implement ``VoterInterface`` directly in that
    case.

.. note::

    ``Voter`` implements the ``supportsAttribute()`` and ``supportsType()``
    methods of
    :class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\CacheableVoterInterface`
    by returning ``true``, so your voter is called for every attribute and
    subject type until you override them to
    :ref:`improve voting performance <voter-improve-performance>`.

.. _how-to-use-the-voter-in-a-controller:

Setup: Checking for Access in a Controller
------------------------------------------

Suppose you have a ``Post`` object and you need to decide whether or not the current
user can *edit* or *view* the object. In your controller, you'll check access with
code like this:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Controller/PostController.php

        // ...
        use Symfony\Component\Security\Http\Attribute\IsGranted;

        class PostController extends AbstractController
        {
            #[Route('/posts/{id}', name: 'post_show')]
            // check for "view" access: calls the voters
            // the second argument is the name of the controller argument passed to the voter
            #[IsGranted('view', 'post')]
            public function show(Post $post): Response
            {
                // ...
            }

            #[Route('/posts/{id}/edit', name: 'post_edit')]
            // check for "edit" access: calls the voters
            // the second argument is the name of the controller argument passed to the voter
            #[IsGranted('edit', 'post')]
            public function edit(Post $post): Response
            {
                // ...
            }
        }

    .. code-block:: php

        // src/Controller/PostController.php

        // ...
        use App\Security\PostVoter;

        class PostController extends AbstractController
        {
            #[Route('/posts/{id}', name: 'post_show')]
            public function show(Post $post): Response
            {
                // check for "view" access: calls the voters
                $this->denyAccessUnlessGranted(PostVoter::VIEW, $post);

                // ...
            }

            #[Route('/posts/{id}/edit', name: 'post_edit')]
            public function edit(Post $post): Response
            {
                // check for "edit" access: calls the voters
                $this->denyAccessUnlessGranted(PostVoter::EDIT, $post);

                // ...
            }
        }

The ``#[IsGranted]`` attribute or ``denyAccessUnlessGranted()`` method (and also the ``isGranted()`` method)
calls the "voter" system. Right now, no voters will vote on whether or not
the user can "view" or "edit" a ``Post``. But you can create your *own* voter that
decides this using whatever logic you want.

.. _creating-the-custom-voter:

Creating the Custom Voter
-------------------------

.. tip::

    Run the ``make:voter`` command from the `MakerBundle`_ to generate a voter
    class that you can adapt to your needs.

Consider the following blog feature in a Symfony application: any authenticated
user can read a ``Post`` marked as "public", but a ``Post`` can only be edited
by its author. A voter that implements this logic could look like this::

    // src/Security/PostVoter.php
    namespace App\Security;

    use App\Entity\Post;
    use App\Entity\User;
    use Symfony\Component\Security\Core\Authentication\Token\TokenInterface;
    use Symfony\Component\Security\Core\Authorization\Voter\Vote;
    use Symfony\Component\Security\Core\Authorization\Voter\Voter;

    class PostVoter extends Voter
    {
        // these values are arbitrary strings; you can use anything
        const VIEW = 'view';
        const EDIT = 'edit';

        protected function supports(string $attribute, mixed $subject): bool
        {
            // if the voter doesn't support this attribute, return false
            if (!in_array($attribute, [self::VIEW, self::EDIT])) {
                return false;
            }

            // only vote on `Post` objects
            if (!$subject instanceof Post) {
                return false;
            }

            return true;
        }

        protected function voteOnAttribute(string $attribute, mixed $subject, TokenInterface $token, ?Vote $vote = null): bool
        {
            $user = $token->getUser();

            if (!$user instanceof User) {
                // the user must be logged in; if not, deny access
                $vote?->addReason('The user is not logged in.');
                return false;
            }

            // you know $subject is a Post object, thanks to `supports()`
            /** @var Post $post */
            $post = $subject;

            return match($attribute) {
                self::VIEW => $this->canView($post, $user),
                self::EDIT => $this->canEdit($post, $user, $vote),
                default => throw new \LogicException('This code should not be reached!')
            };
        }

        private function canView(Post $post, User $user): bool
        {
            // if they can edit, they can view
            if ($this->canEdit($post, $user)) {
                return true;
            }

            // the Post object could have, for example, a method `isPrivate()`
            return !$post->isPrivate();
        }

        private function canEdit(Post $post, User $user, ?Vote $vote): bool
        {
            // this assumes that the Post object has a `getAuthor()` method
            if ($user === $post->getAuthor()) {
                return true;
            }

            $vote?->addReason(sprintf(
                'The logged in user (username: %s) is not the author of this post (id: %d).',
                $user->getUsername(), $post->getId()
            ));

            return false;
        }
    }

.. tip::

    Votes define an ``$extraData`` property that you can use to store any data
    that you might need later::

        $vote->extraData['key'] = 'value';  // values can be of any type

    .. versionadded:: 7.4

        The ``$extraData`` property was introduced in Symfony 7.4.

The voter is now complete. Next, :ref:`configure it <declaring-the-voter-as-a-service>`.

To recap, here's what's expected from the two abstract methods:

``Voter::supports(string $attribute, mixed $subject)``
    When ``isGranted()`` (or ``denyAccessUnlessGranted()``) is called, the first
    argument is passed here as ``$attribute`` (e.g. ``ROLE_USER``, ``edit``) and
    the second argument (if any) is passed as ``$subject`` (e.g. ``null``, a ``Post``
    object). Your job is to determine if your voter should vote on the attribute/subject
    combination. If you return true, ``voteOnAttribute()`` will be called. Otherwise,
    your voter is done: some other voter should process this. In this example, you
    return ``true`` if the attribute is ``view`` or ``edit`` and if the object is
    a ``Post`` instance.

``voteOnAttribute(string $attribute, mixed $subject, TokenInterface $token, ?Vote $vote = null)``
    If you return ``true`` from ``supports()``, then this method is called. Your
    job is to return ``true`` to allow access and ``false`` to deny access.
    The ``$token`` can be used to find the current user object (if any).
    The ``$vote`` argument can be used to provide an explanation for the vote.
    This explanation is included in log messages and on exception pages, and
    you can also :ref:`read it in templates <security-template>`.

.. _declaring-the-voter-as-a-service:

Configuring the Voter
---------------------

To inject the voter into the security layer, you must declare it as a service
and tag it with ``security.voter``. But if you're using the
:ref:`default services.yaml configuration <service-container-services-load-example>`,
that's done automatically for you! When you
:ref:`call isGranted() with view/edit and pass a Post object <how-to-use-the-voter-in-a-controller>`,
your voter will be called and you can control access.

Checking for Roles inside a Voter
---------------------------------

What if you want to call ``isGranted()`` from *inside* your voter (e.g. you want
to see if the current user has ``ROLE_SUPER_ADMIN``)? That's possible by using an
:class:`access decision manager <Symfony\\Component\\Security\\Core\\Authorization\\AccessDecisionManagerInterface>`
inside your voter. You can use this to, for example, *always* allow access to a user
with ``ROLE_SUPER_ADMIN``::

    // src/Security/PostVoter.php

    // ...
    use Symfony\Component\Security\Core\Authorization\AccessDecisionManagerInterface;

    class PostVoter extends Voter
    {
        // ...

        public function __construct(
            private AccessDecisionManagerInterface $accessDecisionManager,
        ) {
        }

        protected function voteOnAttribute($attribute, mixed $subject, TokenInterface $token, ?Vote $vote = null): bool
        {
            // ...

            // ROLE_SUPER_ADMIN can do anything! The power!
            if ($this->accessDecisionManager->decide($token, ['ROLE_SUPER_ADMIN'])) {
                return true;
            }

            // ... all the normal voter logic
        }
    }

.. warning::

    In the previous example, avoid using the following code to check if a role
    is granted permission::

        // DON'T DO THIS
        use Symfony\Bundle\SecurityBundle\Security;
        // ...

        if ($this->security->isGranted('ROLE_SUPER_ADMIN')) {
            // ...
        }

    The ``Security::isGranted()`` method inside a voter has a significant
    drawback: it does not guarantee that the checks are performed on the same
    token as the one in your voter. The token in the token storage might have
    changed or could change in the meantime. Always use the ``AccessDecisionManager``
    instead.

    For the same reason, get the user from the ``$token`` argument instead of
    calling ``Security::getUser()``. For example, when you check permissions with
    :ref:`isGrantedForUser() <security-isgrantedforuser>`, the token passed to
    your voter contains the given user, not the currently logged-in user.

If you're using the :ref:`default services.yaml configuration <service-container-services-load-example>`,
no extra configuration is needed. Symfony will automatically pass the
``security.access.decision_manager`` service when instantiating your voter
(thanks to autowiring).

.. _voter-improve-performance:

Improving Voter Performance
---------------------------

If your application defines many voters and checks permissions on many objects
during a single request, this can impact performance. Most of the time, voters
only care about specific permissions (attributes), such as ``EDIT_BLOG_POST``,
or specific object types, such as ``User`` or ``Invoice``. That's why Symfony
can cache the voter resolution (i.e. the decision to apply or skip a voter for
a given attribute or object).

To enable this optimization, make your voter implement
:class:`Symfony\\Component\\Security\\Core\\Authorization\\Voter\\CacheableVoterInterface`.
This is already the case when extending the abstract ``Voter`` class shown above.
Then, override one or both of the following methods::

    use App\Entity\Post;
    use Symfony\Component\Security\Core\Authorization\Voter\Voter;
    // ...

    class PostVoter extends Voter
    {
        // ...

        // this method returns true if the voter applies to the given attribute;
        // if it returns false, Symfony won't call it again for this attribute
        public function supportsAttribute(string $attribute): bool
        {
            return in_array($attribute, [self::VIEW, self::EDIT], true);
        }

        // this method returns true if the voter applies to the given object class/type;
        // if it returns false, Symfony won't call it again for that type of object
        public function supportsType(string $subjectType): bool
        {
            // you can't use a simple Post::class === $subjectType comparison
            // because the subject type might be a Doctrine proxy class
            return is_a($subjectType, Post::class, true);
        }
    }

.. _security-voters-change-message-and-status-code:

Changing the Message and Status Code Returned
---------------------------------------------

By default, the ``#[IsGranted]`` attribute will throw a
:class:`Symfony\\Component\\Security\\Core\\Exception\\AccessDeniedException`
and return an HTTP **403** status code with **Access Denied** as the message.

However, you can change this behavior by specifying the message and status code returned::

    // src/Controller/PostController.php

    // ...
    use Symfony\Component\Security\Http\Attribute\IsGranted;

    class PostController extends AbstractController
    {
        #[Route('/posts/{id}', name: 'post_show')]
        #[IsGranted('show', 'post', 'Post not found', 404)]
        public function show(Post $post): Response
        {
            // ...
        }
    }

.. tip::

    If the status code is different from 403, an
    :class:`Symfony\\Component\\HttpKernel\\Exception\\HttpException`
    will be thrown instead.

.. _security-voters-change-strategy:

Changing the Access Decision Strategy
-------------------------------------

Normally, only one voter will vote at any given time (the rest will "abstain", which
means they return ``false`` from ``supports()``). But in theory, you could make multiple
voters vote for one action and object. For instance, suppose you have one voter that
checks if the user is a member of the site and a second one that checks if the user
is older than 18.

To handle these cases, the access decision manager uses a "strategy" which you can configure.
There are four strategies available:

``affirmative`` (default)
    This grants access as soon as there is *one* voter granting access, without
    calling the remaining voters. If no voter grants access and at least one
    denies it, access is denied;

``consensus``
    This grants access if there are more voters granting access than
    denying, ignoring the voters that abstain. In case of a tie the decision is
    based on the ``allow_if_equal_granted_denied`` config option (defaulting to
    ``true``). This strategy always calls all voters;

``unanimous``
    This only grants access if there is no voter denying access. It denies
    access as soon as *one* voter denies it, without calling the remaining
    voters;

``priority``
    This grants or denies access by the first voter that does not abstain,
    based on their service priority, without calling the remaining voters.

Regardless of the chosen strategy, if all voters abstained from voting, the
decision is based on the ``allow_if_all_abstain`` config option (which
defaults to ``false``).

In the above scenario, both voters should grant access in order to grant access
to the user to read the post. In this case, the default strategy is no longer
valid and ``unanimous`` should be used instead. You can set this in the
security configuration:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            access_decision_manager:
                strategy: unanimous
                allow_if_all_abstain: false

    .. code-block:: xml

        <!-- config/packages/security.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <srv:container xmlns="http://symfony.com/schema/dic/security"
            xmlns:srv="http://symfony.com/schema/dic/services"
            xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xsi:schemaLocation="http://symfony.com/schema/dic/services
                https://symfony.com/schema/dic/services/services-1.0.xsd
                http://symfony.com/schema/dic/security
                https://symfony.com/schema/dic/security/security-1.0.xsd"
        >

            <config>
                <access-decision-manager strategy="unanimous" allow-if-all-abstain="false"/>
            </config>
        </srv:container>

    .. code-block:: php

        // config/packages/security.php
        use Symfony\Config\SecurityConfig;

        return static function (SecurityConfig $security): void {
            $security->accessDecisionManager()
                ->strategy('unanimous')
                ->allowIfAllAbstain(false)
            ;
        };

.. _security-custom-access-decision-strategy:

Custom Access Decision Strategy
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If none of the built-in strategies fits your use case, define the ``strategy_service``
option to use a custom service (your service must implement the
:class:`Symfony\\Component\\Security\\Core\\Authorization\\Strategy\\AccessDecisionStrategyInterface`):

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            access_decision_manager:
                strategy_service: App\Security\MyCustomAccessDecisionStrategy
                # ...

    .. code-block:: xml

        <!-- config/packages/security.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <srv:container xmlns="http://symfony.com/schema/dic/security"
            xmlns:srv="http://symfony.com/schema/dic/services"
            xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xsi:schemaLocation="http://symfony.com/schema/dic/services
                https://symfony.com/schema/dic/services/services-1.0.xsd"
        >

            <config>
                <access-decision-manager
                    strategy-service="App\Security\MyCustomAccessDecisionStrategy"/>
            </config>
        </srv:container>

    .. code-block:: php

        // config/packages/security.php
        use App\Security\MyCustomAccessDecisionStrategy;
        use Symfony\Config\SecurityConfig;

        return static function (SecurityConfig $security): void {
            $security->accessDecisionManager()
                ->strategyService(MyCustomAccessDecisionStrategy::class)
                // ...
            ;
        };

When creating custom decision strategies, you can store additional data in votes
to be used later when making a decision. For example, if not all votes should
have the same weight, you could store a ``score`` value for each vote::

    // src/Security/PostVoter.php
    namespace App\Security;

    use App\Entity\Post;
    use App\Entity\User;
    use Symfony\Component\Security\Core\Authentication\Token\TokenInterface;
    use Symfony\Component\Security\Core\Authorization\Voter\Vote;
    use Symfony\Component\Security\Core\Authorization\Voter\Voter;

    class PostVoter extends Voter
    {
        // ...

        protected function voteOnAttribute(string $attribute, mixed $subject, TokenInterface $token, ?Vote $vote = null): bool
        {
            // ...
            $vote->extraData['score'] = 10;

            // ...
        }
    }

Then, access that value when counting votes to make a decision::

    // src/Security/MyCustomAccessDecisionStrategy.php
    use Symfony\Component\Security\Core\Authorization\Strategy\AccessDecisionStrategyInterface;

    class MyCustomAccessDecisionStrategy implements AccessDecisionStrategyInterface
    {
        public function decide(\Traversable $results, $accessDecision = null): bool
        {
            $score = 0;

            foreach ($results as $key => $result) {
                $vote = $accessDecision->votes[$key];
                if (array_key_exists('score', $vote->extraData)) {
                    $score += $vote->extraData['score'];
                } else {
                    $score += $vote->result;
                }
            }

            // ...
        }
    }

.. versionadded:: 7.4

    The feature to store arbitrary data inside votes was introduced in Symfony 7.4.

.. _security-custom-access-decision-manager:

Custom Access Decision Manager
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you need to provide an entirely custom access decision manager, define the ``service``
option to use a custom service as the Access Decision Manager (your service
must implement the :class:`Symfony\\Component\\Security\\Core\\Authorization\\AccessDecisionManagerInterface`):

.. configuration-block::

    .. code-block:: yaml

        # config/packages/security.yaml
        security:
            access_decision_manager:
                service: App\Security\MyCustomAccessDecisionManager
                # ...

    .. code-block:: xml

        <!-- config/packages/security.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <srv:container xmlns="http://symfony.com/schema/dic/security"
            xmlns:srv="http://symfony.com/schema/dic/services"
            xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xsi:schemaLocation="http://symfony.com/schema/dic/services
                https://symfony.com/schema/dic/services/services-1.0.xsd"
        >

            <config>
                <access-decision-manager
                    service="App\Security\MyCustomAccessDecisionManager"/>
            </config>
        </srv:container>

    .. code-block:: php

        // config/packages/security.php
        use App\Security\MyCustomAccessDecisionManager;
        use Symfony\Config\SecurityConfig;

        return static function (SecurityConfig $security): void {
            $security->accessDecisionManager()
                ->service(MyCustomAccessDecisionManager::class)
                // ...
            ;
        };

.. _`MakerBundle`: https://symfony.com/doc/current/bundles/SymfonyMakerBundle/index.html
