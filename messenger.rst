Messenger: Sync & Queued Message Handling
=========================================

Messenger provides a message bus with the ability to send messages and then
handle them immediately in your application or send them through transports
(e.g. queues) to be handled later. It's greatly inspired by Matthias Noback's
series of `blog posts about command buses`_ and the `SimpleBus project`_.

Installation
------------

In applications using :ref:`Symfony Flex <symfony-flex>`, run this command to
install messenger:

.. code-block:: terminal

    $ composer require symfony/messenger

Concepts
--------

Before using Messenger, it's useful to learn about its main concepts and how
they relate to each other:

.. raw:: html

    <object data="_images/components/messenger/overview.svg" type="image/svg+xml"
        alt="A flow diagram visualizing how each concept relates to each other. Each concept is described in the subsequent text."
    ></object>

**Sender**:
   Responsible for serializing and sending messages to *something*. This
   something can be a message broker or a third party API for example.

**Receiver**:
   Responsible for retrieving, deserializing and forwarding messages to handler(s).
   This can be a message queue puller or an API endpoint for example.

**Handler**:
   Responsible for handling messages using the business logic applicable to the messages.
   Handlers are called by the ``HandleMessageMiddleware`` middleware.

**Middleware**:
   Middleware can access the message and its wrapper (the envelope) while it is
   dispatched through the bus.
   Literally *"the software in the middle"*, those are not about core concerns
   (business logic) of an application. Instead, they are cross cutting concerns
   applicable throughout the application and affecting the entire message bus.
   For instance: logging, validating a message, starting a transaction, ...
   They are also responsible for calling the next middleware in the chain,
   which means they can change the envelope, by adding stamps to it or even
   replacing it, as well as interrupt the middleware chain. Middleware are called
   both when a message is originally dispatched and again later when a message
   is received from a transport.

**Envelope**:
   A Messenger-specific concept, it gives full flexibility inside the message bus,
   by wrapping the messages into it, allowing you to add useful information inside
   through *envelope stamps*.

**Envelope Stamps**:
   A piece of information you need to attach to your message: serializer context
   to use for transport, markers identifying a received message or any sort of
   metadata your middleware or transport layer may use.

Creating a Message & Handler
----------------------------

Messenger centers around two different classes that you'll create: (1) a message
class that holds data and (2) a handler(s) class that will be called when that
message is dispatched. The handler class will read the message class and perform
one or more tasks.

There are no specific requirements for a message class, except that it can be
serialized::

    // src/Message/SmsNotification.php
    namespace App\Message;

    class SmsNotification
    {
        public function __construct(
            private string $content,
        ) {
        }

        public function getContent(): string
        {
            return $this->content;
        }
    }

.. _messenger-handler:

A message handler is a PHP callable; the recommended way to create it is to
create a class that has the :class:`Symfony\\Component\\Messenger\\Attribute\\AsMessageHandler`
attribute and has an ``__invoke()`` method that's type-hinted with the
message class (or a message interface)::

    // src/MessageHandler/SmsNotificationHandler.php
    namespace App\MessageHandler;

    use App\Message\SmsNotification;
    use Symfony\Component\Messenger\Attribute\AsMessageHandler;

    #[AsMessageHandler]
    class SmsNotificationHandler
    {
        public function __invoke(SmsNotification $message)
        {
            // ... do some work - like sending an SMS message!
        }
    }

.. tip::

    You can also use the ``#[AsMessageHandler]`` attribute on individual class
    methods. You may use the attribute on as many methods in a single class as you
    like, allowing you to group the handling of multiple related types of messages.

Thanks to :ref:`autoconfiguration <services-autoconfigure>` and the ``SmsNotification``
type-hint, Symfony knows that this handler should be called when an ``SmsNotification``
message is dispatched. Most of the time, no other configuration is needed. But
you can also :ref:`manually configure message handlers <messenger-handler-config>`.
To see all the configured handlers, run:

.. code-block:: terminal

    $ php bin/console debug:messenger

Dispatching the Message
-----------------------

You're ready! To dispatch the message (and call the handler), inject the
``messenger.default_bus`` service (via the ``MessageBusInterface``), like in a
controller. When using Messenger in any PHP application, create the message
bus yourself and register the handler(s) in it (in that case, the
``#[AsMessageHandler]`` attribute is not needed):

.. configuration-block::

    .. code-block:: php-symfony

        // src/Controller/DefaultController.php
        namespace App\Controller;

        use App\Message\SmsNotification;
        use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
        use Symfony\Component\HttpFoundation\Response;
        use Symfony\Component\Messenger\MessageBusInterface;

        class DefaultController extends AbstractController
        {
            public function index(MessageBusInterface $bus): Response
            {
                // will cause the SmsNotificationHandler to be called
                $bus->dispatch(new SmsNotification('Look! I created a message!'));

                // ...
            }
        }

    .. code-block:: php-standalone

        use App\Message\SmsNotification;
        use App\MessageHandler\SmsNotificationHandler;
        use Symfony\Component\Messenger\Handler\HandlersLocator;
        use Symfony\Component\Messenger\MessageBus;
        use Symfony\Component\Messenger\Middleware\HandleMessageMiddleware;

        $bus = new MessageBus([
            new HandleMessageMiddleware(new HandlersLocator([
                SmsNotification::class => [new SmsNotificationHandler()],
            ])),
        ]);

        // will cause the SmsNotificationHandler to be called
        $bus->dispatch(new SmsNotification('Look! I created a message!'));

Transports: Async/Queued Messages
---------------------------------

By default, messages are handled as soon as they are dispatched. If you want
to handle a message asynchronously, you can configure a transport. A transport
is capable of sending messages (e.g. to a queueing system) and then
:ref:`receiving them via a worker <messenger-worker>`. Messenger supports
:ref:`multiple transports <messenger-transports-config>`.

.. note::

    If you want to use a transport that's not supported, check out the
    `Enqueue's transport`_, which supports services like Kafka and Google
    Pub/Sub.

A transport is registered using a "DSN". Thanks to Messenger's Flex recipe, your
``.env`` file already has a few examples.

.. code-block:: env

    # MESSENGER_TRANSPORT_DSN=amqp://guest:guest@localhost:5672/%2f/messages
    # MESSENGER_TRANSPORT_DSN=doctrine://default
    # MESSENGER_TRANSPORT_DSN=redis://localhost:6379/messages

Uncomment whichever transport you want (or set it in ``.env.local``). See
:ref:`messenger-transports-config` for more details.

Next, in ``config/packages/messenger.yaml``, let's define a transport called ``async``
that uses this configuration:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    async: "%env(MESSENGER_TRANSPORT_DSN)%"

                    # or expanded to configure more options
                    #async:
                    #    dsn: "%env(MESSENGER_TRANSPORT_DSN)%"
                    #    options: []

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'async' => env('MESSENGER_TRANSPORT_DSN'),

                        // or expanded to configure more options
                        // 'async' => [
                        //    'dsn' => env('MESSENGER_TRANSPORT_DSN'),
                        //    'options' => [],
                        // ],
                    ],
                ],
            ],
        ]);

.. _messenger-routing:

Routing Messages to a Transport
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Now that you have a transport configured, instead of handling a message immediately,
you can configure it to be sent to a transport:

.. _messenger-message-attribute:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Message/SmsNotification.php
        namespace App\Message;

        use Symfony\Component\Messenger\Attribute\AsMessage;

        #[AsMessage('async')]
        class SmsNotification
        {
            // ...
        }

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    async: "%env(MESSENGER_TRANSPORT_DSN)%"

                routing:
                    # async is whatever name you gave your transport above
                    'App\Message\SmsNotification': async

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Message\SmsNotification;

        return App::config([
            'framework' => [
                'messenger' => [
                    'routing' => [
                        // async is whatever name you gave your transport above
                        SmsNotification::class => 'async',
                    ],
                ],
            ],
        ]);

Thanks to this, the ``App\Message\SmsNotification`` will be sent to the ``async``
transport and its handler(s) will *not* be called immediately. Any messages not
matched under ``routing`` will still be handled immediately, i.e. synchronously.

.. note::

    If you configure routing with both YAML/PHP configuration files and
    PHP attributes, the configuration always takes precedence over the class
    attribute. This behavior allows you to override routing on a per-environment basis.

.. note::

    When configuring the routing in separate YAML/PHP files, you can use a partial
    PHP namespace like ``'App\Message\*'`` to match all the messages within the
    matching namespace. The only requirement is that the ``'*'`` wildcard has to
    be placed at the end of the namespace.

    You may use ``'*'`` as the message class. This will act as a default routing
    rule for any message not matched under ``routing``. This is useful to ensure
    no message is handled synchronously by default.

    The only drawback is that ``'*'`` will also apply to the emails sent with the
    Symfony Mailer (which uses ``SendEmailMessage`` when Messenger is available,
    as explained in :ref:`mailer-sending-messages-async`).
    This could cause issues if your emails are not serializable (e.g. if they include
    file attachments as PHP resources/streams).

You can also route classes by their parent class or interface. Or send messages
to multiple transports:

.. configuration-block::

    .. code-block:: php-attributes

        // src/Message/SmsNotification.php
        namespace App\Message;

        use Symfony\Component\Messenger\Attribute\AsMessage;

        #[AsMessage(['async', 'audit'])]
        class SmsNotification
        {
            // ...
        }

        // if you prefer, you can also apply multiple attributes to the message class
        #[AsMessage('async')]
        #[AsMessage('audit')]
        class SmsNotification
        {
            // ...
        }

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                routing:
                    # route all messages that extend this example base class or interface
                    'App\Message\AbstractAsyncMessage': async
                    'App\Message\AsyncMessageInterface': async

                    'My\Message\ToBeSentToTwoSenders': [async, audit]

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Message\AbstractAsyncMessage;
        use App\Message\AsyncMessageInterface;
        use My\Message\ToBeSentToTwoSenders;

        return App::config([
            'framework' => [
                'messenger' => [
                    'routing' => [
                        // route all messages that extend this example base class or interface
                        AbstractAsyncMessage::class => 'async',
                        AsyncMessageInterface::class => 'async',
                        ToBeSentToTwoSenders::class => ['async', 'audit'],
                    ],
                ],
            ],
        ]);

.. note::

    If you configure routing for both a child and parent class, both rules
    are used. E.g. if you have an ``SmsNotification`` object that extends
    from ``Notification``, both the routing for ``Notification`` and
    ``SmsNotification`` will be used.

.. _messenger-transport-names-stamp:

.. tip::

    You can define and override the transport that a message is using at
    runtime by using the
    :class:`Symfony\\Component\\Messenger\\Stamp\\TransportNamesStamp` on
    the envelope of the message. This stamp takes an array of transport
    names as its only argument. For more information about stamps, see
    :ref:`Envelopes & Stamps <messenger-envelopes-stamps>`.

.. tip::

    Run ``php bin/console debug:messenger`` to see the transports each message
    is routed to, or pass a class to its ``--message`` option to inspect a
    single message.

Doctrine Entities in Messages
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you need to pass a Doctrine entity in a message, it's better to pass the entity's
primary key (or whatever relevant information the handler actually needs, like ``email``,
etc.) instead of the object (otherwise you might see errors related to the Entity Manager)::

    // src/Message/NewUserWelcomeEmail.php
    namespace App\Message;

    class NewUserWelcomeEmail
    {
        public function __construct(
            private int $userId,
        ) {
        }

        public function getUserId(): int
        {
            return $this->userId;
        }
    }

Then, in your handler, you can query for a fresh object::

    // src/MessageHandler/NewUserWelcomeEmailHandler.php
    namespace App\MessageHandler;

    use App\Message\NewUserWelcomeEmail;
    use App\Repository\UserRepository;
    use Symfony\Component\Messenger\Attribute\AsMessageHandler;

    #[AsMessageHandler]
    class NewUserWelcomeEmailHandler
    {
        public function __construct(
            private UserRepository $userRepository,
        ) {
        }

        public function __invoke(NewUserWelcomeEmail $welcomeEmail): void
        {
            $user = $this->userRepository->find($welcomeEmail->getUserId());

            // ... send an email!
        }
    }

This guarantees the entity contains fresh data.

.. _messenger-message-versioning:

Versioning Message Classes
~~~~~~~~~~~~~~~~~~~~~~~~~~

A message class defines the **contract** between the code that dispatches the
message and the worker that handles it. Because Messenger processes messages
asynchronously, some messages may still be pending in the queue when you deploy
a new version of your application. If you change a message class, those older
messages may no longer deserialize correctly, which can cause failures when
workers try to process them.

For **minor changes**, keep backward compatibility by making new constructor
arguments optional and providing a sensible default value::

    final class SendInvoice
    {
        public function __construct(
            public readonly int $orderId,
            public readonly ?string $locale = null, // added later
        ) {
        }
    }

With this approach, older messages that do not include the new ``$locale``
argument can still be deserialized correctly.

Another breaking change is **removing properties** from a message class. Messages
already stored in the queue may still contain those properties when they are
deserialized by newer workers. Since PHP 8.2, this can trigger deprecation
warnings because dynamic properties are deprecated.

If you must remove a property, consider one of the following approaches:

* Keep the property temporarily (for example as ``public ?type $property =
  null``) until all old messages have been processed.
* Add the ``#[\AllowDynamicProperties]`` attribute to the class to allow older
  serialized messages to set properties that no longer exist.
* Implement custom serialization logic to control how the message is
  serialized and deserialized.

If the change alters the meaning of the message instead of only extending it,
create a **new version of the message class** instead of modifying the existing one::

    // Keep SendInvoice until all queued messages using it are processed
    final class SendInvoiceV2
    {
        public function __construct(
            public readonly int $orderId,
            public readonly string $locale,
            public readonly string $templateId,
        ) {
        }
    }

During deployment, both versions may need to coexist temporarily. First
deploy the new ``SendInvoiceV2`` message class and its handler while keeping
the old ones. After the queue has been fully drained, remove the old class and
handler in a later deployment.

Removing the old class too early can cause workers to fail when they attempt
to deserialize messages that were dispatched before the deployment.

.. _messenger-handling-messages-synchronously:

Handling Messages Synchronously
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If a message doesn't :ref:`match any routing rules <messenger-routing>`, it won't
be sent to any transport and will be handled immediately. In some cases (like
when `binding handlers to different transports`_),
it's easier or more flexible to handle this explicitly: by creating a ``sync``
transport and "sending" messages there to be handled immediately:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    # ... other transports

                    sync: 'sync://'

                routing:
                    App\Message\SmsNotification: sync

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Message\SmsNotification;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'sync' => 'sync://',
                    ],
                    'routing' => [
                        SmsNotification::class => 'sync',
                    ],
                ],
            ],
        ]);

.. _messenger-sync-transport-retries:

Retries and Failures in the Sync Transport
..........................................

By default, the ``sync`` transport handles each message once and throws any
exception back to the code that dispatched the message, ignoring the
:ref:`retry strategy <messenger-retries-failures>` and the
:ref:`failure transport <messenger-failure-transport>` of the transport. Enable
them with the ``retry`` and ``failure_transport`` options (e.g. to retry a
webhook handled during the request and to keep it when it still fails):

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    sync:
                        # these options can also be defined in the "options" of
                        # the transport, which take precedence over the DSN
                        dsn: 'sync://?retry=true&failure_transport=true'
                        retry_strategy:
                            max_retries: 2
                        # if not defined, the global failure transport is used
                        failure_transport: failed
                    failed: 'doctrine://default?queue_name=failed'

                routing:
                    App\Message\SmsNotification: sync

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Message\SmsNotification;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'sync' => [
                            // these options can also be defined in the "options" of
                            // the transport, which take precedence over the DSN
                            'dsn' => 'sync://?retry=true&failure_transport=true',
                            'retry_strategy' => [
                                'max_retries' => 2,
                            ],
                            // if not defined, the global failure transport is used
                            'failure_transport' => 'failed',
                        ],
                        'failed' => 'doctrine://default?queue_name=failed',
                    ],
                    'routing' => [
                        SmsNotification::class => 'sync',
                    ],
                ],
            ],
        ]);

``retry``
    When handling the message fails, the transport handles it again right away,
    as long as its retry strategy allows it (``max_retries`` or the
    ``isRetryable()`` method of a custom retry strategy). The transport runs in
    the process that dispatched the message, so it can't wait between attempts
    and ignores the ``delay``, ``multiplier``, ``max_delay`` and ``jitter``
    options. For the same reason, ``max_retries`` also limits the
    :ref:`forced retries <messenger-forcing-retrying>`. Exceptions implementing
    :class:`Symfony\\Component\\Messenger\\Exception\\UnrecoverableExceptionInterface`
    are never retried, and handlers that already succeeded are not called again.

``failure_transport``
    When the message still fails, the transport sends it to its failure
    transport instead of throwing the exception. Manage these messages with the
    ``messenger:failed:*`` commands like any other failed message (in this
    example, pass the ``--transport=failed`` option because ``failed`` is not
    the global failure transport).

When the message is sent to the failure transport, the envelope returned by
``dispatch()`` contains a
:class:`Symfony\\Component\\Messenger\\Stamp\\SentToFailureTransportStamp`::

    use App\Message\SmsNotification;
    use Symfony\Component\Messenger\Stamp\ErrorDetailsStamp;
    use Symfony\Component\Messenger\Stamp\SentToFailureTransportStamp;

    $envelope = $bus->dispatch(new SmsNotification('Your order has shipped!'));

    if (null !== $envelope->last(SentToFailureTransportStamp::class)) {
        // the message was not handled; this stamp describes the error
        $errorDetails = $envelope->last(ErrorDetailsStamp::class);
        // ...
    }

Messages dispatched with the
:class:`Symfony\\Component\\Messenger\\Stamp\\DispatchAfterCurrentBusStamp`
during a failed attempt are discarded, so they are not handled after a later
successful attempt or when the message is sent to the failure transport.

The ``WorkerMessageFailedEvent`` is only dispatched by workers. For every
failed attempt, the ``sync`` transport dispatches a
:class:`Symfony\\Component\\Messenger\\Event\\SyncMessageFailedEvent`
instead (even when these options are disabled), so listeners that monitor
failures must listen to both events. The ``willRetry()`` method of
``SyncMessageFailedEvent`` tells if the message will be handled again. A
:class:`Symfony\\Component\\Messenger\\Event\\SyncMessageRetryingEvent` is
dispatched right before each new attempt.

.. versionadded:: 8.2

    The ``retry`` and ``failure_transport`` options of the ``sync`` transport
    and the ``SyncMessageFailedEvent`` and ``SyncMessageRetryingEvent`` events
    were introduced in Symfony 8.2.

.. _messenger-batch-sending:

Sending Messages in Batches
~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``BatchDispatcher`` class was introduced in Symfony 8.2.

When you dispatch many messages in a row, each of them is sent to its transport
with its own request. Use the
:class:`Symfony\\Component\\Messenger\\BatchDispatcher` to send them in batches
instead. This reduces the number of requests (and the cost with transports that
charge per request, such as Amazon SQS)::

    // src/Service/ReminderSender.php
    namespace App\Service;

    use App\Message\SendReminder;
    use Symfony\Component\Messenger\BatchDispatcher;
    use Symfony\Component\Messenger\MessageBusInterface;

    class ReminderSender
    {
        public function __construct(
            private MessageBusInterface $bus,
        ) {
        }

        public function sendReminders(array $userIds): void
        {
            $messages = [];
            foreach ($userIds as $userId) {
                $messages[] = new SendReminder($userId);
            }

            // returns the envelopes once sent, in the order of the messages;
            // $messages can contain Envelope objects and the optional second
            // argument is an array of stamps added to all the messages
            $envelopes = (new BatchDispatcher($this->bus))->dispatch($messages);
        }
    }

Each message goes through the middleware of the bus as usual, so routing and
:ref:`synchronous handling <messenger-handling-messages-synchronously>` don't
change. The bus only defers sending them until all the messages have gone
through it. Then, each transport gets all its messages at once:

* Amazon SQS sends up to 10 messages per request;
* Doctrine and AMPHP SQL insert up to 100 messages per SQL statement;
* Redis sends up to 1,000 messages per round trip (one by one with Redis
  Cluster);
* MongoDB inserts them with one request (one per group of consecutive messages
  when they use different MongoDB sessions);
* AMQP waits for the publisher confirms of all the messages at once when the
  ``confirm_timeout`` option is set (without it, publishing doesn't wait for
  the broker);
* a transport using an :ref:`outbox <messenger-outbox>` stores the messages
  with one request when the outbox transport supports batches.

Other transports (e.g. Beanstalkd) send the messages one by one and stop at the
first one that fails.

If a message fails to go through the bus (e.g. because a middleware throws an
exception), that exception is thrown and none of the messages are sent. If some
messages can't be sent to their transports, a
:class:`Symfony\\Component\\Messenger\\Exception\\BatchSendFailedException`
tells which ones failed, using the position of the messages as keys::

    use Symfony\Component\Messenger\Exception\BatchSendFailedException;

    try {
        (new BatchDispatcher($this->bus))->dispatch($messages);
    } catch (BatchSendFailedException $e) {
        // the envelopes of the messages that didn't fail
        $envelopes = $e->getEnvelopes();

        foreach ($e->getExceptions() as $position => $exception) {
            // $messages[$position] wasn't sent because of $exception
        }
    }

When the messages are dispatched by some code that receives the bus as an
argument, use the ``run()`` method. It calls a function with a bus that collects
the messages and sends them in batches once the function returns::

    $envelopes = (new BatchDispatcher($this->bus))->run(
        function (MessageBusInterface $bus) use ($newsletter): void {
            $this->newsletterMailer->sendToSubscribers($newsletter, $bus);
        }
    );

If the function throws an exception, none of the messages are sent. Inside the
function, the bus returns the envelopes before sending them, so they don't have
the stamps added by the transports (e.g. ``TransportMessageIdStamp``). Use the
envelopes returned by ``run()`` instead.

.. note::

    When sending messages in batches, the Doctrine and AMPHP SQL transports
    add the ``TransportMessageIdStamp`` only when using PostgreSQL.

Creating your Own Transport
~~~~~~~~~~~~~~~~~~~~~~~~~~~

You can also create your own transport if you need to send or receive messages
from something that is not supported. See :doc:`/messenger/custom-transport`.

.. _messenger-worker:

Consuming Messages (Running the Worker)
---------------------------------------

Once your messages have been routed, in most cases, you'll need to "consume" them.
You can do this with the ``messenger:consume`` command:

.. code-block:: terminal

    $ php bin/console messenger:consume async

    # use -vv to see details about what's happening
    $ php bin/console messenger:consume async -vv

    # use a regular expression to match multiple transports at once
    # (e.g. all transports starting with "scheduler_")
    $ php bin/console messenger:consume scheduler_.*

    # mix regular expressions and explicit transport names
    $ php bin/console messenger:consume high_priority.* low_priority async

The first argument is the receiver's name (or service id if you routed to a
custom service). By default, the command will run forever: looking for new messages
on your transport and handling them. This command is called your "worker".

You can also use regular expressions as the receiver's name to match multiple
transports at once. This is useful when you have multiple transports with similar
names, such as transports grouped by purpose or priority.

When a regular expression matches multiple transports, they are consumed in the
order of their :ref:`priority <messenger-prioritized-transports>` and then in the
order they are defined in your configuration. If you specify multiple receiver names
or regular expressions, they are processed in the order you provide them to the
command.

.. note::

    Regular expression matching only works when the command is not run in interactive mode.

.. versionadded:: 8.1

    Support for regular expressions as the receiver's name was introduced in Symfony 8.1.

If you want to consume messages from all available receivers, you can use the
command with the ``--all`` option:

.. code-block:: terminal

    $ php bin/console messenger:consume --all

When using ``--all``, you can exclude specific receivers using the ``--exclude-receivers``
option (shortcut ``-eq``):

.. code-block:: terminal

    $ php bin/console messenger:consume --all --exclude-receivers=async_priority_low --exclude-receivers=failed

.. note::

    The ``--exclude-receivers`` option can only be used together with ``--all``.
    Also, you cannot exclude all receivers.

Sometimes your application sends messages to a transport that only another
application must consume. Set the ``consumable`` option of that transport to
``false`` so your workers don't consume those messages by accident:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    # the billing application consumes this transport
                    billing:
                        dsn: '%env(BILLING_TRANSPORT_DSN)%'
                        consumable: false

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        // the billing application consumes this transport
                        'billing' => [
                            'dsn' => env('BILLING_TRANSPORT_DSN'),
                            'consumable' => false,
                        ],
                    ],
                ],
            ],
        ]);

The ``messenger:consume`` command ignores these transports when using the
``--all`` option or a regular expression, and doesn't include them in the list
of transports that it shows when you don't pass any name. You can still consume
them by passing their exact names:

.. code-block:: terminal

    # this consumes the "billing" transport even if its "consumable" option is false
    $ php bin/console messenger:consume async billing

.. versionadded:: 8.3

    The ``consumable`` transport option was introduced in Symfony 8.3.

Messages that take a long time to process may be redelivered prematurely because
some transports assume that an unacknowledged message is lost. To prevent this
issue, use the ``--keepalive`` command option to specify an interval (in seconds;
default value = ``5``) at which the message is marked as "in progress". This prevents
the message from being redelivered until the worker completes processing it:

.. code-block:: terminal

    $ php bin/console messenger:consume --keepalive

.. note::

    This option is only available for the following transports: Amazon SQS,
    AMPHP SQL, AMQP, Beanstalkd, Doctrine, MongoDB and Redis.

.. _messenger-concurrency:

By default, the worker handles one message at a time. Use the ``--concurrency``
option to handle several messages in parallel. This option requires the
`amphp/parallel`_ package:

.. code-block:: terminal

    $ composer require amphp/parallel

    # handle up to 4 messages at the same time
    $ php bin/console messenger:consume async --concurrency=4

The worker starts a pool of child processes (or threads, when the ``parallel``
PHP extension is installed) that boot your application and handle one message
at a time. The worker still fetches messages from the transport itself, so it
uses a single connection to the transport.

Messages handled by a :ref:`batch handler <messenger-handler-batch>` are always
sent to the same child for a given bus, transport and message class, so they are
handled one after the other. To handle them in parallel, run several workers.

.. versionadded:: 8.2

    The ``--concurrency`` option was introduced in Symfony 8.2.

In each call to the transport, the worker fetches as many messages as the value
of ``--concurrency`` (one message by default). Use the ``--fetch-size`` option
to change this number (e.g. to fetch more messages per call and reduce the
number of round trips to the transport):

.. code-block:: terminal

    $ php bin/console messenger:consume async --fetch-size=8

This is especially useful with transports that support fetching multiple
messages in a single call, such as AMPHP SQL, Amazon SQS, Redis, AMQP and
Doctrine.

.. versionadded:: 8.1

    The ``--fetch-size`` option was introduced in Symfony 8.1.

When a worker stops gracefully, it releases the messages that it fetched but
didn't start handling, so other workers can handle them right away. For example,
if a worker fetches eight messages and stops after handling two, other workers
can handle the remaining six messages without waiting for the
``redeliver_timeout`` of the Doctrine transport. Only the Doctrine transport
supports this feature. To support it in a custom transport, make its receiver
implement :class:`Symfony\\Component\\Messenger\\Transport\\Receiver\\ReleasableReceiverInterface`.

.. versionadded:: 8.3

    The release of fetched messages when a worker stops was introduced in
    Symfony 8.3.

.. tip::

    In a development environment and if you're using the Symfony CLI tool,
    you can configure workers to be automatically run along with the webserver.
    You can find more information in the
    :ref:`Symfony CLI Workers <symfony-server_configuring-workers>` documentation.

.. tip::

    To properly stop a worker, throw an instance of
    :class:`Symfony\\Component\\Messenger\\Exception\\StopWorkerException`.

.. _messenger-deploying-to-production:

Deploying to Production
~~~~~~~~~~~~~~~~~~~~~~~

In production, there are a few important things to think about:

**Use a Process Manager like Supervisor or systemd to keep your worker(s) running**

You'll want one or more "workers" running at all times. To do that, use a
process control system like :ref:`Supervisor <messenger-supervisor>`
or :ref:`systemd <messenger-systemd>`.

**Don't Let Workers Run Forever**

Some services (like Doctrine's ``EntityManager``) will consume more memory over
time. So, instead of allowing your worker to run forever, use a flag like
``messenger:consume --limit=10`` to tell your worker to only handle 10 messages
before exiting (then the process manager will create a new process). There are
also other options like ``--memory-limit=128M`` and ``--time-limit=3600``.

If you run the :class:`Symfony\\Component\\Messenger\\Worker` class in your own
code instead of using the ``messenger:consume`` command, set the time limit with
the ``time_limit`` option::

    // the time limit is defined in seconds
    $worker->run(['time_limit' => 3600]);

.. deprecated:: 8.1

    The :class:`Symfony\\Component\\Messenger\\EventListener\\StopWorkerOnTimeLimitListener`
    class was deprecated in Symfony 8.1 in favor of the ``time_limit`` option.

**Handle the Pending Messages and Exit**

In cron jobs, CI pipelines or deployment scripts, you may want a worker that
handles the messages already waiting in the transports and then exits, instead
of waiting for new ones. Use the ``--stop-when-empty`` option:

.. code-block:: terminal

    $ php bin/console messenger:consume async --stop-when-empty

When the transports are empty, the worker doesn't exit immediately. First, it
finishes the messages still being handled (when using
:ref:`--concurrency <messenger-concurrency>`) and the messages waiting in
:ref:`batch handlers <messenger-handler-batch>`. Then, it checks the transports
again, so it also handles the messages dispatched by those handlers.

The worker doesn't wait for delayed messages, including the failed messages
waiting for their retry delay, nor for the transports that are
:ref:`cooling down after failures <messenger-cooldown>`. Their messages stay in
the transport until another worker handles them.

.. warning::

    The :ref:`Amazon SQS transport <messenger-amazon-sqs-transport>` stops
    waiting for messages after ``poll_timeout`` seconds (``0.1`` by default).
    If SQS takes longer to respond, the worker considers the queue empty and
    exits without handling its messages. Set ``poll_timeout`` to a value close
    to ``wait_time`` to avoid this.

.. versionadded:: 8.2

    The ``--stop-when-empty`` option was introduced in Symfony 8.2.

**Stopping Workers That Encounter Errors**

If a worker dependency like your database server is down, or a timeout is reached,
you can try to add :ref:`reconnect logic <middleware-doctrine>`, or stop
the worker if it receives too many errors with the ``--failure-limit`` option
of the ``messenger:consume`` command. You can also make the worker
:ref:`stop consuming a transport for a while <messenger-cooldown>` after several
failures in a row.

**Restart Workers on Deploy**

Each time you deploy, restart all worker processes so they pick up the new code.
To do this, run ``messenger:stop-workers`` after the new code is on disk and
the cache is warmed up, but before traffic shifts. This sets a cache flag that
tells each worker to finish its current message and exit cleanly. The process
manager then restarts them against the new codebase:

.. code-block:: terminal

    # in your deployment script, after code deploy and cache warmup:
    $ php bin/console messenger:stop-workers

The command uses the :ref:`app cache <cache-configuration-with-frameworkbundle>`
internally. If your application runs on multiple hosts, configure the app cache
to use a shared adapter (for example Redis) so that all web and worker processes
use the same cache.

Pass one or more transport names to stop only the workers that consume them:

.. code-block:: terminal

    # workers that consume other transports keep running
    $ php bin/console messenger:stop-workers async

To stop workers from your own code (e.g. after changing some data that workers
load only once when they start), call the invokable
:class:`Symfony\\Component\\Messenger\\WorkerRestarter` service. Read
:ref:`how to modify a schedule <scheduler-modify-schedule>` for an example.

.. versionadded:: 8.2

    The option to stop only the workers of some transports and the
    ``WorkerRestarter`` class were introduced in Symfony 8.2.

.. note::

    In a Kubernetes environment, a rolling restart of the worker ``Deployment``
    achieves the same result, but only if ``terminationGracePeriodSeconds`` is
    long enough for the longest-running handler to complete before the pod is
    replaced. ``SIGKILL`` does not give workers a chance to finish the current
    message, which can leave a handler mid-execution.

**Use the Same Cache Between Deploys**

If your deploy strategy involves the creation of new target directories, you
should set a value for the :ref:`cache.prefix_seed <reference-cache-prefix-seed>`
configuration option in order to use the same cache namespace between deployments.
Otherwise, the ``cache.app`` pool will use the value of the ``kernel.project_dir``
parameter as base for the namespace, which will lead to different namespaces
each time a new deployment is made.

.. _messenger-prioritized-transports:

Prioritized Transports
~~~~~~~~~~~~~~~~~~~~~~

Use separate transports for message types with different latency requirements,
failure modes, or retry windows. When multiple message types share the same
transport, a slow or failing handler for one type can delay all others in the
same queue.

For example, if catalog sync messages and payment confirmations are routed to
the same transport, a slow product feed handler could delay payment confirmations
for customers going through checkout.

Consider assigning each transport its own worker so that failures or slowdowns
in one message flow do not affect others:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    async_priority_high:
                        dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                        options:
                            # queue_name is specific to the doctrine transport
                            queue_name: high

                            # for AMQP send to a separate exchange then queue
                            #exchange:
                            #    name: high
                            #queues:
                            #    messages_high: ~
                            # for redis try "group"
                    async_priority_low:
                        dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                        options:
                            queue_name: low

                routing:
                    'App\Message\SmsNotification': async_priority_low
                    'App\Message\NewUserWelcomeEmail': async_priority_high

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Message\NewUserWelcomeEmail;
        use App\Message\SmsNotification;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'async_priority_high' => [
                            'dsn' => env('MESSENGER_TRANSPORT_DSN'),
                            'options' => [
                                // queue_name is specific to the doctrine transport
                                'queue_name' => 'high',

                                // for AMQP send to a separate exchange then queue
                                // 'exchange' => [
                                //    'name' => 'high',
                                // ],
                                // 'queues' => [
                                //    'messages_high' => null,
                                // ],
                                // for redis try "group"
                            ],
                        ],
                        'async_priority_low' => [
                            'dsn' => env('MESSENGER_TRANSPORT_DSN'),
                            'options' => [
                                'queue_name' => 'low',
                            ],
                        ],
                    ],
                    'routing' => [
                        SmsNotification::class => 'async_priority_low',
                        NewUserWelcomeEmail::class => 'async_priority_high',
                    ],
                ],
            ],
        ]);

You can then run individual workers for each transport or instruct one worker
to handle messages in a priority order:

.. code-block:: terminal

    $ php bin/console messenger:consume async_priority_high async_priority_low

The worker will always first look for messages waiting on ``async_priority_high``. If
there are none, *then* it will consume messages from ``async_priority_low``.

The order of the transports passed to the command only applies to that command.
To define the order in the application configuration, use the ``priority``
option of each transport. When using the ``--all`` option or a regular
expression as the receiver's name, the worker consumes the transports with the
highest priority first:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    async_priority_high:
                        dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                        # ...
                        priority: 10
                    async_priority_low:
                        dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                        # ...
                        # the default priority is 0
                        priority: 0

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'async_priority_high' => [
                            'dsn' => env('MESSENGER_TRANSPORT_DSN'),
                            // ...
                            'priority' => 10,
                        ],
                        'async_priority_low' => [
                            'dsn' => env('MESSENGER_TRANSPORT_DSN'),
                            // ...
                            // the default priority is 0
                            'priority' => 0,
                        ],
                    ],
                ],
            ],
        ]);

Transports with the same priority are consumed in the order they are defined in
the configuration. The ``priority`` option doesn't apply to the transport names
passed to the command, which are always consumed in the order you provide them.

.. versionadded:: 8.2

    The ``priority`` transport option was introduced in Symfony 8.2.

Prioritized Messages
~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.1

    The ``AmqpPriorityStamp`` was introduced in Symfony 8.1.

By default, Messenger uses first-in, first-out ordering, so messages are
received in the same order they were sent, except for delayed messages.

:ref:`Prioritized transports <messenger-prioritized-transports>` provide basic
priority support, but only across different message types. When using the
:ref:`AMQP <messenger-amqp-transport>` or :ref:`Beanstalkd <messenger-beanstalkd-transport>`
transports, you can prioritize messages of the same type using a
:ref:`stamp <messenger-envelopes-stamps>` specific to each transport.

When using the **AMQP** transport, add the
:class:`Symfony\\Component\\Messenger\\Bridge\\Amqp\\Transport\\AmqpPriorityStamp`::

    use Symfony\Component\Messenger\Bridge\Amqp\Transport\AmqpPriorityStamp;
    use Symfony\Component\Messenger\Envelope;

    $bus->dispatch(
        // priorities range from 0 (lowest) to 255 (highest)
        (new Envelope($message))->with(new AmqpPriorityStamp(255))
    );

``AmqpPriorityStamp`` can be combined with ``DelayStamp``. When the delay
expires, the message is delivered before any lower-priority messages already in
the queue::

    use Symfony\Component\Messenger\Bridge\Amqp\Transport\AmqpPriorityStamp;
    use Symfony\Component\Messenger\Envelope;
    use Symfony\Component\Messenger\Stamp\DelayStamp;

    $bus->dispatch(
        (new Envelope($message))->with(
            new AmqpPriorityStamp(255),
            new DelayStamp(5000)
        )
    );

Priority queues must be explicitly enabled in the configuration of the AMQP
transport:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    async:
                        dsn: "%env(MESSENGER_TRANSPORT_DSN)%"
                        options:
                            queues:
                                messenger:
                                    arguments:
                                        x-max-priority: 255

    .. code-block:: php

        // config/packages/messenger.php
        use Symfony\Config\FrameworkConfig;

        return static function (FrameworkConfig $framework): void {
            $framework->messenger()
                ->transport('async')
                ->dsn('%env(MESSENGER_TRANSPORT_DSN)%')
                ->options([
                    'queues' => [
                        'messenger' => [
                            'arguments' => ['x-max-priority' => 255],
                        ],
                    ],
                ]);
        };

.. warning::

    ``x-max-priority`` cannot be changed on an existing RabbitMQ queue.
    Messenger will fail to auto-setup, and priorities won't work. Create a new
    queue instead.

.. note::

    RabbitMQ recommends using `no more than 10 priority levels`_. For example:
    ``255`` for high, ``127`` for medium, and ``0`` for low. More levels may
    impact performance.

When using the **Beanstalkd** transport, no additional configuration is
required. Add the ``BeanstalkdPriorityStamp`` as explained in the
:ref:`Beanstalkd transport <messenger-beanstalkd-transport>` section.

.. _messenger-limit-queues:

Limit Consuming to Specific Queues
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Some transports (notably AMQP) have the concept of exchanges and queues. A Symfony
transport is always bound to an exchange. By default, the worker consumes from all
queues attached to the exchange of the specified transport. However, there are use
cases where you want a worker to only consume from specific queues.

You can limit the worker to only process messages from specific queue(s):

.. code-block:: terminal

    $ php bin/console messenger:consume my_transport --queues=fasttrack

    # you can pass the --queues option more than once to process multiple queues
    $ php bin/console messenger:consume my_transport --queues=fasttrack1 --queues=fasttrack2

.. note::

    To allow using the ``queues`` option, the receiver must implement the
    :class:`Symfony\\Component\\Messenger\\Transport\\Receiver\\QueueReceiverInterface`.

.. _messenger-message-count:

Checking the Number of Queued Messages Per Transport
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Run the ``messenger:stats`` command to know how many messages are in the "queues"
of some or all transports:

.. code-block:: terminal

    # displays the number of queued messages in all transports
    $ php bin/console messenger:stats

    # shows stats only for some transports
    $ php bin/console messenger:stats my_transport_name other_transport_name

    # you can also output the stats in JSON format
    $ php bin/console messenger:stats --format=json
    $ php bin/console messenger:stats my_transport_name other_transport_name --format=json

.. note::

    In order for this command to work, the configured transport's receiver must implement
    :class:`Symfony\\Component\\Messenger\\Transport\\Receiver\\MessageCountAwareInterface`.

Inspecting Pending Messages
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Run the ``messenger:show`` command to see the messages waiting to be consumed
in a transport (e.g. to debug a worker that's stuck or a growing queue):

.. code-block:: terminal

    # see the pending messages of the "async" transport
    $ php bin/console messenger:show --transport=async

    # see the first 10 messages
    $ php bin/console messenger:show --transport=async --max=10

    # see only App\Message\MyMessage messages
    $ php bin/console messenger:show --transport=async --class-filter='App\Message\MyMessage'

    # see the number of messages by message class
    $ php bin/console messenger:show --transport=async --stats

    # see details about a specific message
    $ php bin/console messenger:show --transport=async 20

This command works only with transports whose receiver implements
:class:`Symfony\\Component\\Messenger\\Transport\\Receiver\\ListableReceiverInterface`.
To inspect the messages that failed, use the ``messenger:failed:show`` command
explained in :ref:`messenger-failure-transport`.

.. versionadded:: 8.2

    The ``messenger:show`` command was introduced in Symfony 8.2.

.. _messenger-supervisor:

Supervisor Configuration
~~~~~~~~~~~~~~~~~~~~~~~~

Supervisor is a great tool to guarantee that your worker process(es) is
*always* running (even if it closes due to failure, hitting a message limit
or thanks to ``messenger:stop-workers``). You can install it on Ubuntu, for
example, via:

.. code-block:: terminal

    $ sudo apt-get install supervisor

Supervisor configuration files typically live in a ``/etc/supervisor/conf.d``
directory. For example, you can create a new ``messenger-worker.conf`` file
there to make sure that 2 instances of ``messenger:consume`` are running at all
times:

.. code-block:: ini

    ;/etc/supervisor/conf.d/messenger-worker.conf
    [program:messenger-consume]
    command=php /path/to/your/app/bin/console messenger:consume async --time-limit=3600
    user=ubuntu
    numprocs=2
    startsecs=0
    autostart=true
    autorestart=true
    startretries=10
    process_name=%(program_name)s_%(process_num)02d

Change the ``async`` argument to use the name of your transport (or transports)
and ``user`` to the Unix user on your server.

.. warning::

    During a deployment, something might be unavailable (e.g. the
    database) causing the consumer to fail to start. In this situation,
    Supervisor will try ``startretries`` number of times to restart the
    command. Make sure to change this setting to avoid getting the command
    in a FATAL state, which will never restart again.

    On each restart, Supervisor increases the delay by 1 second. For instance, if
    the value is ``10``, it will wait 1 sec, 2 sec, 3 sec, etc. This gives the
    service a total of 55 seconds to become available again. Increase the
    ``startretries`` setting to cover the maximum expected downtime.

If you use the Redis Transport, note that each worker needs a unique consumer
name to avoid the same message being handled by multiple workers. One way to
achieve this is to set an environment variable in the Supervisor configuration
file, which you can then refer to in ``messenger.yaml``
(see the :ref:`Redis section <messenger-redis-transport>` below):

.. code-block:: ini

    environment=MESSENGER_CONSUMER_NAME=%(program_name)s_%(process_num)02d

Next, tell Supervisor to read your config and start your workers:

.. code-block:: terminal

    $ sudo supervisorctl reread

    $ sudo supervisorctl update

    $ sudo supervisorctl start messenger-consume:*

    # If you deploy an update of your code, make sure to restart your workers
    # to run the new code
    $ sudo supervisorctl restart messenger-consume:*

See the `Supervisor docs`_ for more details.

Graceful Shutdown
.................

If you install the `PCNTL`_ PHP extension in your project, workers will handle
the ``SIGTERM`` or ``SIGINT`` POSIX signals to finish processing their current
message before terminating.

Sending ``SIGINT`` a second time, by pressing ``Ctrl+C`` again, stops
``messenger:consume`` and ``messenger:failed:retry`` immediately instead of
waiting for the current message. The command then exits with code ``130``,
unless something else already set an exit code. This is useful while developing,
when a handler takes long enough that waiting for it is not worth it; in
production, let the first signal do its work so the message is not left
half-processed.

.. versionadded:: 8.2

    Exiting immediately on a second ``SIGINT`` was introduced in Symfony 8.2.

However, you might prefer to use different POSIX signals for graceful shutdown.
You can override default ones by setting the ``framework.messenger.stop_worker_on_signals``
configuration option:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                stop_worker_on_signals:
                    - SIGTERM
                    - SIGINT
                    - SIGUSR1

            # ...

    .. code-block:: xml

        <!-- config/packages/messenger.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <container xmlns="http://symfony.com/schema/dic/services"
            xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xmlns:framework="http://symfony.com/schema/dic/symfony"
            xsi:schemaLocation="http://symfony.com/schema/dic/services
                https://symfony.com/schema/dic/services/services-1.0.xsd
                http://symfony.com/schema/dic/symfony
                https://symfony.com/schema/dic/symfony/symfony-1.0.xsd">

            <framework:config>
                <framework:messenger>
                    <!-- ... -->

                    <framework:stop-worker-on-signals signal="SIGTERM"/>
                    <framework:stop-worker-on-signals signal="SIGINT"/>
                    <framework:stop-worker-on-signals signal="SIGUSR1"/>
                </framework:messenger>
            </framework:config>
        </container>

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'stop_worker_on_signals' => [
                        'SIGTERM',
                        'SIGINT',
                        'SIGUSR1',
                    ],
                ],
            ],
        ]);

In some cases the ``SIGTERM`` signal is sent by Supervisor itself (e.g. stopping
a Docker container having Supervisor as its entrypoint). In these cases you
need to add a ``stopwaitsecs`` key to the program configuration (with a value
of the desired grace period in seconds) in order to perform a graceful shutdown:

.. code-block:: ini

    [program:x]
    stopwaitsecs=20

.. _messenger-systemd:

Systemd Configuration
~~~~~~~~~~~~~~~~~~~~~

While Supervisor is a great tool, it has the disadvantage that you need system
access to run it. Systemd has become the standard on most Linux distributions,
and has a good alternative called *user services*.

Systemd user service configuration files typically live in a ``~/.config/systemd/user``
directory. For example, you can create a new ``messenger-worker.service`` file. Or a
``messenger-worker@.service`` file if you want more instances running at the same time:

.. code-block:: ini

    [Unit]
    Description=Symfony messenger-consume %i

    [Service]
    ExecStart=php /path/to/your/app/bin/console messenger:consume async --time-limit=3600
    # for Redis, set a custom consumer name for each instance
    Environment="MESSENGER_CONSUMER_NAME=symfony-%n-%i"
    Restart=always
    RestartSec=30

    [Install]
    WantedBy=default.target

Now, tell systemd to enable and start one worker:

.. code-block:: terminal

    $ systemctl --user enable messenger-worker@1.service
    $ systemctl --user start messenger-worker@1.service

    # to enable and start 20 workers
    $ systemctl --user enable messenger-worker@{1..20}.service
    $ systemctl --user start messenger-worker@{1..20}.service

If you change your service config file, you need to reload the daemon:

.. code-block:: terminal

    $ systemctl --user daemon-reload

To restart all your consumers:

.. code-block:: terminal

    $ systemctl --user restart messenger-consume@*.service

The systemd user instance is only started after the first login of the
particular user. Consumers often need to start on system boot instead.
Enable lingering on the user to activate that behavior:

.. code-block:: terminal

    $ loginctl enable-linger <your-username>

Logs are managed by journald and can be read with the journalctl
command:

.. code-block:: terminal

    # follow logs of consumer number 11
    $ journalctl -f --user-unit messenger-consume@11.service

    # follow logs of all consumers
    $ journalctl -f --user-unit messenger-consume@*

    # follow all logs from your user services
    $ journalctl -f _UID=$UID

See the `systemd docs`_ for more details.

.. note::

    You need elevated privileges to run the ``journalctl`` command. Otherwise,
    add your user to the ``systemd-journal`` group:

    .. code-block:: terminal

        $ sudo usermod -a -G systemd-journal <your-username>

Stateless Worker
~~~~~~~~~~~~~~~~

PHP is designed to be stateless; there are no shared resources across different
requests. In an HTTP context, PHP cleans up everything after sending the response, so
you can decide to not take care of services that may leak memory.

On the other hand, it's common for workers to process messages sequentially in
long-running CLI processes which don't finish after processing a single message.
Beware of service states to prevent information and/or memory leakage as
Symfony will inject the same instance of a service in all messages, preserving
the internal state of the services.

However, certain Symfony services, such as the Monolog
:ref:`fingers crossed handler <logging-handler-fingers_crossed>`, leak by design.
Symfony provides a **service reset** feature to solve this problem. When resetting
the container automatically between two messages, Symfony looks for any services
implementing :class:`Symfony\\Contracts\\Service\\ResetInterface` (including your
own services) and calls their ``reset()`` method so they can clean up their internal state.

If a service is not stateless and you want to reset its properties after each message, then
the service must implement :class:`Symfony\\Contracts\\Service\\ResetInterface` where you can reset the
properties in the ``reset()`` method.

The service must remain usable after each reset, because the worker keeps using
the same instance for the next messages. Read
:ref:`service-container-resetting-services` to learn more about this feature.

If you don't want to reset the container, add the ``--no-reset`` option when
running the ``messenger:consume`` command.

Instead of disabling the reset entirely, you can also configure the reset to
happen every N messages by passing a number to the ``--no-reset`` option. This
is useful when resetting after every message is too expensive, but never
resetting leads to memory leaks or stale state:

.. code-block:: terminal

    # reset services every 100 messages instead of after each one
    $ php bin/console messenger:consume async --no-reset=100

.. versionadded:: 8.1

    The ability to pass a number to the ``--no-reset`` option was introduced in Symfony 8.1.

Custom Message Execution Strategy
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.1

    The ``MessageExecutionStrategyInterface`` was introduced in Symfony 8.1.

By default, the worker processes messages synchronously using
:class:`Symfony\\Component\\Messenger\\Execution\\SyncMessageExecutionStrategy`.

When using the :ref:`--concurrency option <messenger-concurrency>`, the worker
uses :class:`Symfony\\Component\\Messenger\\Execution\\ParallelExecutionStrategy`
instead to process messages in parallel. To process messages in some other way,
implement
:class:`Symfony\\Component\\Messenger\\Execution\\MessageExecutionStrategyInterface`
and pass an instance to the ``Worker`` constructor::

    use Symfony\Component\Messenger\Envelope;
    use Symfony\Component\Messenger\Execution\MessageExecutionStrategyInterface;

    class MyCustomExecutionStrategy implements MessageExecutionStrategyInterface
    {
        public function execute(Envelope $envelope, string $transportName, callable $onHandled): void
        {
            // custom execution logic
        }

        // ... implement the remaining interface methods
    }

.. _messenger-rate-limited-transport:

Rate Limited Transport
~~~~~~~~~~~~~~~~~~~~~~

Sometimes you might need to rate limit your message worker. You can configure a
rate limiter on a transport (requires the :doc:`RateLimiter component </rate_limiter>`)
by setting its ``rate_limiter`` option:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    async:
                        rate_limiter: your_rate_limiter_name

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'async' => [
                            'rate_limiter' => 'your_rate_limiter_name',
                        ],
                    ],
                ],
            ],
        ]);

.. warning::

    When a rate limiter is configured on a transport, it will block the whole
    worker when the limit is hit. You should make sure you configure a dedicated
    worker for a rate limited transport to avoid blocking other transports.

.. _messenger-retries-failures:

Retries & Failures
------------------

If an exception is thrown while consuming a message from a transport it will
automatically be re-sent to the transport to be tried again. By default, a message
will be retried 3 times before being discarded or
:ref:`sent to the failure transport <messenger-failure-transport>`. Each retry
will also be delayed, in case the failure was due to a temporary issue. All of
this is configurable for each transport:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    async_priority_high:
                        dsn: '%env(MESSENGER_TRANSPORT_DSN)%'

                        # retry strategy configuration
                        retry_strategy:
                            max_retries: 3
                            # time to wait before the first retry (in milliseconds)
                            delay: 1000
                            # multiplier applied to the delay on each subsequent retry
                            # (e.g. with a 1000 ms delay, a 2 multiplier means: 1s, 2s, 4s, ...)
                            multiplier: 2
                            # maximum delay allowed regardless of the multiplier (0 means no limit)
                            max_delay: 10000
                            # randomness factor (between 0 and 1.0) added to each delay to
                            # prevent multiple failed messages from being retried simultaneously
                            jitter: 0.1
                            # override the entire retry strategy with a custom service that
                            # implements Symfony\Component\Messenger\Retry\RetryStrategyInterface
                            # service: null

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'async_priority_high' => [
                            'dsn' => env('MESSENGER_TRANSPORT_DSN'),
                        ],
                        'retry_strategy' => [
                            'max_retries' => 3,
                            // time to wait before the first retry (in milliseconds)
                            'delay' => 1000,
                            // multiplier applied to the delay on each subsequent retry
                            // (e.g. with a 1000 ms delay, a 2 multiplier means: 1s, 2s, 4s, ...)
                            'multiplier' => 2,
                            // maximum delay allowed regardless of the multiplier (0 means no limit)
                            'max_delay' => 0,
                            // randomness factor (between 0 and 1.0) added to each delay to
                            // prevent multiple failed messages from being retried simultaneously
                            'jitter' => 0.1,
                            // override the entire retry strategy with a custom service that
                            // implements Symfony\Component\Messenger\Retry\RetryStrategyInterface
                            // 'service' => null,
                        ],
                    ],
                ],
            ],
        ]);

.. tip::

    If failures in your application involve external services, including
    rate-limiting issues, the default retry window may be too short. Consider
    increasing ``max_retries``, ``delay``, ``multiplier``, and ``max_delay`` to
    better match your use case, or
    :ref:`cool down the transport <messenger-cooldown>` so the next messages
    don't use up their retries while the service is down.

.. tip::

    Symfony triggers a :class:`Symfony\\Component\\Messenger\\Event\\WorkerMessageRetriedEvent`
    when a message is retried so you can run your own logic.

.. note::

    Thanks to :class:`Symfony\\Component\\Messenger\\Stamp\\SerializedMessageStamp`,
    the serialized form of the message is saved, which prevents serializing it
    again if the message is later retried.

.. _messenger-cooldown:

Cooling Down a Transport After Failures
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``cooldown_strategy`` option was introduced in Symfony 8.2.

When messages fail because a service they depend on is down or rate limited,
the next messages of the transport will probably fail too and use up their
retries. Enable the ``cooldown_strategy`` option of the transport to make the
worker stop consuming it for a while after several failures in a row. In the
meantime, the worker keeps consuming its other transports:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    async_api:
                        dsn: '%env(MESSENGER_TRANSPORT_DSN)%'

                        # set it to ~ to use the default values
                        cooldown_strategy:
                            # number of failures in a row that start a cooldown
                            failure_threshold: 5
                            # duration of the first cooldown (in milliseconds)
                            delay: 1000
                            # multiplier for each further failure in a row
                            multiplier: 2
                            # maximum duration of a cooldown (0 means no limit)
                            max_delay: 60000
                            # randomness factor (between 0 and 1.0)
                            jitter: 0.1

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'async_api' => [
                            'dsn' => env('MESSENGER_TRANSPORT_DSN'),

                            // set it to true to use the default values
                            'cooldown_strategy' => [
                                // number of failures in a row that start a cooldown
                                'failure_threshold' => 5,
                                // duration of the first cooldown (in milliseconds)
                                'delay' => 1000,
                                // multiplier for each further failure in a row
                                'multiplier' => 2,
                                // maximum duration of a cooldown (0 means no limit)
                                'max_delay' => 60000,
                                // randomness factor (between 0 and 1.0)
                                'jitter' => 0.1,
                            ],
                        ],
                    ],
                ],
            ],
        ]);

With this configuration, five failures in a row pause the transport for one
second, and each further failure in a row pauses it again for twice as long, up
to one minute. A message handled successfully resets the count. The worker
retries the failed messages as usual, and the next messages wait in the
transport until the cooldown ends.

A cooldown lasts at least the :ref:`retry delay <messenger-forcing-retrying>`
that the failure asks for, but never longer than ``max_delay``. For example,
when a rate-limited API responds with a ``Retry-After`` header of 30 seconds
and the handler uses it as the retry delay, the first cooldown lasts 30 seconds
instead of one second.

Failures that forbid a retry don't count, because the message itself caused
them. For example, when a handler throws an
:class:`Symfony\\Component\\Messenger\\Exception\\UnrecoverableMessageHandlingException`
because the message refers to an order that no longer exists, the next messages
can still succeed. The failures that happen during a cooldown don't count
either, because their messages were already being handled when the cooldown
started.

When fetching messages from the transport fails, for example while the broker
restarts, the worker logs the error and counts it as a failure. Without the
``cooldown_strategy`` option, this error stops the worker.

Each worker counts its own failures and cools down on its own. The worker
checks the cooldown before each fetch, so it still handles the messages it
already fetched (see the ``--fetch-size`` option) and the messages it handles in
parallel (see the :ref:`--concurrency option <messenger-concurrency>`).

For other needs, such as sharing a cooldown between all workers, set the
``cooldown_strategy`` option to the id of a service implementing
:class:`Symfony\\Component\\Messenger\\Cooldown\\CooldownStrategyInterface`.
The worker calls its ``checkStatus()`` method before each fetch from the
transport. It reports each handled message with ``recordSuccess()``, and each
failed message or fetch with ``recordFailure()``.

.. tip::

    Symfony triggers a :class:`Symfony\\Component\\Messenger\\Event\\WorkerTransportCoolingDownEvent`
    when a worker starts skipping a transport because it is cooling down.

Avoiding Retrying
~~~~~~~~~~~~~~~~~

Sometimes handling a message might fail in a way that you *know* is permanent
and should not be retried. If you throw
:class:`Symfony\\Component\\Messenger\\Exception\\UnrecoverableMessageHandlingException`,
the message will not be retried.

.. note::

    Messages that will not be retried will still show up in the configured failure transport.
    If you want to avoid that, consider handling the error yourself and letting the handler
    end successfully.

.. _messenger-forcing-retrying:

Forcing Retrying
~~~~~~~~~~~~~~~~

Sometimes handling a message must fail in a way that you *know* is temporary
and must be retried. If you throw
:class:`Symfony\\Component\\Messenger\\Exception\\RecoverableMessageHandlingException`,
the message will always be retried infinitely and the ``max_retries`` setting will be ignored.

You can define a custom retry delay in milliseconds (e.g., to use the value from
the ``Retry-After`` header in an HTTP response) by setting the ``retryDelay``
argument in the constructor of the ``RecoverableMessageHandlingException``.

If you want to override the delay but still give up after ``max_retries`` (for
example, when a rate-limited API responds with a ``Retry-After`` header but you
don't want to retry indefinitely), pass ``forceRetry: false`` to the constructor::

    throw new RecoverableMessageHandlingException(
        'Rate limited by the remote API',
        retryDelay: 5000,
        forceRetry: false,
    );

.. versionadded:: 8.1

    The ``forceRetry`` argument of ``RecoverableMessageHandlingException`` was
    introduced in Symfony 8.1.

.. _messenger-failure-transport:

Saving & Retrying Failed Messages
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If a message fails it is retried multiple times (``max_retries``) and then will
be discarded. To avoid this happening, you can instead configure a ``failure_transport``:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                # after retrying, messages will be sent to the "failed" transport
                failure_transport: failed

                transports:
                    # ... other transports

                    failed: 'doctrine://default?queue_name=failed'

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    // after retrying, messages will be sent to the "failed" transport
                    'failure_transport' => 'failed',

                    'transports' => [
                        // ... other transports
                        'failed' => 'doctrine://default?queue_name=failed',
                    ],
                ],
            ],
        ]);

In this example, if handling a message fails 3 times (default ``max_retries``),
it will then be sent to the ``failed`` transport. While you *can* use
``messenger:consume failed`` to consume this like a normal transport, you'll
usually want to manually view the messages in the failure transport and choose
to retry them:

.. code-block:: terminal

    # see all messages in the failure transport with a default limit of 50
    $ php bin/console messenger:failed:show

    # see the first 10 messages
    $ php bin/console messenger:failed:show --max=10

    # see only App\Message\MyMessage messages
    $ php bin/console messenger:failed:show --class-filter='App\Message\MyMessage'

    # see only messages that failed in the given time window (both bounds are
    # inclusive and accept any date format supported by DateTimeImmutable)
    $ php bin/console messenger:failed:show --failed-after='-1 hour'
    $ php bin/console messenger:failed:show --failed-after='2024-05-01 08:00' --failed-before='2024-05-01 09:30'

    # see the number of messages by message class
    $ php bin/console messenger:failed:show --stats

    # see details about a specific failure
    $ php bin/console messenger:failed:show 20 -vv

    # for each message, this command asks whether to retry, skip, or delete
    $ php bin/console messenger:failed:retry -vv

    # retry specific messages
    $ php bin/console messenger:failed:retry 20 30 --force

    # retry messages filtered by class and/or failure time; these filters
    # can't be combined with explicit message ids or with the --all option
    $ php bin/console messenger:failed:retry --class-filter='App\Message\MyMessage' --force
    $ php bin/console messenger:failed:retry --failed-before='yesterday 18:00' --force

    # send the messages through the bus again instead of handling them in this
    # command, so that the workers consuming their transport process them
    $ php bin/console messenger:failed:retry 20 30 --force --redispatch

    # remove a message without retrying it
    $ php bin/console messenger:failed:remove 20

    # remove messages without retrying them and show each message before removing it
    $ php bin/console messenger:failed:remove 20 30 --show-messages

    # remove all messages in the failure transport
    $ php bin/console messenger:failed:remove --all

    # remove only App\Message\MyMessage messages
    $ php bin/console messenger:failed:remove --class-filter='App\Message\MyMessage'

    # remove only messages that failed in the given time window
    # (both bounds are inclusive and accept any date format supported by DateTimeImmutable)
    $ php bin/console messenger:failed:remove --failed-after='2026-05-01 08:00' --failed-before='2026-05-01 09:30'

.. note::

    The failure time of a message is read from the ``RedeliveryStamp`` added by
    the retry mechanism. Messages that were never redelivered don't have this stamp,
    so the ``--failed-after`` and ``--failed-before`` options never select them.

.. versionadded:: 8.2

    The ``--failed-after`` and ``--failed-before`` options and the ``--class-filter``
    option of ``messenger:failed:retry`` were introduced in Symfony 8.2.

By default, ``messenger:failed:retry`` handles the messages in its own process.
Add the ``--redispatch`` option to dispatch them through the bus again instead:
they are routed to their configured transport and handled by the workers
consuming it, which is faster when the failure transport holds many messages.

A message is removed from the failure transport only once its redispatch
succeeded. If the dispatch fails, the command reports the error, leaves that
message in the failure transport and continues with the remaining ones.

.. versionadded:: 8.2

    The ``--redispatch`` option was introduced in Symfony 8.2.

If the message fails again, it will be re-sent back to the failure transport
due to the normal :ref:`retry rules <messenger-retries-failures>`. Once the max
retry has been hit, the message will be discarded permanently.

Managing Failed Messages from Your Code
.......................................

.. versionadded:: 8.2

    The ``FailedMessageRepository`` and ``FailedMessageFilter`` classes were
    introduced in Symfony 8.2.

The ``messenger:failed:*`` commands are built on top of the
:class:`Symfony\\Component\\Messenger\\Failure\\FailedMessageRepository`
service. Use it to list, inspect, remove or retry failed messages outside the
console (e.g. in the administration area of your application)::

    // src/Controller/Admin/FailedMessageController.php
    namespace App\Controller\Admin;

    use App\Message\SendInvoice;
    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Messenger\Failure\FailedMessageFilter;
    use Symfony\Component\Messenger\Failure\FailedMessageRepository;
    use Symfony\Component\Routing\Attribute\Route;

    class FailedMessageController extends AbstractController
    {
        public function __construct(
            private FailedMessageRepository $failedMessages,
        ) {
        }

        #[Route('/admin/failed-messages', name: 'admin_failed_messages')]
        public function list(): Response
        {
            // the SendInvoice messages that failed during the last day
            $filter = new FailedMessageFilter(
                SendInvoice::class,
                new \DateTimeImmutable('-1 day'),
            );

            // null selects the global failure transport; the limit applies to
            // the messages read from the transport, before filtering them
            $envelopes = $this->failedMessages->all(null, $filter, 50);

            return $this->render('admin/failed_messages.html.twig', [
                // null when the transport can't count its messages
                'totalCount' => $this->failedMessages->count(),
                'envelopes' => $envelopes,
            ]);
        }

        #[Route(
            '/admin/failed-messages/{id}/retry',
            name: 'admin_failed_message_retry',
            methods: ['POST'],
        )]
        public function retry(string $id): Response
        {
            if ($envelope = $this->failedMessages->find($id)) {
                // dispatches the message through the bus again and then removes
                // it from the failure transport (only if the dispatch succeeded)
                $this->failedMessages->redispatch($envelope);
            }

            return $this->redirectToRoute('admin_failed_messages');
        }
    }

Most methods of the repository accept an optional ``$transport`` argument with
the name of the failure transport to use. When you omit it, the repository uses
the global ``failure_transport``. If your application only defines
:ref:`failure transports per transport <messenger-multiple-failure-transports>`,
this argument is mandatory.

``find()`` and ``all()`` only work with failure transports that can list their
messages (check it with ``supportsListing()``). To get the id that ``find()``
expects (e.g. to generate the URL of the ``retry()`` action above), call the
static ``FailedMessageRepository::getMessageId()`` method with the envelope.
Use ``remove()`` to delete a message without retrying it.

``FailedMessageFilter`` works like the ``--class-filter``, ``--failed-after``
and ``--failed-before`` command options: it matches the exact message class and
a time window whose bounds are inclusive. Messages that were never redelivered
don't match any time window.

The ``FailedMessageRepository`` service only exists when your application
configures at least one failure transport.

.. _messenger-handler-idempotency:

Writing Idempotent Handlers
~~~~~~~~~~~~~~~~~~~~~~~~~~~

A message can be **delivered more than once** under normal operating conditions.
For example, a worker may process a message successfully but crash before
acknowledging it to the transport. In that case, the transport will redeliver
the message.

If running a handler twice produces different outcomes (for example charging
a customer twice, sending duplicate emails, or reducing inventory twice),
retry mechanisms cannot prevent those errors.

Whenever possible, design handlers to be naturally **idempotent**. This means
that running them multiple times should produce the same result as running them
once. For example, setting an absolute value (such as the current stock level
from an external feed) is safe to repeat, whereas decrementing a counter is not.

For operations that are inherently non-idempotent, such as payment processing,
include a **stable idempotency key** in the message. The key should be derived
from the business event, not generated at dispatch time, so that any redelivery
of the same logical event uses the same key::

    final class ProcessPayment
    {
        public function __construct(
            public readonly int $orderId,
            // the idempotencyKey is derived from the order and not generated at dispatch time
            // for example: "payment-{orderId}-{orderVersion}"
            public readonly string $idempotencyKey,
        ) {
        }
    }

In the handler, check the key before performing the operation and enforce a
database-level uniqueness constraint. The check helps avoid unnecessary work,
while the constraint protects against concurrent redeliveries::

    #[AsMessageHandler]
    final class ProcessPaymentHandler
    {
        public function __invoke(ProcessPayment $message): void
        {
            if ($this->paymentRepository->existsByIdempotencyKey($message->idempotencyKey)) {
                return;
            }

            // ... process payment, persist record with the idempotency key
        }
    }

.. note::

    A UUID generated at dispatch time is not suitable as an idempotency key.
    If the same business event is dispatched twice (for example because of a
    double form submission), each dispatch generates a different UUID and
    both executions will proceed. The key must remain stable across all
    dispatches of the same logical event.

.. _messenger-multiple-failure-transports:

Multiple Failed Transports
~~~~~~~~~~~~~~~~~~~~~~~~~~

Sometimes it is not enough to have a single, global ``failed transport`` configured
because some messages are more important than others. In those cases, you can
override the failure transport for only specific transports:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                # after retrying, messages will be sent to the "failed" transport
                # by default if no "failed_transport" is configured inside a transport
                failure_transport: failed_default

                transports:
                    async_priority_high:
                        dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                        failure_transport: failed_high_priority

                    # since no failed transport is configured, the one used will be
                    # the global "failure_transport" set
                    async_priority_low:
                        dsn: 'doctrine://default?queue_name=async_priority_low'

                    failed_default: 'doctrine://default?queue_name=failed_default'
                    failed_high_priority: 'doctrine://default?queue_name=failed_high_priority'

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    // after retrying, messages will be sent to the "failed" transport
                    // by default if no "failure_transport" is configured inside a transport
                    'failure_transport' => 'failed_default',

                    'transports' => [
                        'async_priority_high' => [
                            'dsn' => env('MESSENGER_TRANSPORT_DSN'),
                            'failure_transport' => 'failed_high_priority',
                        ],
                        // since no failed transport is configured, the one used will be
                        // the global "failure_transport" set
                        'async_priority_low' => [
                            'dsn' => 'doctrine://default?queue_name=async_priority_low',
                        ],
                        'failed_default' => 'doctrine://default?queue_name=failed_default',
                        'failed_high_priority' => 'doctrine://default?queue_name=failed_high_priority',
                    ],
                ],
            ],
        ]);

If there is no ``failure_transport`` defined globally or on the transport level,
the messages will be discarded after the number of retries.

The failed commands have an optional option ``--transport`` to specify
the ``failure_transport`` configured at the transport level.

.. code-block:: terminal

    # see all messages in "failure_transport" transport
    $ php bin/console messenger:failed:show --transport=failure_transport

    # retry specific messages from "failure_transport"
    $ php bin/console messenger:failed:retry 20 30 --transport=failure_transport --force

    # remove a message without retrying it from "failure_transport"
    $ php bin/console messenger:failed:remove 20 --transport=failure_transport

.. _messenger-decode-failures:

Handling Decode Failures
~~~~~~~~~~~~~~~~~~~~~~~~

When a message cannot be decoded (e.g. because its PHP class was removed or
renamed after a deployment), Messenger routes the undecodable message through
the normal retry/failure transport pipeline. Once the underlying issue is fixed,
retrying the message from the failure transport will automatically re-decode it.

Messenger decodes the message again with the serializer of the transport that
originally received it. That's why the failure transport must use the same
:ref:`serializer <messenger-serializer>` as the transports that send their
failed messages to it.

.. versionadded:: 8.1

    Before Symfony 8.1, messages that failed to decode threw a ``MessageDecodingFailedException``
    and were silently deleted from the queue. Now they are routed through the
    retry/failure transport instead, making them recoverable.

.. _messenger-transports-config:

Transport Configuration
-----------------------

Messenger supports a number of different transport types, each with their own
options. Options can be passed to the transport via a DSN string or configuration.

.. code-block:: env

    # .env
    MESSENGER_TRANSPORT_DSN=amqp://localhost/%2f/messages?auto_setup=false

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    my_transport:
                        dsn: "%env(MESSENGER_TRANSPORT_DSN)%"
                        options:
                            auto_setup: false

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'my_transport' => [
                            'dsn' => env('MESSENGER_TRANSPORT_DSN'),
                            'options' => ['auto_setup' => false],
                        ],
                    ],
                ],
            ],
        ]);

Options defined under ``options`` take precedence over ones defined in the DSN.

.. _messenger-amqp-transport:

AMQP Transport
~~~~~~~~~~~~~~

The AMQP transport uses the AMQP PHP extension to send messages to queues like
RabbitMQ. Install it by running:

.. code-block:: terminal

    $ composer require symfony/amqp-messenger

The AMQP transport DSN may look like this:

.. code-block:: env

    # .env
    MESSENGER_TRANSPORT_DSN=amqp://guest:guest@localhost:5672/%2f/messages

    # or use the AMQPS protocol
    MESSENGER_TRANSPORT_DSN=amqps://guest:guest@localhost/%2f/messages

If you want to use TLS/SSL encrypted AMQP, you must also provide a CA certificate.
Define the certificate path in the ``amqp.cacert`` PHP.ini setting
(e.g. ``amqp.cacert = /etc/ssl/certs``) or in the ``cacert`` parameter of the
DSN (e.g. ``amqps://localhost?cacert=/etc/ssl/certs/``).

The default port used by TLS/SSL encrypted AMQP is 5671, but you can overwrite
it in the ``port`` parameter of the DSN (e.g. ``amqps://localhost?cacert=/etc/ssl/certs/&port=12345``).

.. note::

    By default, the transport will automatically create any exchanges, queues and
    binding keys that are needed. That can be disabled, but some functionality
    may not work correctly (like delayed queues).
    To not autocreate any queues, you can configure a transport with ``queues: []``.

.. note::

    You can limit the consumer of an AMQP transport to only process messages
    from some queues of an exchange. See :ref:`messenger-limit-queues`.

The transport has a number of other options, including ways to configure
the exchange, queues, binding keys and more. See the documentation on
:class:`Symfony\\Component\\Messenger\\Bridge\\Amqp\\Transport\\Connection`.

The transport has a number of options:

``auto_setup`` (default: ``true``)
    Whether the exchanges and queues should be created automatically during
    send / get.

``cacert``
    Path to the CA cert file in PEM format.

``cert``
    Path to the client certificate in PEM format.

``channel_max``
    Specifies the highest channel number that the server permits. 0 means standard
    extension limit

``confirm_timeout``
    Timeout in seconds for confirmation; if none is specified, the transport will not
    wait for message confirmation. Note: 0 or greater seconds. May be
    fractional.

``connect_timeout``
    Connection timeout. Note: 0 or greater seconds. May be fractional.

``frame_max``
    The largest frame size that the server proposes for the connection,
    including frame header and end-byte. 0 means standard extension limit
    (depends on librabbitmq default frame size limit)

``heartbeat``
    The delay, in seconds, of the connection heartbeat that the server wants. 0
    means the server does not want a heartbeat. Note, librabbitmq has limited
    heartbeat support, which means heartbeats are checked only during blocking
    calls.

``host``
    Hostname of the AMQP service

``key``
    Path to the client key in PEM format.

``login``
    Username to use to connect to the AMQP service. You can also define it
    with the ``user`` option; if you define both, ``login`` takes precedence.

``password``
    Password to use to connect to the AMQP service

``persistent`` (default: ``'false'``)
    Whether the connection is persistent

``port``
    Port of the AMQP service

``prefetch_count`` (default: ``0``)
    Maximum number of unacknowledged messages that the broker sends to the
    consumer of each queue. With the default value, the transport fetches
    messages one by one, which requires a round trip to the broker per message.
    Any value greater than ``0`` registers a long-lived consumer on each queue
    instead, which is faster and makes the consumers visible in the RabbitMQ
    management UI:

    .. code-block:: env

        # .env
        MESSENGER_TRANSPORT_DSN=amqp://guest:guest@localhost:5672/%2f/messages?prefetch_count=20

    This option changes the transport behavior as follows:

    * the broker, and not the transport, decides the order in which messages
      from different queues are received;
    * the ``read_timeout`` option defaults to ``1`` second and a value of ``0``
      (no timeout) is also replaced by ``1``, because a worker waiting forever
      for messages couldn't be stopped;
    * when a worker stops, the broker redelivers the prefetched messages that
      weren't handled yet, so higher values cause bigger redelivery bursts.

    Set a value greater than the ``--fetch-size`` option of the
    ``messenger:consume`` command (lower values are raised to the fetch size).
    A value of ``1`` isn't faster than fetching messages one by one.

    .. versionadded:: 8.2

        The ``prefetch_count`` option was introduced in Symfony 8.2.

``read_timeout``
    Timeout for incoming activity. Note: 0 or greater seconds. May be
    fractional. When ``prefetch_count`` is set, it defaults to ``1`` second.

``retry``
    (no description available)

``rpc_timeout``
    Maximum time in seconds to wait for synchronous AMQP operations (e.g.
    declaring a queue or closing a channel). It doesn't apply to publisher confirmations, which use
    ``confirm_timeout``. Note: 0 or greater seconds. May be fractional.

``sasl_method``
    The SASL mechanism used to authenticate with the AMQP service: ``0``
    (``AMQP_SASL_METHOD_PLAIN``, the default) uses the ``login`` and
    ``password`` options; ``1`` (``AMQP_SASL_METHOD_EXTERNAL``) uses the TLS
    client certificate defined in the ``cert`` and ``key`` options (the server
    must support this mechanism).

``connection_name``
    For custom connection names (requires at least version 1.10 of the PHP AMQP
    extension)

``verify``
    Enable or disable peer verification. If peer verification is enabled then
    the common name in the server certificate must match the server name. Peer
    verification is enabled by default.

``vhost``
    Virtual Host to use with the AMQP service

``write_timeout``
    Timeout for outgoing activity. Note: 0 or greater seconds. May be
    fractional.

``delay[queue_name_pattern]`` (default: ``delay_%exchange_name%_%routing_key%_%delay%``)
    Pattern to use to create the queues

``delay[exchange_name]`` (default: ``delays``)
    Name of the exchange to be used for the delayed/retried messages

``delay[arguments]`` (default: ``[]``)
    Extra arguments for the delay queues

``delay[granularity]`` (default: two significant digits)
    Each delayed message (delayed with a ``DelayStamp`` or by the retry
    mechanism) is sent to a delay queue whose name and ``x-message-ttl``
    argument include the delay, so each different delay creates a new queue.
    When delays are randomized (e.g. with the ``jitter`` option of the retry
    strategy), this can create a large number of queues.

    To limit this, delays are rounded up to a multiple of this number of
    milliseconds, so messages are released a bit later than requested. By
    default, delays are rounded up to two significant digits (e.g. ``5234``
    becomes ``5300`` and ``52345`` becomes ``53000``). This means that a
    message is never released more than 10% later than requested, regardless
    of the length of the delay. Set this option to ``1`` to disable rounding
    and use the delays as they are.

    .. versionadded:: 8.2

        The rounding of delays and the ``delay[granularity]`` option were
        introduced in Symfony 8.2.

``delay[daily_delay_queues]`` (default: ``false``)
    When ``true``, a separate delay queue is created each day (the current date
    is appended to the queue name) with a TTL of one day plus the message delay.
    Enable this when using RabbitMQ quorum queues for delayed messages: unlike
    classic queues, quorum queues don't refresh the queue expiration on redeclaration,
    so messages with long delays can be lost when the queue expires.

    .. versionadded:: 8.1

        The ``delay[daily_delay_queues]`` option was introduced in Symfony 8.1.

``queues``
    Configuration for the queues. May be set to ``false`` or ``[]`` if neither
    custom queues nor the default ``messages`` queue should be created.

    .. versionadded:: 8.1

        The ability to set ``queues`` to ``false`` to skip binding the default
        ``messages`` queue was introduced in Symfony 8.1.

``queues[name][arguments]``
    Extra arguments

``queues[name][binding_arguments]``
    Arguments to be used while binding the queue.

``queues[name][binding_keys]``
    The binding keys (if any) to bind to this queue

``queues[name][bindings]``
    The source exchanges to bind this queue to, keyed by the exchange name.
    Use it when the queue must also receive the messages published to other
    exchanges besides the one of the transport (e.g. the exchange of another
    application). Messenger doesn't create these exchanges, so they must exist
    before setting up the transport:

    .. configuration-block::

        .. code-block:: yaml

            # config/packages/messenger.yaml
            framework:
                messenger:
                    transports:
                        async:
                            dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                            options:
                                exchange:
                                    name: orders
                                queues:
                                    orders:
                                        bindings:
                                            # created by the billing app
                                            billing_events:
                                                binding_keys: [invoice_paid]

        .. code-block:: php

            // config/packages/messenger.php
            namespace Symfony\Component\DependencyInjection\Loader\Configurator;

            return App::config([
                'framework' => [
                    'messenger' => [
                        'transports' => [
                            'async' => [
                                'dsn' => env('MESSENGER_TRANSPORT_DSN'),
                                'options' => [
                                    'exchange' => [
                                        'name' => 'orders',
                                    ],
                                    'queues' => [
                                        'orders' => [
                                            'bindings' => [
                                                // created by the billing app
                                                'billing_events' => [
                                                    'binding_keys' => [
                                                        'invoice_paid',
                                                    ],
                                                ],
                                            ],
                                        ],
                                    ],
                                ],
                            ],
                        ],
                    ],
                ],
            ]);

    .. versionadded:: 8.2

        The ``queues[name][bindings]`` option was introduced in Symfony 8.2.

``queues[name][bindings][binding_keys]``
    The binding/routing keys to be used for the binding. If none are defined,
    the queue is bound without a binding key.

``queues[name][bindings][binding_arguments]``
    Additional binding arguments

``queues[name][flags]`` (default: ``AMQP_DURABLE``)
    Queue flags

``exchange[arguments]``
    Extra arguments for the exchange (e.g. ``alternate-exchange``)

``exchange[default_publish_routing_key]``
    Routing key to use when publishing, if none is specified on the message

``exchange[flags]`` (default: ``AMQP_DURABLE``)
    Exchange flags

``exchange[name]``
    Name of the exchange. Use an empty string to use the default exchange.

``exchange[type]`` (default: ``fanout``)
    Type of exchange

``exchange[bindings]``
    The source exchanges to bind this exchange to, keyed by the name.
    Binding direction: source exchange -> this exchange

``exchange[bindings][binding_keys]``
    The binding/routing keys to be used for the binding

``exchange[bindings][binding_arguments]``
    Additional binding arguments

You can also configure AMQP-specific settings on your message by adding
:class:`Symfony\\Component\\Messenger\\Bridge\\Amqp\\Transport\\AmqpStamp` to
your Envelope::

    use Symfony\Component\Messenger\Bridge\Amqp\Transport\AmqpStamp;
    // ...

    $attributes = [];
    $bus->dispatch(new SmsNotification(), [
        new AmqpStamp('custom-routing-key', AMQP_NOPARAM, $attributes),
    ]);

The AMQP transport automatically adds a
:class:`Symfony\\Component\\Messenger\\Stamp\\TransportMessageIdStamp` to
messages when they are sent and received. This stamp tracks the AMQP message
ID, which improves logging context when messages fail and are retried.

The AMQP transport also copies the ID of the ``MessageIdStamp`` to the
``message_id`` property of the AMQP message and the ID of the
``CorrelationStamp`` to its ``correlation_id`` property, which is where
standard AMQP clients look for them. The attributes of an ``AmqpStamp`` take
precedence, and the transport skips IDs longer than 255 bytes (the maximum
length allowed by AMQP).

.. versionadded:: 8.2

    Copying the message ID and correlation ID to the AMQP message properties
    was introduced in Symfony 8.2.

The AMQP transport supports the ``--keepalive`` option by sending periodic
traffic on the AMQP channel while a message is being handled. AMQP has no
per-message deadline to extend, so the keepalive interval does not change a
message timeout. It tells the broker that the connection is still active.

.. versionadded:: 8.2

    Support for ``--keepalive`` in the AMQP transport was introduced in Symfony 8.2.

.. warning::

    By default, the consumers do not show up in an admin panel as this transport
    does not rely on ``\AMQPQueue::consume()`` which is blocking. Having a
    blocking receiver makes the ``--time-limit/--memory-limit`` options of the
    ``messenger:consume`` command as well as the ``messenger:stop-workers``
    command inefficient, as they all rely on the fact that the receiver returns
    immediately no matter if it finds a message or not. The consume worker is
    responsible for iterating until it receives a message to handle and/or until
    one of the stop conditions is reached. Therefore, the worker's stop logic
    cannot be reached if it is stuck in a blocking call.

    When the ``prefetch_count`` option is set, the transport calls
    ``\AMQPQueue::consume()``, but each call returns when the ``read_timeout``
    expires at the latest, so the worker checks its stop conditions at least
    that often.

.. tip::

    If your application has socket exceptions or `high connection churn`_
    (shown by the rapid creation and deletion of connections), consider using
    `AMQProxy`_. This tool works as a gateway between Symfony Messenger and the AMQP server,
    maintaining stable connections and minimizing overheads (which also improves
    the overall performance).

Doctrine Transport
~~~~~~~~~~~~~~~~~~

The Doctrine transport can be used to store messages in a database table.
Install it by running:

.. code-block:: terminal

    $ composer require symfony/doctrine-messenger

The Doctrine transport DSN may look like this:

.. code-block:: env

    # .env
    MESSENGER_TRANSPORT_DSN=doctrine://default

The format is ``doctrine://<connection_name>``, in case you have multiple connections
and want to use one other than the "default". The transport will automatically create
a table named ``messenger_messages``.

If you want to change the default table name, pass a custom table name in the
DSN by using the ``table_name`` option:

.. code-block:: env

    # .env
    MESSENGER_TRANSPORT_DSN=doctrine://default?table_name=your_custom_table_name

By default, the Doctrine table is created automatically when the first message
is dispatched. This is convenient in development, but in production you may
prefer to set ``auto_setup`` to ``false`` in ``MESSENGER_TRANSPORT_DSN``. Then
:ref:`generate a migration <doctrine-creating-the-database-tables-schema>` and
create the table explicitly as part of your deployment process.

The transport has a number of options:

``table_name`` (default: ``messenger_messages``)
    Name of the table

``queue_name`` (default: ``default``)
    Name of the queue (a column in the table, to use one table for multiple
    transports)

    .. warning::

        When using PostgreSQL with the ``use_notify`` option enabled, it is
        highly recommended that multiple transports do **not** share the same
        ``queue_name`` value (including the ``default`` value). Sharing a queue
        name across transports makes LISTEN/NOTIFY significantly less effective
        at detecting upcoming delayed messages.

``redeliver_timeout`` (default: ``3600``)
    Timeout before retrying a message that's in the queue but in the "handling"
    state (if a worker stopped for some reason, this will occur, eventually you
    should retry the message) - in seconds.

    .. note::

        Set ``redeliver_timeout`` to a greater value than your longest message
        duration. Otherwise, some messages will start a second time while the
        first one is still being handled.

``auto_setup``
    Whether the table should be created automatically during send / get.

When using PostgreSQL, you have access to the following options to use
the `LISTEN/NOTIFY`_ feature. This allows a more performant approach
than the default polling behavior of the Doctrine transport because
PostgreSQL will directly notify the workers when a new message is inserted
in the table.

``use_notify`` (default: ``true``)
    Whether to use LISTEN/NOTIFY.

``check_delayed_interval`` (default: ``60000``)
    The interval to check for delayed messages, in milliseconds. Set to 0 to
    disable checks.

``get_notify_timeout`` (default: ``60000``)
    The maximum time the ``PostgreSqlNotifyOnIdleListener`` waits for a NOTIFY
    while the worker is idle, in milliseconds. Set to 0 to disable waiting.

``PostgreSqlConnection::get()`` never waits for a notification. When no idle
listener is active, it issues the ``LISTEN`` command, collects the notifications
that already arrived and returns. This way, a worker that consumes from multiple
PostgreSQL-backed queues (or from a mix of PostgreSQL and other transports)
keeps polling every transport in priority order on each loop iteration instead
of being parked on a single one.

Waiting while the worker is idle is the job of a
:class:`Symfony\\Component\\Messenger\\Bridge\\Doctrine\\EventListener\\PostgreSqlNotifyOnIdleListener`
event subscriber that is registered automatically when using the Doctrine
transport with PostgreSQL. The listener hooks into the worker lifecycle:

* On ``WorkerStartedEvent``: validates that all PostgreSQL transports share the
  same DBAL connection and table name, then registers ``LISTEN`` on the first
  connection only. The others mark ``get()`` as externally handled to avoid
  accumulating unread notifications.
* On ``WorkerRunningEvent`` (idle): blocks on ``waitForNotify()`` using the
  active connection with a smart timeout that is capped by:

  * the ``get_notify_timeout`` transport option;
  * the earliest delayed message across all PostgreSQL queues, so the worker
    wakes up in time to process it;
  * the worker deadline (``--time-limit``);
  * the worker sleep duration when non-PostgreSQL transports are also consumed,
    so those transports are still polled regularly.

This way, the worker's main loop checks all transports in priority order on
every iteration and only blocks *after* all queues have been found empty.

.. warning::

    When consuming from multiple PostgreSQL transports, all transports must
    share the same DBAL connection and the same ``table_name``. Otherwise, a
    ``LogicException`` is thrown when the worker starts.

.. versionadded:: 8.1

    The ``PostgreSqlNotifyOnIdleListener`` was introduced in Symfony 8.1.

The Doctrine transport supports the ``--keepalive`` option by periodically updating
the ``delivered_at`` timestamp to prevent the message from being redelivered.

.. _messenger-outbox:

Sending Messages Through a Transactional Outbox
...............................................

.. versionadded:: 8.2

    The ``outbox`` transport option was introduced in Symfony 8.2.

Sending a message to a broker (e.g. AMQP or Amazon SQS) while saving some
changes in the database is not atomic: if the database transaction is rolled
back, the message may have been sent already; and if the broker is down, the
changes may be saved without the message. The *transactional outbox* pattern
solves this by storing the message in the database, inside the same transaction
as your changes, and forwarding it to the broker later.

Use the ``outbox`` option of a transport to enable this pattern. Its value is
the DSN of the transport that stores the messages before forwarding them:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    orders:
                        dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                        # Symfony creates an "orders.outbox" transport with this
                        # DSN to store the messages before forwarding them
                        outbox: 'doctrine://default?queue_name=outbox'

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'orders' => [
                            'dsn' => '%env(MESSENGER_TRANSPORT_DSN)%',
                            // Symfony creates an "orders.outbox" transport with
                            // this DSN to store the messages before forwarding them
                            'outbox' => 'doctrine://default?queue_name=outbox',
                        ],
                    ],
                ],
            ],
        ]);

The ``orders.outbox`` transport uses the default serializer and the same
``sign``, ``failure_transport`` and ``retry_strategy`` options as the
``orders`` transport. To configure it differently, define the outbox as any
other transport and set its name as the value of the ``outbox`` option.

Then, run a worker for each transport:

.. code-block:: terminal

    # the relay: forwards the stored messages to the "orders" transport
    # (it never calls the message handlers)
    $ php bin/console messenger:consume orders.outbox

    # handles the messages sent to the "orders" transport as usual
    $ php bin/console messenger:consume orders

For the message to be part of the database transaction, the outbox transport
must be a Doctrine transport that uses the same database connection as your
changes (Symfony doesn't check this), and you must dispatch the message while
the transaction is open. For example, when using the
:ref:`doctrine_transaction middleware <middleware-doctrine>`, dispatch the
message from the handler without the
:ref:`DispatchAfterCurrentBusStamp <messenger-transactional-messages>`;
otherwise, the message is stored after the transaction is committed.

Keep in mind the following behaviors:

* the delay of a message (e.g. set with a ``DelayStamp``) is applied while
  the message is in the outbox, so the relay forwards it without delay;
* when forwarding a message fails (e.g. because the broker is down), the relay
  applies the retry strategy and the failure transport of the outbox
  transport. Retrying a message from that failure transport with the
  ``messenger:failed:retry`` command forwards it again;
* when handling a message fails on the target transport, its retries are sent
  to the target transport directly, because the message already went through
  the outbox;
* only the transports that define the ``outbox`` option are protected: if a
  message is also routed to another transport, it's sent to it immediately;
* the order in which messages are forwarded is not guaranteed (e.g. when
  several messages are available at the same time and several relay workers
  are running);
* the relay decodes the stored messages, so its workers must be able to load
  the classes of the stored messages and stamps (keep this in mind when
  renaming or removing them while some messages are pending);
* the Doctrine transport waits for ``redeliver_timeout`` (one hour by default)
  before redelivering a message whose worker stopped unexpectedly. Consider
  lowering this option on the outbox transport (while keeping it above the
  time needed to forward a message) so the relay forwards messages sooner
  after a crash.

.. _messenger-inbox:

Skipping Redelivered Messages With a Transactional Inbox
........................................................

.. versionadded:: 8.2

    The ``inbox`` transport option was introduced in Symfony 8.2.

A worker acknowledges a message after its handlers return. If the worker stops,
or loses its connection to the broker, after the database transaction is
committed but before the acknowledgment, the broker delivers the message again
and the handlers run twice. This happens more often with an
:ref:`outbox <messenger-outbox>`, because its relay can forward a message and
stop before acknowledging it.

The *transactional inbox* pattern prevents this: it records each handled
message in the database, inside the same transaction as the changes made by the
handlers, and skips the messages that it already recorded.

Use the ``inbox`` option of a transport to enable this pattern:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                # the inbox identifies each message by the id that this option adds
                identity_stamps: true
                buses:
                    messenger.bus.default:
                        middleware:
                            # the inbox records messages inside this transaction
                            - doctrine_transaction
                transports:
                    orders:
                        dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                        # records the handled messages in the "messenger_inbox"
                        # table of the default Doctrine connection
                        inbox: true

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    // the inbox identifies each message by the id that
                    // this option adds
                    'identity_stamps' => true,
                    'buses' => [
                        'messenger.bus.default' => [
                            'middleware' => [
                                // the inbox records messages inside this transaction
                                'doctrine_transaction',
                            ],
                        ],
                    ],
                    'transports' => [
                        'orders' => [
                            'dsn' => '%env(MESSENGER_TRANSPORT_DSN)%',
                            // records the handled messages in the "messenger_inbox"
                            // table of the default Doctrine connection
                            'inbox' => true,
                        ],
                    ],
                ],
            ],
        ]);

Before calling the handlers of a message received from the ``orders``
transport, the inbox inserts a row with the name of the transport and the id of
the message. If that row already exists, the worker skips the handlers and
acknowledges the message. If a handler fails, the transaction is rolled back
and the row is removed, so retrying the message handles it again.

The handlers must run inside a database transaction opened on the connection of
the inbox (e.g. with the :ref:`doctrine_transaction middleware
<middleware-doctrine>`); otherwise, the inbox throws an exception for each
message. Create the inbox table with the ``messenger:setup-transports``
command; if you use Doctrine migrations, the generated migrations also create
it.

Instead of ``true``, the ``inbox`` option can be set to an array with these
keys:

``connection`` (default: the default connection)
    The name of the Doctrine DBAL connection that the handlers use.

``table_name`` (default: ``messenger_inbox``)
    The name of the table. Several transports can use the same table.

``retention`` (default: ``604800``, 7 days)
    The number of seconds that each record is kept. It must be longer than the
    time the transport can take to deliver a message again (e.g. the
    ``redeliver_timeout`` option of the Doctrine transport).

Keep in mind the following behaviors:

* the inbox only protects the changes made inside the database transaction.
  Other side effects (e.g. HTTP requests or emails) must be safe to repeat, or
  dispatched as messages to a transport that has an outbox;
* the inbox can't record a message without an id (e.g. when another
  application sends it without enabling the ``identity_stamps`` option). The
  worker handles that message as usual and logs a warning;
* a message retried from a failure transport is recorded under the name of the
  transport where it originally failed;
* when two workers receive the same message (e.g. when the broker delivers it
  again after a lost connection), the second worker waits until the
  transaction of the first one ends;
* messages dispatched with the ``DispatchAfterCurrentBusStamp`` must be sent to
  a transport that has an outbox, so they are stored inside the same
  transaction. Symfony rejects any other such message, because it would be
  dispatched after the commit and lost if dispatching it failed. This also
  applies to the next message of a ``ChainStamp``, which gets this stamp;
* the inbox doesn't record the messages handled by
  :ref:`batch handlers <messenger-handler-batch>`;
* the inbox periodically deletes the records older than ``retention`` while
  recording new messages.

.. _messenger-beanstalkd-transport:

Beanstalkd Transport
~~~~~~~~~~~~~~~~~~~~

The Beanstalkd transport sends messages directly to a Beanstalkd work queue. Install
it by running:

.. code-block:: terminal

    $ composer require symfony/beanstalkd-messenger

The Beanstalkd transport DSN may look like this:

.. code-block:: env

    # .env
    MESSENGER_TRANSPORT_DSN=beanstalkd://localhost:11300?tube_name=foo&timeout=4&ttr=120

    # If no port, it will default to 11300
    MESSENGER_TRANSPORT_DSN=beanstalkd://localhost

The transport has a number of options:

``body_only`` (default: ``false``)
    Beanstalkd jobs have no headers, so by default each job contains a JSON
    object with the body and the headers of the message. When set to ``true``,
    jobs contain only the body, so you can :ref:`exchange messages
    <messenger-interop>` with applications that don't use Messenger.

    Messages lose their headers in this format, so :ref:`set the type of the
    received messages <messenger-interop-message-type>` in the serializer of
    the transport and don't enable the :ref:`sign option
    <messenger-transport-signing>` of the transport.

    Enable this option only when the tube has no jobs. Otherwise, the transport
    reads the existing jobs as message bodies without reporting any error.

    .. versionadded:: 8.2

        The ``body_only`` option was introduced in Symfony 8.2.

``bury_on_reject`` (default: ``false``)
    When set to ``true``, rejected messages are placed into a "buried" state
    in Beanstalkd instead of being deleted.

``timeout`` (default: ``0``)
    Message reservation timeout - in seconds. 0 will cause the server to return
    immediately, either with a response or by throwing a TransportException.

``ttr`` (default: ``90``)
    The message time to run before it is put back in the ready queue - in
    seconds.

``tube_name`` (default: ``default``)
    Name of the queue

The Beanstalkd transport supports the ``--keepalive`` option by using Beanstalkd's
``touch`` command to periodically reset the job's ``ttr``.

The Beanstalkd transport lets you set the priority of the messages being dispatched.
Use the :class:`Symfony\\Component\\Messenger\\Bridge\\Beanstalkd\\Transport\\BeanstalkdPriorityStamp`
and pass a number to specify the priority (default = ``1024``; lower numbers mean higher priority)::

    use App\Message\SomeMessage;
    use Symfony\Component\Messenger\Bridge\Beanstalkd\Transport\BeanstalkdPriorityStamp;

    $this->bus->dispatch(new SomeMessage('some data'), [
        // 0 = highest priority
        // 2**32 - 1 = lowest priority
        new BeanstalkdPriorityStamp(0),
    ]);

By default, messages are sent to the tube defined in the ``tube_name`` option.
When the tube is only known at runtime (e.g. one tube per customer), use the
:class:`Symfony\\Component\\Messenger\\Bridge\\Beanstalkd\\Transport\\BeanstalkdTubeStamp`
to send a message to another tube::

    use App\Message\SomeMessage;
    use Symfony\Component\Messenger\Bridge\Beanstalkd\Transport\BeanstalkdTubeStamp;

    $this->bus->dispatch(new SomeMessage('some data'), [
        // overrides the "tube_name" option of the transport for this message
        new BeanstalkdTubeStamp('customer_'.$customerId),
    ]);

.. versionadded:: 8.2

    The ``BeanstalkdTubeStamp`` was introduced in Symfony 8.2.

This stamp only changes the tube where the message is sent. Workers only
consume messages from the tube defined in the ``tube_name`` option of their
transport, so define a transport for each of these tubes and run a worker
for it. When you know all the tubes in advance, you can instead define one
transport per tube and select it with the
:class:`Symfony\\Component\\Messenger\\Stamp\\TransportNamesStamp`.

.. _messenger-mongodb-transport:

MongoDB Transport
~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The MongoDB transport was introduced in Symfony 8.2.

The MongoDB transport stores messages in a MongoDB collection. It's useful when
your application already uses MongoDB and you don't want to run a separate
message broker. Install it by running:

.. code-block:: terminal

    $ composer require symfony/mongodb-messenger

The MongoDB transport DSN may look like this:

.. code-block:: env

    # .env
    MESSENGER_TRANSPORT_DSN=mongodb://user:pass@mongodb1.example.com:27017/app
    MESSENGER_TRANSPORT_DSN=mongodb+srv://user:pass@cluster.example.com/app

    # the settings below are optional
    MESSENGER_TRANSPORT_DSN=mongodb://mongodb1.example.com/app?collection=jobs&queue_name=high

The DSN is a `MongoDB connection string`_ that uses either the ``mongodb`` or
the ``mongodb+srv`` scheme. Configure the transport with the following options,
defined in the DSN query string or under the ``options`` key of the transport.
Symfony removes them from the connection string before passing it to the
MongoDB driver:

``database`` (default: the path of the DSN, or ``app`` if the DSN has no path)
    The name of the database.

``collection`` (default: ``messenger_messages``)
    The name of the collection storing the messages.

``queue_name`` (default: ``default``)
    The name of the queue the transport sends messages to.

``redeliver_timeout`` (default: ``3600``)
    The time (in seconds) after which a message that was claimed by a worker
    but never acknowledged (e.g. because the worker stopped unexpectedly) is
    delivered again.

Symfony passes any other query parameter to the MongoDB driver as a
`connection string option`_.

The MongoDB transport supports the ``--keepalive`` option by periodically
renewing the worker's claim on the message to prevent it from being redelivered.

Consuming Several Queues
........................

All the queues of a MongoDB transport are stored in the same collection; the
queue name is a field of each message document. Since a transport sends
messages only to the queue defined in its ``queue_name`` option, define one
transport per queue so you can route messages to each of them:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    sms: 'mongodb://mongodb.example.com/app?queue_name=sms'
                    emails: 'mongodb://mongodb.example.com/app?queue_name=emails'
                routing:
                    'Symfony\Component\Notifier\Message\SmsMessage': sms
                    'Symfony\Component\Mailer\Messenger\SendEmailMessage': emails

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Symfony\Component\Mailer\Messenger\SendEmailMessage;
        use Symfony\Component\Notifier\Message\SmsMessage;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'sms' => 'mongodb://mongodb.example.com/app?queue_name=sms',
                        'emails' => 'mongodb://mongodb.example.com/app?queue_name=emails',
                    ],
                    'routing' => [
                        SmsMessage::class => 'sms',
                        SendEmailMessage::class => 'emails',
                    ],
                ],
            ],
        ]);

The MongoDB transport supports the ``--queues`` option of the
:ref:`messenger:consume command <messenger-limit-queues>`, so a single worker
can consume messages from both queues:

.. code-block:: terminal

    # the worker uses the settings of the 'sms' transport (connection, database,
    # collection, failure transport, etc.) for all the queues
    $ php bin/console messenger:consume sms --queues=sms --queues=emails

The worker fetches each message with a single request to the server, regardless
of the number of queues. Keep in mind that:

* all the queues must be stored in the database and collection configured in
  the transport passed to the command;
* messages are delivered in the order of their availability date, so none of
  the queues has priority over the others;
* failed messages are retried in the queue they were received from.

.. _messenger-redis-transport:

Redis Transport
~~~~~~~~~~~~~~~

The Redis transport uses `streams`_ to queue messages. This transport requires
the Redis PHP extension (>=4.3) and a running Redis server (^5.0). Install it by
running:

.. code-block:: terminal

    $ composer require symfony/redis-messenger

The Redis transport DSN may look like this:

.. code-block:: env

    # .env
    MESSENGER_TRANSPORT_DSN=redis://localhost:6379/messages
    # Full DSN Example (the path sets the stream, the group and the consumer name)
    MESSENGER_TRANSPORT_DSN=redis://password@localhost:6379/messages/symfony/consumer?auto_setup=true&stream_max_entries=0&dbindex=0
    # Redis Cluster Example
    MESSENGER_TRANSPORT_DSN=redis://host-01:6379,redis://host-02:6379,redis://host-03:6379,redis://host-04:6379
    # Redis Cluster with automatic node discovery
    MESSENGER_TRANSPORT_DSN=redis://localhost:6379/messages?cluster=true
    # Unix Socket Example
    MESSENGER_TRANSPORT_DSN=redis:///var/run/redis.sock
    # TLS Example
    MESSENGER_TRANSPORT_DSN=rediss://localhost:6379/messages
    # Multiple Redis Sentinel Hosts Example
    MESSENGER_TRANSPORT_DSN=redis:?host[redis1:26379]&host[redis2:26379]&host[redis3:26379]&sentinel_master=db
    # Redis Sentinel with separate master and sentinel credentials
    MESSENGER_TRANSPORT_DSN=redis://master-pass@?host[redis1:26379]&host[redis2:26379]&sentinel_master=db&auth=sentinel-pass
    # Redis Sentinel with ACL credentials for both master and sentinel
    MESSENGER_TRANSPORT_DSN=redis://master-user:master-pass@?host[redis1:26379]&host[redis2:26379]&sentinel_master=db&auth[]=sentinel-user&auth[]=sentinel-pass

A number of options can be configured via the DSN or via the ``options`` key
under the transport in ``messenger.yaml``. When an option is set in both places,
the value from the DSN is used:

``stream`` (default: ``messages``)
    The Redis stream name

``group`` (default: ``symfony``)
    The Redis consumer group name

``consumer`` (default: ``consumer``)
    Consumer name used in Redis. Allows setting an explicit consumer name identifier.
    Recommended in environments with multiple workers to prevent duplicate message
    processing. Typically set via an environment variable:

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    redis:
                        dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                        options:
                            consumer: '%env(MESSENGER_CONSUMER_NAME)%'

    The third segment of the DSN path (``/messages/symfony/consumer``) and the
    ``consumer`` query parameter also set the consumer name, and both take
    precedence over this option. When the name comes from the ``options`` key,
    keep the DSN path to the stream and the group (``/messages/symfony``),
    otherwise the option is silently ignored.

``auto_setup`` (default: ``true``)
    Whether to create the Redis group automatically

``auth``
    The Redis password. Use a string for password-only authentication or an
    array with two elements ``[username, password]`` for ACL-based authentication.
    When using Redis Sentinel, this option is used for the **sentinel**
    credentials. The **master** credentials should be provided via the DSN
    userinfo (e.g. ``redis://master-pass@host``)

``delete_after_ack`` (default: ``true``)
    If ``true``, messages are deleted automatically after processing them

``delete_after_reject`` (default: ``true``)
    If ``true``, messages are deleted automatically if they are rejected

``lazy`` (default: ``false``)
    Connect only when a connection is really needed

``serializer`` (default: ``Redis::SERIALIZER_NONE``)
    How to serialize the final payload in Redis (the ``Redis::OPT_SERIALIZER``
    option). The transport already stores messages as JSON strings, so it
    doesn't need the serializer of the Redis extension. The transport ignores
    the ``Redis::SERIALIZER_PHP`` value (``1``) and still consumes the messages
    queued with it. If you use any other value, consume all queued messages
    before removing this option; otherwise, the transport can't decode them.

    .. deprecated:: 8.3

        Setting the ``serializer`` option to a value other than
        ``Redis::SERIALIZER_NONE`` was deprecated in Symfony 8.3.

``stream_max_entries`` (default: ``0``)
    The maximum number of entries which the stream will be trimmed to. Set it to
    a large enough number to avoid losing pending messages

``redeliver_timeout`` (default: ``3600``)
    Timeout (in seconds) before retrying a pending message which is owned by an abandoned consumer
    (if a worker died for some reason, this will occur, eventually you should retry the message).

``claim_interval`` (default: ``60000``)
    Interval on which pending/abandoned messages should be checked for to claim - in milliseconds

``persistent_id`` (default: ``null``)
    String, if null connection is non-persistent.

``retry_interval`` (default: ``0``)
    Int, value in milliseconds

``read_timeout`` (default: ``0``)
    Float, value in seconds default indicates unlimited

``timeout`` (default: ``0``)
    Connection timeout. Float, value in seconds default indicates unlimited

``sentinel_master`` (default: ``null``)
    String, if null or empty Sentinel support is disabled

``redis_sentinel`` (default: ``null``)
    An alias of the ``sentinel_master`` option

``cluster`` (default: ``false``)
    If ``true``, forces the use of ``RedisCluster`` instead of ``Redis``. This is
    useful when connecting to a Redis Cluster and you want automatic node discovery
    instead of listing all cluster nodes in the DSN.

    .. versionadded:: 8.1

        The ``cluster`` option was introduced in Symfony 8.1.

``ssl`` (default: ``null``)
    Map of `SSL context options`_ for the TLS channel. This is useful for example
    to change the requirements for the TLS channel in tests:

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            when@test:
                messenger:
                    transports:
                        redis:
                            dsn: "rediss://localhost"
                            options:
                                ssl:
                                    allow_self_signed: true
                                    capture_peer_cert: true
                                    capture_peer_cert_chain: true
                                    disable_compression: true
                                    SNI_enabled: true
                                    verify_peer: true
                                    verify_peer_name: true

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'when@test' => [
                'framework' => [
                    'messenger' => [
                        'transports' => [
                            'redis' => [
                                'dsn' => "rediss://localhost",
                                'options' => [
                                    'ssl' => [
                                        'allow_self_signed' => true,
                                        'capture_peer_cert' => true,
                                        'capture_peer_cert_chain' => true,
                                        'disable_compression' => true,
                                        'SNI_enabled' => true,
                                        'verify_peer' => true,
                                        'verify_peer_name' => true,
                                    ],
                                ],
                            ],
                        ],
                    ],
                ],
            ],
        ]);

.. warning::

    There should never be more than one ``messenger:consume`` command running with the same
    combination of ``stream``, ``group`` and ``consumer``, or messages could be
    handled more than once. If you run multiple queue workers, ``consumer`` can be set to an
    environment variable, like ``%env(MESSENGER_CONSUMER_NAME)%``, set by Supervisor
    (example below) or any other service used to manage the worker processes.

    .. tip::

        In a container environment, the ``HOSTNAME`` can be used as the consumer name,
        since there is only one worker per container/host. If using Kubernetes to
        orchestrate the containers, consider using a ``StatefulSet`` to have stable names.

.. tip::

    Set ``delete_after_ack`` to ``true`` (if you use a single group) or define
    ``stream_max_entries`` (if you can estimate the maximum number of entries
    acceptable in your case) to avoid memory leaks. Otherwise, all messages will
    remain forever in Redis.

The Redis transport supports the ``--keepalive`` option by using Redis's ``XCLAIM``
command to periodically reset the message's idle time to zero.

Adding Messages from External Producers
.......................................

.. versionadded:: 8.2

    Support for stream entries with separate ``body`` and ``headers`` fields
    was introduced in Symfony 8.2.

When Messenger sends a message to Redis, it writes a stream entry with a
``message`` field. That field contains a JSON object with the serialized message
``body`` and its ``headers``.

External producers can either write that same ``message`` field or write
``body`` and ``headers`` as separate stream fields:

.. code-block:: terminal

    $ redis-cli XADD messages '*' \
        body '{"subject":"Hello"}' \
        headers '{"type":"App\\Message\\Mail"}'

The ``headers`` field is optional, but the default Messenger serializer needs a
``type`` header to know which message class it should create. If an external
producer cannot send that header, :ref:`set the type of its messages
<messenger-interop-message-type>` in the serializer of the transport.

When a stream entry contains both formats, the ``message`` field takes
precedence and Messenger ignores the separate ``body`` and ``headers`` fields.

Listing and Finding Messages
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Redis transport implements
:class:`Symfony\\Component\\Messenger\\Transport\\Receiver\\ListableReceiverInterface`,
which allows you to list and find messages in the Redis stream. This is useful
for inspecting queued messages or building custom management tools.

You can access these features through the receiver::

    use Symfony\Component\Messenger\Transport\Receiver\ListableReceiverInterface;

    // get the receiver for your Redis transport
    $receiver = $container->get('messenger.receiver.your_transport_name');

    if ($receiver instanceof ListableReceiverInterface) {
        // list all messages in the stream
        foreach ($receiver->all() as $envelope) {
            // $envelope is an instance of Symfony\Component\Messenger\Envelope
        }

        // list messages with a limit
        foreach ($receiver->all(10) as $envelope) {
            // process up to 10 messages
        }

        // find a specific message by its Redis stream ID
        $envelope = $receiver->find('1234567890-0');
        if (null !== $envelope) {
            // $envelope is an instance of Symfony\Component\Messenger\Envelope
        }
    }

.. note::

    The ``all()`` method returns all messages currently in the Redis stream,
    including messages that are being processed. Each returned envelope contains
    a :class:`Symfony\\Component\\Messenger\\Bridge\\Redis\\Transport\\RedisReceivedStamp`
    with the Redis message ID and a
    :class:`Symfony\\Component\\Messenger\\Stamp\\TransportMessageIdStamp`
    for internal tracking.

.. versionadded:: 8.1

    Support for ``ListableReceiverInterface`` in ``RedisReceiver`` was introduced
    in Symfony 8.1.

In Memory Transport
~~~~~~~~~~~~~~~~~~~

The ``in-memory`` transport does not actually deliver messages. Instead, it
holds them in memory during the request, which can be useful for testing.
For example, if you have an ``async_priority_normal`` transport, you could
override it in the ``test`` environment to use this transport:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        when@test:
            framework:
                messenger:
                    transports:
                        async_priority_normal: 'in-memory://'

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'when@test' => [
                'framework' => [
                    'messenger' => [
                        'transports' => [
                            'async_priority_normal' => 'in-memory://',
                        ],
                    ],
                ],
            ],
        ]);

Then, while testing, messages will *not* be delivered to the real transport.
Even better, in a test, you can check that exactly one message was sent
during a request::

    // tests/Controller/DefaultControllerTest.php
    namespace App\Tests\Controller;

    use Symfony\Bundle\FrameworkBundle\Test\WebTestCase;
    use Symfony\Component\Messenger\Transport\InMemory\InMemoryTransport;

    class DefaultControllerTest extends WebTestCase
    {
        public function testSomething(): void
        {
            $client = static::createClient();
            // ...

            $this->assertSame(200, $client->getResponse()->getStatusCode());

            /** @var InMemoryTransport $transport */
            $transport = $this->getContainer()->get('messenger.transport.async_priority_normal');
            $this->assertCount(1, $transport->getSent());
        }
    }

The transport has a number of options:

``serialize`` (boolean, default: ``false``)
    Whether to serialize messages or not. This is useful to test an additional
    layer, especially when you use your own message serializer.

.. note::

    All ``in-memory`` transports will be reset automatically after each test **in**
    test classes extending
    :class:`Symfony\\Bundle\\FrameworkBundle\\Test\\KernelTestCase`
    or :class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestCase`.
    The test client also resets them before making a new request, so check the
    sent messages before making another request (e.g. with
    ``$client->followRedirect()``) or call ``$client->disableReboot()``.

You can optionally use two complementary testing strategies for message
handling. First, test handlers as plain PHP classes by injecting mocks and
calling ``__invoke()`` directly, without any Messenger infrastructure. This
allows you to verify business logic, exception classification, and edge cases::

    // tests/MessageHandler/SendInvoiceHandlerTest.php
    final class SendInvoiceHandlerTest extends TestCase
    {
        public function testThrowsUnrecoverableForUnknownOrder(): void
        {
            $repository = $this->createMock(OrderRepository::class);
            $repository->method('find')->willReturn(null);

            $handler = new SendInvoiceHandler($repository);

            $this->expectException(UnrecoverableMessageHandlingException::class);
            $handler(new SendInvoice(orderId: 99));
        }
    }

Then, use the ``in-memory://`` transport in functional tests to verify that the
correct message is dispatched to the expected transport. Map each named transport
to ``in-memory://`` in your test configuration and assert on the specific transport::

    // tests/Controller/CheckoutControllerTest.php
    /** @var InMemoryTransport $transport */
    $transport = self::getContainer()->get('messenger.transport.orders_high');

    self::assertCount(1, $transport->getSent());
    self::assertInstanceOf(
        SendOrderConfirmation::class,
        $transport->getSent()[0]->getMessage()
    );

.. _messenger-assertions:

Asserting and Consuming Queued Messages
.......................................

.. versionadded:: 8.2

    The Messenger test helpers and the ``StopWorkerOnIdleListener`` were
    introduced in Symfony 8.2.

Test classes extending
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\KernelTestCase` or
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\WebTestCase` provide some
helpers to check the messages queued on ``in-memory://`` transports and to
handle them, without fetching the transport services yourself. The helpers
take the transport name used in the configuration (e.g. ``async``)::

    // tests/Service/LoanApplicationTest.php
    namespace App\Tests\Service;

    use App\Message\ScoreLoanApplication;
    use App\Service\LoanApplicationService;
    use Symfony\Bundle\FrameworkBundle\Test\KernelTestCase;

    class LoanApplicationTest extends KernelTestCase
    {
        public function testApplicationIsScored(): void
        {
            $service = self::getContainer()->get(LoanApplicationService::class);
            $service->apply('123', 25000);

            // checks the number of messages queued on the "async" transport
            $this->assertQueuedMessageCount(1, 'async');
            // counts only the instances of the given class or interface
            $this->assertQueuedMessageCount(1, 'async', ScoreLoanApplication::class);

            // handles the queued messages with the message bus of the application
            // and returns the number of messages handled successfully
            $this->assertSame(1, $this->consumeQueuedMessages('async'));

            // ... assert on what the handlers did
        }
    }

These are all the available helpers:

``assertQueuedMessageCount(int $count, string $transport, ?string $messageClass = null, string $message = '')``
    Asserts the number of messages queued on the transport, including the
    delayed ones. When a message class is given, only the messages that are
    instances of that class or interface are counted. The class must exist,
    so a renamed class can't make the assertion pass silently.

``getQueuedMessages(string $transport)``
    Returns the :class:`Symfony\\Component\\Messenger\\Envelope` objects (not
    the messages) queued on the transport, including the delayed ones.

``getMessengerTransport(string $transport)``
    Returns the :class:`Symfony\\Component\\Messenger\\Transport\\InMemory\\InMemoryTransport`
    service of the transport.

``consumeQueuedMessages(?string $transport = null, ?int $limit = null)``
    Runs a worker that handles the queued messages with the message bus and
    the event dispatcher of the application. The worker stops when there are
    no more messages to handle or, if ``$limit`` is given, after receiving that
    number of messages (retries included). It returns the number of messages
    handled successfully. When no transport is given, it consumes all the
    in-memory transports, as explained below.

The test client reboots the kernel before each request, which empties the
in-memory transports. However, these helpers also see the messages queued
during the previous requests of the same test (until the kernel is shut down
at the end of the test), so you can follow a redirect before checking them::

    $client->submitForm('Submit', [/* ... */]);
    $client->followRedirect();

    // sees the message queued while handling the form submission,
    // even if it happened in the previous request
    $this->assertQueuedMessageCount(1, 'async', ScoreLoanApplication::class);
    $this->consumeQueuedMessages('async');

This also works when the DSN of the transport comes from an environment
variable (e.g. when ``.env.test`` sets it to ``in-memory://``).

.. note::

    The transports themselves only store the messages of the last request.
    Calling ``getSent()`` on the transport or running ``messenger:consume``
    doesn't show the messages of the previous requests.

The worker listeners of the application run as they do in production, so a
failed message is retried or sent to the
:ref:`failure transport <messenger-failure-transport>` according to your
configuration. The only difference is that messages sent for retry are
consumed again without waiting for their retry delay. This is how
``consumeQueuedMessages()`` deals with failures and delayed messages:

* a failure that will be retried is not rethrown, so when a handler fails and
  then succeeds on a retry, the method returns normally;
* a failure that won't be retried (because the retries are exhausted or the
  message is not retryable) doesn't stop the worker. Once all the queued
  messages have been handled, the first of these failures is rethrown
  (usually a :class:`Symfony\\Component\\Messenger\\Exception\\HandlerFailedException`)
  and makes the test fail. To inspect the failure transport instead, configure
  it with the ``in-memory://`` DSN too and catch this exception;
* a message delayed by your application (e.g. with a
  :class:`Symfony\\Component\\Messenger\\Stamp\\DelayStamp`) stays in the
  transport; it's not handled and it's not included in the returned count.

When a message goes through several transports (e.g. a handler dispatches
new messages to other transports), call ``consumeQueuedMessages()`` without
a transport name to follow it through the application with a single call::

    // consumes all the in-memory transports, in the order they are configured,
    // until they are empty (this includes the messages dispatched by handlers)
    $this->consumeQueuedMessages();

    // the messages sent to a failure transport are not handled; consume that
    // transport explicitly to handle them
    $this->consumeQueuedMessages('failed');

Without a ``$limit``, the test fails if the transports are still not empty
after handling 1000 messages, so a handler that keeps dispatching messages
can't make the test run forever. Pass a ``$limit`` to consume more messages.

.. tip::

    If you create a :class:`Symfony\\Component\\Messenger\\Worker` yourself,
    add the
    :class:`Symfony\\Component\\Messenger\\EventListener\\StopWorkerOnIdleListener`
    subscriber to its event dispatcher to stop the worker as soon as there are
    no more messages to handle, instead of waiting for new ones.

.. _messenger-amazon-sqs-transport:

Amazon SQS
~~~~~~~~~~

The Amazon SQS transport is perfect for applications hosted on AWS. Install it by
running:

.. code-block:: terminal

    $ composer require symfony/amazon-sqs-messenger

The SQS transport DSN may look like this:

.. code-block:: env

    # .env
    MESSENGER_TRANSPORT_DSN=https://sqs.eu-west-3.amazonaws.com/123456789012/messages?access_key=AKIAIOSFODNN7EXAMPLE&secret_key=j17M97ffSVoKI0briFoo9a
    MESSENGER_TRANSPORT_DSN=sqs://localhost:9494/messages?ssl=false

.. note::

    The transport will automatically create queues that are needed. This
    can be disabled by setting the ``auto_setup`` option to ``false``.

.. tip::

    Before sending or receiving a message, Symfony needs to convert the queue
    name into an AWS queue URL by calling the ``GetQueueUrl`` API in AWS. This
    extra API call can be avoided by providing a DSN which is the queue URL.

The transport has a number of options:

``access_key``
    AWS access key (must be urlencoded)

``account`` (default: The owner of the credentials)
    Identifier of the AWS account. When the queue doesn't exist yet, Symfony
    creates it, either automatically if ``auto_setup`` is enabled or when
    running the ``messenger:setup-transports`` command, but only if this account
    is the one the credentials belong to. It calls the STS
    ``GetCallerIdentity`` API to compare both and throws an exception when they
    differ.

    .. versionadded:: 8.2

        Creating the queue when the DSN names the account of the credentials
        was introduced in Symfony 8.2. Before, providing an ``account`` always
        prevented the queue from being created.

``auto_setup`` (default: ``true``)
    Whether the queue should be created automatically during send / get.

``buffer_size`` (default: ``9``)
    Number of messages to prefetch

``debug`` (default: ``false``)
    If ``true`` it logs all HTTP requests and responses (it impacts performance)

``delete_on_rejection`` (default: ``true``)
    If set to ``false``, the message will not be deleted when rejected. Instead,
    its visibility will be changed so that SQS can handle retries

``endpoint`` (default: ``https://sqs.eu-west-1.amazonaws.com``)
    Absolute URL to the SQS service

``poll_timeout`` (default: ``0.1``)
    Wait for new message duration in seconds

``queue_name`` (default: ``messages``)
    Name of the queue

``queue_attributes``
    Attributes of a queue as per `SQS CreateQueue API`_. Array of strings indexed by keys of ``AsyncAws\Sqs\Enum\QueueAttributeName``.

``queue_tags``
    Cost allocation tags of a queue as per `SQS CreateQueue API`_. Array of strings indexed by strings.

``region`` (default: ``eu-west-1``)
    Name of the AWS region

``retry_delay`` (default: ``0``)
    Used only when ``delete_on_rejection`` is ``false``. Defines the visibility
    timeout (in seconds) that SQS should apply when a message is rejected

``secret_key``
    AWS secret key (must be urlencoded)

``session_token``
    AWS session token

``ssl`` (default: ``true``)
    Whether to use HTTPS when the DSN defines a host other than ``default``.
    Set it to ``false`` to use plain HTTP, for example with a local
    SQS-compatible server. The legacy ``sslmode=disable`` option still works,
    but ``ssl`` takes precedence when both are set.

    .. versionadded:: 8.2

        The ``ssl`` option was introduced in Symfony 8.2.

``visibility_timeout`` (default: Queue's configuration)
    Number of seconds the message will not be visible (`Visibility Timeout`_)

    .. warning::

        The timeout starts at the same time for all prefetched messages (see
        ``buffer_size``), including those still waiting to be handled. Set this
        option even if the queue already defines the same value. Otherwise, the
        worker can't skip the prefetched messages whose timeout has expired and
        might handle messages that SQS has already delivered to another worker.

``wait_time`` (default: ``20``)
    `Long polling`_ duration in seconds

.. note::

    The ``wait_time`` parameter defines the maximum duration Amazon SQS should
    wait until a message is available in a queue before sending a response.
    It helps reduce the cost of using Amazon SQS by reducing the number
    of empty responses.

    The ``poll_timeout`` parameter defines the duration the receiver should wait
    before returning null. It avoids blocking other receivers from being called.

.. note::

    If the queue name is suffixed by ``.fifo``, AWS will create a `FIFO queue`_.
    Use the stamp :class:`Symfony\\Component\\Messenger\\Bridge\\AmazonSqs\\Transport\\AmazonSqsFifoStamp`
    to define the ``Message group ID`` and the ``Message deduplication ID``.

    Another possibility is to enable the
    :class:`Symfony\\Component\\Messenger\\Bridge\\AmazonSqs\\Middleware\\AddFifoStampMiddleware`.
    If your message implements
    :class:`Symfony\\Component\\Messenger\\Bridge\\AmazonSqs\\MessageDeduplicationAwareInterface`,
    the middleware will automatically add the
    :class:`Symfony\\Component\\Messenger\\Bridge\\AmazonSqs\\Transport\\AmazonSqsFifoStamp`
    and set the ``Message deduplication ID``.

    Additionally, if your message implements the
    :class:`Symfony\\Component\\Messenger\\Bridge\\AmazonSqs\\MessageGroupAwareInterface`,
    the middleware will automatically set the ``Message group ID`` of the stamp.

    When you don't set these IDs, the transport sends its own defaults: the same
    ``Message group ID`` for every message, so the queue processes them one at a
    time, and a unique ``Message deduplication ID`` for every message, so the
    queue delivers every message you send. Set the ``Message deduplication ID``
    yourself, with the stamp or the interface described above, when you want
    the queue to discard duplicates: the ``ContentBasedDeduplication``
    attribute of the queue alone is not enough, as the default ID overrides
    it.

    .. versionadded:: 8.2

        Sending a unique ``Message deduplication ID`` by default was introduced
        in Symfony 8.2. In previous versions, the transport sent a hash of the
        message headers and body, so the queue discarded the same message when
        you sent it twice within the deduplication window.

    You can learn more about middleware in
    :ref:`the dedicated section <messenger_middleware>`.

    FIFO queues don't support setting a delay per message; a value of ``delay: 0``
    is required in the retry strategy settings.

.. warning::

    AWS SQS message deduplication is time-based, not queue-based. Once a
    ``Message deduplication ID`` has been used, SQS rejects any message sent
    with the same ID for the next 5 minutes, regardless of whether the original
    message has already been consumed or deleted from the queue. See the
    `SQS message deduplication`_ documentation for details.

.. note::

    Standard queues can also use a message group ID to enable `SQS fair queues`_.
    They prevent a single noisy group of messages (e.g. the messages of one
    tenant in a multi-tenant application) from delaying the messages of the
    other groups. Use the
    :class:`Symfony\\Component\\Messenger\\Bridge\\AmazonSqs\\Transport\\AmazonSqsFairQueueStamp`
    to set the message group ID::

        use Symfony\Component\Messenger\Bridge\AmazonSqs\Transport\AmazonSqsFairQueueStamp;

        $bus->dispatch(new GenerateInvoice($invoiceId), [
            new AmazonSqsFairQueueStamp('tenant-'.$tenantId),
        ]);

    If the message also has an ``AmazonSqsFifoStamp``, its message group ID
    takes precedence and the fair queue stamp is ignored.

    .. versionadded:: 8.2

        The ``AmazonSqsFairQueueStamp`` was introduced in Symfony 8.2.

The SQS transport supports the ``--keepalive`` option by using the ``ChangeMessageVisibility``
action to periodically update the ``VisibilityTimeout`` of the message.

Reading the SQS System Attributes of a Message
..............................................

.. versionadded:: 8.2

    The ``AmazonSqsReceivedStamp::getSystemAttributes()`` method was introduced
    in Symfony 8.2.

When receiving a message, the transport adds an
:class:`Symfony\\Component\\Messenger\\Bridge\\AmazonSqs\\Transport\\AmazonSqsReceivedStamp`
to its envelope. Besides the receipt handle of the message, this stamp provides
the `system attributes`_ that SQS returns with it, such as ``SentTimestamp``,
``ApproximateReceiveCount`` or ``MessageGroupId``. Their names and values are
the same as in the AWS API and all values are strings (timestamps are expressed
in milliseconds since the Unix epoch).

These attributes are useful, for example, to measure how long messages wait in
the queue (``SentTimestamp``) or to detect messages that SQS delivered more
than once (``ApproximateReceiveCount``). Read them in a listener of the
``WorkerMessageReceivedEvent`` event or in a :ref:`middleware <messenger_middleware>`::

    // src/EventListener/SqsDeliveryListener.php
    namespace App\EventListener;

    use Psr\Log\LoggerInterface;
    use Symfony\Component\EventDispatcher\Attribute\AsEventListener;
    use Symfony\Component\Messenger\Bridge\AmazonSqs\Transport\AmazonSqsReceivedStamp;
    use Symfony\Component\Messenger\Event\WorkerMessageReceivedEvent;

    #[AsEventListener]
    class SqsDeliveryListener
    {
        public function __construct(
            private LoggerInterface $logger,
        ) {
        }

        public function __invoke(WorkerMessageReceivedEvent $event): void
        {
            $stamp = $event->getEnvelope()->last(AmazonSqsReceivedStamp::class);
            // messages received from other transports don't have this stamp
            if (!$stamp instanceof AmazonSqsReceivedStamp) {
                return;
            }

            $attributes = $stamp->getSystemAttributes();
            // SQS returns all attribute values as strings
            $receiveCount = (int) ($attributes['ApproximateReceiveCount'] ?? 1);
            if (3 < $receiveCount) {
                $this->logger->warning('SQS delivered this message {count} times.', ['count' => $receiveCount]);
            }
        }
    }

.. note::

    The transport always requests these attributes and there's no option to
    disable it. SQS-compatible servers that don't support them ignore the
    request, so ``getSystemAttributes()`` returns an empty array.

AMPHP SQL Transport
~~~~~~~~~~~~~~~~~~~

The AMPHP SQL transport stores messages in SQLite, MySQL or PostgreSQL
databases. Its database operations suspend the calling Amp fiber instead of
blocking the event loop. Read :doc:`/messenger/amphp-sql-transport` to learn how
to install and configure it.

.. versionadded:: 8.2

    The AMPHP SQL transport was introduced in Symfony 8.2.

.. _messenger-serializer:

Serializing Messages
~~~~~~~~~~~~~~~~~~~~

When messages are sent to (and received from) a transport, they're serialized
using PHP's native ``serialize()`` & ``unserialize()`` functions. You can change
this globally (or for each transport) to a service that implements
:class:`Symfony\\Component\\Messenger\\Transport\\Serialization\\SerializerInterface`:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                serializer:
                    default_serializer: messenger.transport.symfony_serializer
                    symfony_serializer:
                        format: json
                        context: { }

                transports:
                    async_priority_normal:
                        dsn: # ...
                        serializer: messenger.transport.symfony_serializer

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'serializer' => [
                        'default_serializer' => 'messenger.transport.symfony_serializer',
                        'symfony_serializer' => [
                            'format' => 'json',
                            'context' => [],
                        ],
                    ],
                    'transports' => [
                        'async_priority_normal' => [
                            'dsn' => // ...,
                            'serializer' => 'messenger.transport.symfony_serializer',
                        ],
                    ],
                ],
            ],
        ]);

The ``messenger.transport.symfony_serializer`` is a built-in service that uses
the :doc:`Serializer component </serializer>` and can be configured in a few ways.
If you *do* choose to use the Symfony serializer, you can control the context
on a case-by-case basis via the :class:`Symfony\\Component\\Messenger\\Stamp\\SerializerStamp`
(see :ref:`Envelopes & Stamps <messenger-envelopes-stamps>`).

The ``xml`` format can't restore stamp values whose type isn't defined in the
stamp properties (e.g. ``array`` properties without a PHPDoc type). It decodes
single-element lists as their only element and numbers and booleans as strings;
empty lists and ``null`` become empty strings. Use the ``json`` format when your
stamps store this kind of data.

The ``messenger.transport.symfony_serializer`` service uses the default
serializer of the application. To use a
:ref:`named serializer <serializer-named-serializers>` instead, set its service
ID in the ``service`` option:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                serializer:
                    default_serializer: messenger.transport.symfony_serializer
                    symfony_serializer:
                        # named serializer IDs are 'serializer.<name>'
                        service: serializer.messages

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'serializer' => [
                        'default_serializer' => 'messenger.transport.symfony_serializer',
                        'symfony_serializer' => [
                            // named serializer IDs are 'serializer.<name>'
                            'service' => 'serializer.messages',
                        ],
                    ],
                ],
            ],
        ]);

.. versionadded:: 8.2

    The ``symfony_serializer.service`` option was introduced in Symfony 8.2.

.. tip::

    When exchanging messages with other applications, use the
    :ref:`interop serializer <messenger-interop>`. If you need more control
    over the serialization process, use a custom serializer (see
    `SymfonyCasts' message serializer tutorial`_).

.. _messenger-serialized-type-name:

Customizing the Type Header
...........................

When communicating with non-Symfony applications or when the message class
structure differs between applications, you may need to customize the ``type``
header of serialized messages. By default, this header contains the fully
qualified class name (FQCN) of the message class.

Use the ``serializedTypeName`` option of the
:class:`Symfony\\Component\\Messenger\\Attribute\\AsMessage` attribute to define
a custom type name::

    // src/Message/OrderPlaced.php
    namespace App\Message;

    use Symfony\Component\Messenger\Attribute\AsMessage;

    #[AsMessage(serializedTypeName: 'order.placed')]
    class OrderPlaced
    {
        public function __construct(
            public string $orderId,
        ) {
        }
    }

When this message is serialized, the ``type`` header will contain ``order.placed``
instead of ``App\Message\OrderPlaced``.

.. versionadded:: 8.1

    The ``serializedTypeName`` option was introduced in Symfony 8.1.

Reading Messages Sent under a Previous Type Name
................................................

.. versionadded:: 8.2

    The ``serializedTypeNameAliases`` option was introduced in Symfony 8.2.

Changing the type name of a message breaks the messages that are already
waiting in a transport, because they still carry the previous name. List that
name in the ``serializedTypeNameAliases`` option to keep decoding them::

    // src/Message/OrderPlaced.php
    namespace App\Message;

    use Symfony\Component\Messenger\Attribute\AsMessage;

    #[AsMessage(
        serializedTypeName: 'order.placed',
        serializedTypeNameAliases: ['App\Message\OrderPlaced'],
    )]
    class OrderPlaced
    {
        // ...
    }

Messages arriving with the ``App\Message\OrderPlaced`` type header are now
decoded into this class, while new messages are still sent as ``order.placed``.

Aliases apply to decoding only, so when you introduce a new type name, deploy
the consumers before the producers. Also, a name you list as an alias cannot be
the serialized type of another message class, since Symfony would not know
which class to decode it into.

.. _messenger-interop:

Exchanging Messages with Other Applications
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``InteropSerializer`` was introduced in Symfony 8.2.

A transport can connect your application to other applications. For example,
a shop application publishes the orders it receives to RabbitMQ and an
invoicing application consumes them, or a service written in another language
sends messages for your workers to handle.

The Symfony serializer sends the stamps of the envelope along with the message
in ``X-Message-Stamp-*`` headers. These stamps describe how the sending
application processes the message, and they can prevent the receiving
application from handling it:

* a stamp class that doesn't exist in the receiving application makes the
  message fail to decode;
* the ``BusNameStamp`` contains the name of the bus that dispatched the message,
  and the worker of the receiving application fails when it has no bus with
  that name.

Use the ``messenger.transport.interop_serializer`` service as the serializer of
the transports that you share with other applications. It sends messages
without their stamps and ignores the stamps of the messages it receives:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        messenger:
            transports:
                orders:
                    dsn: '%env(ORDERS_TRANSPORT_DSN)%'
                    serializer: messenger.transport.interop_serializer

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'messenger' => [
                'transports' => [
                    'orders' => [
                        'dsn' => env('ORDERS_TRANSPORT_DSN'),
                        'serializer' => 'messenger.transport.interop_serializer',
                    ],
                ],
            ],
        ]);

Configure this serializer in every Symfony application that uses the
transport. The worker of the receiving application dispatches these messages
to its default bus, or to the bus set with the ``--bus`` option of the
``messenger:consume`` command.

The only messages that keep their stamps are the ones that a worker sends back
to the transport to retry them or sends to a failure transport, because
Messenger needs those stamps to count retries.

This service encodes messages with the
``messenger.transport.symfony_serializer`` service, which stores the class of
the message in the ``type`` header. The other application rarely has a class
with the same name, so give the message classes of both applications the same
:ref:`serialized type name <messenger-serialized-type-name>`.

.. _messenger-interop-message-type:

Receiving Messages without a ``type`` Header
............................................

Applications that don't use Messenger usually don't send a ``type`` header, and
Messenger can't decode their messages without it. If the transport carries a
single kind of message, define your own serializer service and pass it the type
of these messages (either a class name or a serialized type name):

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            app.orders_serializer:
                class: Symfony\Component\Messenger\Transport\Serialization\InteropSerializer
                arguments:
                    - '@messenger.transport.symfony_serializer'
                    # the type of the messages that have no "type" header
                    - 'App\Message\OrderPlaced'

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Message\OrderPlaced;
        use Symfony\Component\Messenger\Transport\Serialization\InteropSerializer;

        return App::config([
            'services' => [
                'app.orders_serializer' => [
                    'class' => InteropSerializer::class,
                    'arguments' => [
                        service('messenger.transport.symfony_serializer'),
                        // the type of the messages that have no "type" header
                        OrderPlaced::class,
                    ],
                ],
            ],
        ]);

Then, use ``app.orders_serializer`` as the ``serializer`` option of the
transport.

If the transport carries several kinds of messages, pass a closure that returns
the type of each message instead. The closure receives the ``body`` and
``headers`` of the encoded message, but not its ``extra`` key, because
:ref:`message signatures <messenger-message-signing>` don't cover it::

    // src/Messenger/OrderEventTypeResolver.php
    namespace App\Messenger;

    use App\Message\OrderCancelled;
    use App\Message\OrderPlaced;

    class OrderEventTypeResolver
    {
        public function __invoke(array $encodedEnvelope): ?string
        {
            // the producer names the event in the "event" property of the body
            $payload = json_decode($encodedEnvelope['body'], true);

            return match ($payload['event'] ?? null) {
                'order_placed' => OrderPlaced::class,
                'order_cancelled' => OrderCancelled::class,
                // returning null makes the message fail to decode
                default => null,
            };
        }
    }

In the service definition, replace the message type with
``!closure '@App\Messenger\OrderEventTypeResolver'`` in YAML or with
``closure(service(OrderEventTypeResolver::class))`` in PHP.

.. _messenger-interop-stamp-headers:

Sharing Stamps with Other Applications
......................................

The interop serializer sends the identity of each message as plain headers:
the ``MessageIdStamp``, ``CorrelationStamp`` and ``CausationStamp`` are sent as
the ``message_id``, ``correlation_id`` and ``causation_id`` headers (Messenger
adds these stamps when you enable the ``identity_stamps`` option). The
receiving application turns these headers back into stamps, so the message
keeps its ID and stays in the same flow. Applications that don't use Messenger
can read and set these headers too. The :ref:`AMQP transport
<messenger-amqp-transport>` also copies the message ID and the correlation ID
to the properties of the AMQP message.

To share any other stamp, create a service that implements
:class:`Symfony\\Component\\Messenger\\Transport\\Serialization\\StampHeaderMapperInterface`.
Thanks to :ref:`autoconfiguration <services-autoconfigure>`, the
``messenger.transport.interop_serializer`` service uses it automatically::

    // src/Messenger/TenantStampHeaderMapper.php
    namespace App\Messenger;

    use App\Messenger\Stamp\TenantStamp;
    use Symfony\Component\Messenger\Envelope;
    use Symfony\Component\Messenger\Transport\Serialization\StampHeaderMapperInterface;

    class TenantStampHeaderMapper implements StampHeaderMapperInterface
    {
        public function toHeaders(Envelope $envelope): array
        {
            if (!$stamp = $envelope->last(TenantStamp::class)) {
                return [];
            }

            return ['tenant_id' => $stamp->tenantId];
        }

        public function toStamps(array $headers): array
        {
            // the headers come from another application: check their values
            if (!\is_string($tenantId = $headers['tenant_id'] ?? null)) {
                return [];
            }

            return [new TenantStamp($tenantId)];
        }
    }

A mapper never overrides the headers that the serializer writes itself, such as
``type``. When the transport :ref:`signs its messages
<messenger-message-signing>`, the signature also covers the headers added by
mappers.

A serializer service that you define yourself, like the ``app.orders_serializer``
service shown above, only sends and reads the identity stamps. To also use
your mappers, pass ``!tagged_iterator messenger.stamp_header_mapper`` (in YAML)
or ``tagged_iterator('messenger.stamp_header_mapper')`` (in PHP) as its third
argument.

.. _messenger-claim-check:

Storing Large Messages Outside the Transport
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    Claim check support was introduced in Symfony 8.2.

Message brokers limit the size of the messages they accept (for example, 1 MiB
in Amazon SQS and 64 KB by default in Beanstalkd). Instead of shrinking your
messages, you can store the big ones somewhere else and send only a reference
to them through the transport. This is known as the *claim check* pattern.

Enable it with the ``claim_check`` option of the transport, which defines the
cache pool where messages are stored and the maximum size (in bytes) of the
messages sent to the transport:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            cache:
                pools:
                    # a dedicated pool reachable by all producers and consumers
                    app.claim_check_pool:
                        adapter: cache.adapter.redis
                        # required: claims are never deleted after being
                        # consumed, so they must outlive the messages
                        default_lifetime: 604800 # 7 days

            messenger:
                transports:
                    async:
                        dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                        claim_check:
                            cache_pool: app.claim_check_pool
                            # keep it below the broker limit to leave room
                            # for the metadata added by the transport
                            max_size: 900000

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'cache' => [
                    'pools' => [
                        // a dedicated pool reachable by all producers and consumers
                        'app.claim_check_pool' => [
                            'adapter' => 'cache.adapter.redis',
                            // required: claims are never deleted after being
                            // consumed, so they must outlive the messages
                            'default_lifetime' => 604800, // 7 days
                        ],
                    ],
                ],
                'messenger' => [
                    'transports' => [
                        'async' => [
                            'dsn' => env('MESSENGER_TRANSPORT_DSN'),
                            'claim_check' => [
                                'cache_pool' => 'app.claim_check_pool',
                                // keep it below the broker limit to leave
                                // room for the metadata added by the transport
                                'max_size' => 900000,
                            ],
                        ],
                    ],
                ],
            ],
        ]);

Messages whose encoded size (body plus headers) is up to ``max_size`` bytes are
sent to the transport as usual. Bigger messages are stored in the cache pool
and the transport only receives a reference to them, made of a random
identifier and a SHA-256 checksum. When a worker receives that reference, it
loads the message from the pool, verifies its checksum and handles it as usual.

The cache pool is now part of the message delivery, so any claim that is lost
before its message is consumed (because it expired, the pool was cleared or
the cache backend evicted it) makes that message fail to decode. These messages
end up in the :ref:`failure transport <messenger-failure-transport>`, but
retrying them doesn't help because their contents are gone. That's why the
pool lifetime must be longer than the time a message can wait in the transport
(delays included), the pool shouldn't be shared with the rest of the
application and, when using Redis, its memory policy should be ``noeviction``.

Closing Connections
~~~~~~~~~~~~~~~~~~~

When using a transport that requires a connection, you can close it by calling the
:method:`Symfony\\Component\\Messenger\\Transport\\CloseableTransportInterface::close`
method to free up resources in long-running processes.

The Amazon SQS, AMPHP SQL, AMQP, Beanstalkd and Redis transports implement this
interface. If you need to close a Doctrine connection, you can do so
:ref:`using middleware <middleware-for-doctrine>`.

Symfony closes these transports automatically when
:ref:`the kernel shuts down <service-container-releasing-resources-on-shutdown>`
(e.g. at the end of each test). The
:ref:`service resets <service-container-resetting-services>` that happen
between messages in a worker don't close them, so workers keep reusing their
connections.

.. versionadded:: 8.2

    Closing the transports at kernel shutdown was introduced in Symfony 8.2.

Running Commands And External Processes
---------------------------------------

Trigger a Command
~~~~~~~~~~~~~~~~~

It is possible to trigger any command by dispatching a
:class:`Symfony\\Component\\Console\\Messenger\\RunCommandMessage`. Symfony
will handle this message and execute the command passed to the message
parameter::

    use Symfony\Component\Console\Messenger\RunCommandMessage;
    use Symfony\Component\Messenger\MessageBusInterface;

    class CleanUpService
    {
        public function __construct(private readonly MessageBusInterface $bus)
        {
        }

        public function cleanUp(): void
        {
            // Long task with some caching...

            // Once finished, dispatch some clean up commands
            $this->bus->dispatch(new RunCommandMessage('app:my-cache:clean-up --dir=var/temp'));
            $this->bus->dispatch(new RunCommandMessage('cache:clear'));
        }
    }

You can configure the behavior in the case of something going wrong during command
execution. To do so, you can use the ``throwOnFailure`` and ``catchExceptions``
parameters when creating your instance of
:class:`Symfony\\Component\\Console\\Messenger\\RunCommandMessage`.

Once handled, the handler will return a
:class:`Symfony\\Component\\Console\\Messenger\\RunCommandContext` which
contains useful information such as the exit code or the output of the
process. You can refer to the page dedicated to
:ref:`handler results <messenger-getting-handler-results>` for more information.

Trigger An External Process
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Messenger comes with a useful helper to run external processes by
dispatching a message. This takes advantage of the
:doc:`Process component </components/process>`. By dispatching a
:class:`Symfony\\Component\\Process\\Messenger\\RunProcessMessage`, Messenger
will create a new process with the parameters you passed::

    use Symfony\Component\Messenger\MessageBusInterface;
    use Symfony\Component\Process\Messenger\RunProcessMessage;

    class CleanUpService
    {
        public function __construct(
            private readonly MessageBusInterface $bus,
        ) {
        }

        public function cleanUp(): void
        {
            $this->bus->dispatch(new RunProcessMessage(['rm', '-rf', 'var/log/temp/*'], cwd: '/my/custom/working-dir'));

            // ...
        }
    }

If you want to use shell features such as redirections or pipes, use the static
:method:`Symfony\\Component\\Process\\Messenger\\RunProcessMessage::fromShellCommandline` factory method::

    use Symfony\Component\Messenger\MessageBusInterface;
    use Symfony\Component\Process\Messenger\RunProcessMessage;

    class CleanUpService
    {
        public function __construct(
            private readonly MessageBusInterface $bus,
        ) {
        }

        public function cleanUp(): void
        {
            $this->bus->dispatch(RunProcessMessage::fromShellCommandline('echo "Hello World" > var/log/hello.txt'));

            // ...
        }
    }

For more information, read the documentation about
:ref:`using features from the OS shell <process-using-features-from-the-os-shell>`.

Once handled, the handler will return a
:class:`Symfony\\Component\\Process\\Messenger\\RunProcessContext` which
contains useful information such as the exit code or the output of the
process. You can refer to the page dedicated to
:ref:`handler results <messenger-getting-handler-results>` for more information.

Securing Messages with Signatures
---------------------------------

When messages are sent to message queues, there is a potential security risk
if an attacker injects forged payloads into the queue. Although message queues
should be properly secured to prevent unauthorized access, Symfony adds an extra
layer of protection by supporting message signing.

This is particularly important for handlers that execute commands or processes,
which is why the handlers of ``RunCommandMessage``, ``RunProcessMessage`` and
``ServiceCallMessage`` require a signature **by default**.

.. _messenger-message-signing:

Requiring a Signature in a Handler
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To make a handler refuse messages without a verified signature, set its
``sign`` option to ``true``:

.. configuration-block::

    .. code-block:: php-attributes

        // src/MessageHandler/SmsNotificationHandler.php
        namespace App\MessageHandler;

        use App\Message\SmsNotification;
        use Symfony\Component\Messenger\Attribute\AsMessageHandler;

        #[AsMessageHandler(sign: true)]
        class SmsNotificationHandler
        {
            public function __invoke(SmsNotification $message): void
            {
                // ... handle message
            }
        }

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\MessageHandler\SmsNotificationHandler:
                tags:
                    - { name: messenger.message_handler, sign: true }

    .. code-block:: php

        // config/services.php
        use App\MessageHandler\SmsNotificationHandler;

        $container->register(SmsNotificationHandler::class)
            ->addTag('messenger.message_handler', ['sign' => true]);

This handler accepts the messages that your application dispatches and handles
in the same process, and the messages received from a transport that
:ref:`signs all its messages <messenger-transport-signing>`. If you handle
these messages asynchronously, route them to such a transport.

If you route them to a transport that doesn't sign all its messages, Symfony
still signs and verifies them one by one. This behavior is deprecated, and
the handler will refuse those messages in the next major version.

.. deprecated:: 8.2

    Signing messages per handler instead of per transport was deprecated in
    Symfony 8.2.

The signature covers the body of the message and every header that the
serializer writes, except ``Content-Type``. When the signature is valid, the
serializer only reads the signed headers, so it ignores any header added after
the message was sent.

.. versionadded:: 8.2

    Signing every header that the serializer writes was introduced in Symfony
    8.2.

.. _messenger-transport-signing:

Signing All Messages of a Transport
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``sign`` option of transports was introduced in Symfony 8.2.

Enable the ``sign`` option of a transport to sign all the messages sent to it
with an HMAC computed from the secret configured in the
:ref:`signing_secret <reference-messenger-serializer-signing-secret>` option
(which defaults to the ``kernel.secret`` parameter). Symfony checks the
signature of received messages before reading anything from them:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                failure_transport: failed

                transports:
                    async:
                        dsn: '%env(MESSENGER_TRANSPORT_DSN)%'
                        # sign all messages sent to this transport and refuse
                        # received messages without a valid signature
                        sign: true
                    failed:
                        dsn: 'doctrine://default?queue_name=failed'
                        sign: true

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'failure_transport' => 'failed',

                    'transports' => [
                        'async' => [
                            'dsn' => env('MESSENGER_TRANSPORT_DSN'),
                            // sign all messages sent to this transport and refuse
                            // received messages without a valid signature
                            'sign' => true,
                        ],
                        'failed' => [
                            'dsn' => 'doctrine://default?queue_name=failed',
                            'sign' => true,
                        ],
                    ],
                ],
            ],
        ]);

The signature also records whether the message is trusted. Messages dispatched
by your application and messages whose signature was verified on receipt are
signed as *verified*. Any other message (e.g. a message that failed on a
transport that doesn't sign) is signed as *unverified*. The trust level is part
of the signature, so a message can't become trusted while it waits in a queue.

Keep in mind the following behaviors:

* A received message without a valid signature (e.g. unsigned or signed with a
  different secret) is refused. It isn't retried and goes to the
  :ref:`failure transport <messenger-failure-transport>`, where retrying it
  fails again.
* Signing transports refuse messages signed as unverified. The only exception
  is the failure transport, which accepts them so you can retry them with the
  ``messenger:failed:retry`` command. However, the handlers that
  :ref:`require a signature <messenger-message-signing>` refuse them.
* If a transport signs all messages, its failure transport and its
  :ref:`outbox <messenger-outbox>` must sign them too (otherwise, the container
  doesn't compile). The opposite isn't required: you can enable signing only
  on the failure transport, so that it refuses any message added to or changed
  in its queue by someone else.
* Enable this option only on transports with no pending messages, because
  Symfony refuses the messages queued before without a valid signature.

.. _messenger-signing-secret-rotation:

Rotating the Signing Secret
~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you change the signing secret, the messages signed with the previous secret
that are still waiting in a transport fail the signature check and are not
handled. To change the secret without losing those messages, list the new
secret first and the previous one after it in the ``signing_secret`` option:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                serializer:
                    # the first secret signs new messages, all of them verify
                    signing_secret:
                        - '%env(MESSENGER_SIGNING_SECRET)%'
                        - '%kernel.secret%'

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'serializer' => [
                        // the first secret signs new messages, all of them verify
                        'signing_secret' => [
                            env('MESSENGER_SIGNING_SECRET'),
                            param('kernel.secret'),
                        ],
                    ],
                ],
            ],
        ]);

Messages are signed again with the first secret each time they're retried.
Remove the previous secret once all the messages signed with it have been
consumed, including the ones stored in the failure transport.

When several applications exchange messages through the same transports,
first add the new secret as the second item of the list in all of them, so
they all accept it. Then, move it to the first position in all of them.

.. versionadded:: 8.2

    The ``signing_secret`` option was introduced in Symfony 8.2.

Pinging A Webservice
--------------------

Sometimes, you may need to regularly ping a webservice to get its status, e.g.
whether it is up or down. It is possible to do so by dispatching a
:class:`Symfony\\Component\\HttpClient\\Messenger\\PingWebhookMessage`::

    use Symfony\Component\HttpClient\Messenger\PingWebhookMessage;
    use Symfony\Component\Messenger\MessageBusInterface;

    class LivenessService
    {
        public function __construct(private readonly MessageBusInterface $bus)
        {
        }

        public function ping(): void
        {
            // An HttpExceptionInterface is thrown on 3xx/4xx/5xx
            $this->bus->dispatch(new PingWebhookMessage('GET', 'https://example.com/status'));

            // Ping, but does not throw on 3xx/4xx/5xx
            $this->bus->dispatch(new PingWebhookMessage('GET', 'https://example.com/status', throw: false));

            // Any valid HttpClientInterface option can be used
            $this->bus->dispatch(new PingWebhookMessage('POST', 'https://example.com/status', [
                'headers' => [
                    'Authorization' => 'Bearer ...'
                ],
                'json' => [
                    'data' => 'some-data',
                ],
            ]));
        }
    }

The handler will return a
:class:`Symfony\\Contracts\\HttpClient\\ResponseInterface`, allowing you to
gather and process information returned by the HTTP request.

Getting Results from your Handlers
----------------------------------

When a message is handled, the :class:`Symfony\\Component\\Messenger\\Middleware\\HandleMessageMiddleware`
adds a :class:`Symfony\\Component\\Messenger\\Stamp\\HandledStamp` for each object that handled the message.
You can use this to get the value returned by the handler(s)::

    use Symfony\Component\Messenger\MessageBusInterface;
    use Symfony\Component\Messenger\Stamp\HandledStamp;

    $envelope = $messageBus->dispatch(new SomeMessage());

    // get the value that was returned by the last message handler
    $handledStamp = $envelope->last(HandledStamp::class);
    $handledStamp->getResult();

    // or get info about all of the handlers
    $handledStamps = $envelope->all(HandledStamp::class);

.. _messenger-getting-handler-results:

Getting Results when Working with Command & Query Buses
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Messenger component can be used in CQRS architectures where command & query
buses are central pieces of the application. Read Martin Fowler's
`article about CQRS`_ to learn more and
:ref:`how to configure multiple buses <messenger-multiple-buses>`.

As queries are usually synchronous and expected to be handled once,
getting the result from the handler is a common need.

A :class:`Symfony\\Component\\Messenger\\HandleTrait` exists to get the result
of the handler when processing synchronously. It also ensures that exactly one
handler is registered. The ``HandleTrait`` can be used in any class that has a
``$messageBus`` property::

    // src/Action/ListItems.php
    namespace App\Action;

    use App\Message\ListItemsQuery;
    use App\MessageHandler\ListItemsQueryResult;
    use Symfony\Component\DependencyInjection\Attribute\Target;
    use Symfony\Component\Messenger\HandleTrait;
    use Symfony\Component\Messenger\MessageBusInterface;

    class ListItems
    {
        use HandleTrait;

        // HandleTrait requires a property named $messageBus
        public function __construct(
            #[Target('query.bus')] private MessageBusInterface $messageBus,
        ) {
        }

        public function __invoke(): void
        {
            $result = $this->query(new ListItemsQuery(/* ... */));

            // Do something with the result
            // ...
        }

        // Creating such a method is optional, but allows type-hinting the result
        private function query(ListItemsQuery $query): ListItemsQueryResult
        {
            return $this->handle($query);
        }
    }

Therefore, you can use the trait to create command & query bus classes.
For example, you could create a special ``QueryBus`` class and inject it
wherever you need a query bus behavior instead of the ``MessageBusInterface``::

    // src/MessageBus/QueryBus.php
    namespace App\MessageBus;

    use Symfony\Component\Messenger\Envelope;
    use Symfony\Component\Messenger\HandleTrait;
    use Symfony\Component\Messenger\MessageBusInterface;

    class QueryBus
    {
        use HandleTrait;

        // the parameter must be named $queryBus to trigger autowiring of the 'query.bus' service
        public function __construct(MessageBusInterface $queryBus)
        {
            // HandleTrait requires a property named $messageBus
            $this->messageBus = $queryBus;
        }

        /**
         * @param object|Envelope $query
         *
         * @return mixed The handler returned value
         */
        public function query($query): mixed
        {
            return $this->handle($query);
        }
    }

You can also add new stamps when handling a message; they will be appended
to the existing ones::

    $this->handle(new SomeMessage($data), [new SomeStamp(), new AnotherStamp()]);

When a handler fails while handling a message synchronously, the bus throws a
:class:`Symfony\\Component\\Messenger\\Exception\\HandlerFailedException`
that wraps the exception thrown by the handler. If the code that dispatches the
message needs that original exception (e.g. a controller that turns a "not
found" exception into a 404 response), enable the ``unwrap_exceptions`` option
of the bus to get it directly:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                buses:
                    query.bus:
                        unwrap_exceptions: true

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'buses' => [
                        'query.bus' => [
                            'unwrap_exceptions' => true,
                        ],
                    ],
                ],
            ],
        ]);

The bus still throws the ``HandlerFailedException`` when more than one handler
fails and when it handles a message received from a transport (e.g. in a
worker), because the retry logic relies on that exception.

.. versionadded:: 8.2

    The ``unwrap_exceptions`` option was introduced in Symfony 8.2.

Customizing Handlers
--------------------

.. _messenger-handler-config:

Manually Configuring Handlers
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Symfony will normally :ref:`find and register your handler automatically <messenger-handler>`.
But, you can also configure a handler manually - and pass it some extra config -
by using the ``#[AsMessageHandler]`` attribute or tagging the handler service
with ``messenger.message_handler``.

.. configuration-block::

    .. code-block:: php-attributes

        // src/MessageHandler/SmsNotificationHandler.php
        namespace App\MessageHandler;

        use App\Message\OtherSmsNotification;
        use App\Message\SmsNotification;
        use Symfony\Component\Messenger\Attribute\AsMessageHandler;

        #[AsMessageHandler(fromTransport: 'async', priority: 10)]
        class SmsNotificationHandler
        {
            public function __invoke(SmsNotification $message): void
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\MessageHandler\SmsNotificationHandler:
                tags: [messenger.message_handler]

                # or configure with options
                tags:
                    -
                        name: messenger.message_handler
                        # only needed if it can't be guessed by type-hint
                        handles: App\Message\SmsNotification

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Message\SmsNotification;
        use App\MessageHandler\SmsNotificationHandler;

        return App::config([
            'services' => [
                SmsNotificationHandler::class => [
                    'tags' => ['messenger.message_handler'],

                    // or configure with options
                    'tags' => [
                        [
                            'messenger.message_handler' => [
                                // only needed if it can't be guessed by type-hint
                                'handles' => SmsNotification::class,
                            ],
                        ],
                    ],
                ],
            ],
        ]);

Possible options to configure with tags are:

``after``
    One or more handlers (service IDs, class names or ``service::method``) that
    must run before this handler (see :ref:`messenger-ordering-handlers`).

    .. versionadded:: 8.2

        The ``after`` option was introduced in Symfony 8.2.

``before``
    One or more handlers (service IDs, class names or ``service::method``) that
    must run after this handler (see :ref:`messenger-ordering-handlers`).

    .. versionadded:: 8.2

        The ``before`` option was introduced in Symfony 8.2.

``bus``
    Name of the bus from which the handler can receive messages, by default all buses.

``from_transport``
    Name of the transport from which the handler can receive messages, by default
    all transports.

``handles``
    Type of messages (FQCN) that can be processed by the handler, only needed if
    it can't be guessed by type-hint.

``method``
    Name of the method that will process the message.

``priority``
    Defines the order in which the handler is executed when multiple handlers
    can process the same message. Handlers with a higher priority run first,
    and each handler starts only after the previous one has fully completed.
    When omitted, the ``before`` and ``after`` options decide the position of
    the handler; without them, the handler behaves as if its priority were
    ``0``.

``sign``
    Whether messages handled by this handler should be cryptographically signed
    to prevent tampering. When enabled, messages are signed using HMAC with the
    application's secret key. Default: ``false``.

``transport``
    Name of the transport to route the handled messages to. The handler then
    only receives messages from that transport, as with ``from_transport``
    (see :ref:`messenger-handler-transport`).

    .. versionadded:: 8.2

        The ``transport`` option was introduced in Symfony 8.2.

.. _messenger-ordering-handlers:

Ordering Handlers
~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``before`` and ``after`` options of message handlers were introduced
    in Symfony 8.2.

When a message has several handlers, they run in descending order of
``priority``. To run a handler before or after another one without knowing
its priority, use the ``before`` and ``after`` options. For example, a handler
that sends a welcome email can run after the audit log handler has finished:

.. configuration-block::

    .. code-block:: php-attributes

        // src/MessageHandler/SendWelcomeEmailHandler.php
        namespace App\MessageHandler;

        use App\Message\UserRegistered;
        use Symfony\Component\Messenger\Attribute\AsMessageHandler;

        // no priority is needed: Symfony places the handler using the constraint
        #[AsMessageHandler(after: AuditLogHandler::class)]
        final class SendWelcomeEmailHandler
        {
            public function __invoke(UserRegistered $message): void
            {
                // ...
            }
        }

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\MessageHandler\SendWelcomeEmailHandler:
                tags:
                    - name: messenger.message_handler
                      after: 'App\MessageHandler\AuditLogHandler'

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\MessageHandler\AuditLogHandler;
        use App\MessageHandler\SendWelcomeEmailHandler;

        return App::config([
            'services' => [
                SendWelcomeEmailHandler::class => [
                    'tags' => [
                        ['messenger.message_handler' => [
                            'after' => AuditLogHandler::class,
                        ]],
                    ],
                ],
            ],
        ]);

Both options accept a single handler or a list of handlers. Each handler is
defined as a service ID or a class name, optionally followed by ``::`` and the
name of the method that handles the message (e.g.
``AuditLogHandler::class.'::handleUserRegistered'``). Without a method name,
the constraint applies to all the methods of that service that handle the
message.

Symfony checks these constraints when compiling the container:

* Targets that don't handle the message on the same bus are ignored. This way,
  a constraint that targets a handler of an optional bundle keeps working when
  that bundle isn't installed;
* If the target service handles the message, but not with the method that you
  defined, compiling the container fails. This prevents typos from turning
  into constraints that do nothing;
* Cyclic constraints also make compiling the container fail.

Constraints also work together with priorities:

* A handler without a priority is placed wherever its constraints require;
* A handler with a priority keeps it, and its constraints only reorder it
  among the handlers with that same priority. If a constraint contradicts the
  priorities, compiling the container fails.

.. note::

    Constraints apply among the handlers of one message class on one bus.
    Handlers registered for a parent class, an interface or ``*`` run in the
    same dispatch, but you can't target them with ``before`` or ``after``.

.. _handler-subscriber-options:

Handling Multiple Messages
~~~~~~~~~~~~~~~~~~~~~~~~~~

A single handler class can handle multiple messages. For that, add the
``#[AsMessageHandler]`` attribute to all the handling methods::

    // src/MessageHandler/SmsNotificationHandler.php
    namespace App\MessageHandler;

    use App\Message\OtherSmsNotification;
    use App\Message\SmsNotification;

    class SmsNotificationHandler
    {
        #[AsMessageHandler]
        public function handleSmsNotification(SmsNotification $message): void
        {
            // ...
        }

        #[AsMessageHandler]
        public function handleOtherSmsNotification(OtherSmsNotification $message): void
        {
            // ...
        }
    }

.. _messenger-transactional-messages:

Transactional Messages: Handle New Messages After Handling is Done
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A message handler can ``dispatch`` new messages while handling others, to either
the same or a different bus (if the application has
:ref:`multiple buses <messenger-multiple-buses>`). Any errors or exceptions that
occur during this process can have unintended consequences, such as:

#. If using the ``DoctrineTransactionMiddleware`` and a dispatched message throws
   an exception, then any database transactions in the original handler will be
   rolled back.
#. If the message is dispatched to a different bus, then the dispatched message
   will be handled even if some code later in the current handler throws an exception.

An Example ``RegisterUser`` Process
...................................

Consider an application with both a *command* and an *event* bus. The application
dispatches a command named ``RegisterUser`` to the command bus. The command is
handled by the ``RegisterUserHandler`` which creates a ``User`` object, stores
that object to a database and dispatches a ``UserRegistered`` message to the event bus.

There are many handlers for the ``UserRegistered`` message; one handler may send
a welcome email to the new user. This example uses the ``DoctrineTransactionMiddleware``
to wrap all database queries in one database transaction.

**Problem 1:** If an exception is thrown when sending the welcome email, then
the user will not be created because the ``DoctrineTransactionMiddleware`` will
roll back the Doctrine transaction, in which the user has been created.

**Problem 2:** If an exception is thrown when saving the user to the database,
the welcome email is still sent because it is handled asynchronously.

DispatchAfterCurrentBusMiddleware Middleware
............................................

For many applications, the desired behavior is to *only* handle messages that
are dispatched by a handler once that handler has fully finished. This can be done by
using the ``DispatchAfterCurrentBusMiddleware`` and adding a
``DispatchAfterCurrentBusStamp`` stamp to :ref:`the message Envelope <messenger-envelopes>`::

    // src/Messenger/CommandHandler/RegisterUserHandler.php
    namespace App\Messenger\CommandHandler;

    use App\Entity\User;
    use App\Messenger\Command\RegisterUser;
    use App\Messenger\Event\UserRegistered;
    use Doctrine\ORM\EntityManagerInterface;
    use Symfony\Component\Messenger\Envelope;
    use Symfony\Component\Messenger\MessageBusInterface;
    use Symfony\Component\Messenger\Stamp\DispatchAfterCurrentBusStamp;

    class RegisterUserHandler
    {
        public function __construct(
            private MessageBusInterface $eventBus,
            private EntityManagerInterface $em,
        ) {
        }

        public function __invoke(RegisterUser $command): void
        {
            $user = new User($command->getUuid(), $command->getName(), $command->getEmail());
            $this->em->persist($user);

            // The DispatchAfterCurrentBusStamp marks the event message to be handled
            // only if this handler does not throw an exception.

            $event = new UserRegistered($command->getUuid());
            $this->eventBus->dispatch(
                new Envelope($event)
                    ->with(new DispatchAfterCurrentBusStamp())
            );

            // ...
        }
    }

.. code-block:: php

    // src/Messenger/EventSubscriber/WhenUserRegisteredThenSendWelcomeEmail.php
    namespace App\Messenger\EventSubscriber;

    use App\Entity\User;
    use App\Messenger\Event\UserRegistered;
    use Doctrine\ORM\EntityManagerInterface;
    use Symfony\Component\Mailer\MailerInterface;
    use Symfony\Component\Mime\RawMessage;

    class WhenUserRegisteredThenSendWelcomeEmail
    {
        public function __construct(
            private MailerInterface $mailer,
            private EntityManagerInterface $em,
        ) {
        }

        public function __invoke(UserRegistered $event): void
        {
            $user = $this->em->getRepository(User::class)->find($event->getUuid());

            $this->mailer->send(new RawMessage('Welcome '.$user->getFirstName()));
        }
    }

This means that the ``UserRegistered`` message would not be handled until
*after* the ``RegisterUserHandler`` had completed and the new ``User`` was
persisted to the database. If the ``RegisterUserHandler`` encounters an
exception, the ``UserRegistered`` event will never be handled. And if an
exception is thrown while sending the welcome email, the Doctrine transaction
will not be rolled back.

.. note::

    If ``WhenUserRegisteredThenSendWelcomeEmail`` throws an exception, that
    exception will be wrapped into a ``DelayedMessageHandlingException``. Using
    ``DelayedMessageHandlingException::getWrappedExceptions`` will give you all
    exceptions that are thrown while handling a message with the
    ``DispatchAfterCurrentBusStamp``.

The ``dispatch_after_current_bus`` middleware is enabled by default. If you're
configuring your middleware manually, be sure to register
``dispatch_after_current_bus`` before ``doctrine_transaction`` in the middleware
chain. Also, the ``dispatch_after_current_bus`` middleware must be loaded for
*all* of the buses being used.

When the current message is received from a transport that has an
:ref:`inbox <messenger-inbox>`, the messages dispatched with the
``DispatchAfterCurrentBusStamp`` must be sent to a transport that has an
:ref:`outbox <messenger-outbox>`.

.. _messenger-chain:

Chaining Messages
~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``ChainStamp`` was introduced in Symfony 8.2.

Some processes run in steps, each one starting only when the previous one
succeeded (e.g. charge the customer, then ship the order). Instead of making
each handler dispatch the next message, dispatch the first message with a
:class:`Symfony\\Component\\Messenger\\Stamp\\ChainStamp` that lists the next
ones::

    use App\Message\AskForReview;
    use App\Message\ChargeCard;
    use App\Message\ShipOrder;
    use Symfony\Component\Messenger\Envelope;
    use Symfony\Component\Messenger\Stamp\ChainStamp;
    use Symfony\Component\Messenger\Stamp\DelayStamp;

    // dispatches ChargeCard with a ChainStamp that lists the other messages
    $bus->dispatch(ChainStamp::envelope(
        new ChargeCard($orderId),
        new ShipOrder($orderId),
        // wrap a message in an envelope to give it its own stamps
        // (e.g. to ask for a review one week after shipping the order)
        new Envelope(new AskForReview($orderId), [
            DelayStamp::delayFor(new \DateInterval('P7D')),
        ]),
    ));

Messenger dispatches each message only after all the handlers of the previous
message succeed, and outside of the transaction that the
``doctrine_transaction`` middleware opens for the previous message (like
:ref:`transactional messages <messenger-transactional-messages>`). Each
message carries the ones that follow it, so a failing message stops the chain
and retrying that message resumes the chain where it stopped.

When the previous message was received from a transport, the next message is
sent to that same transport, unless its routing configuration or a
``TransportNamesStamp`` sends it elsewhere. This way, each message of the chain
is retried on its own.

A message handled by a :ref:`batch handler <messenger-handler-batch>` can't
carry the next messages of a chain, so put that message last in the chain.

.. _messenger-dispatch-on-failure:

Dispatching a Message When Another One Fails
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``DispatchOnFailureStamp`` was introduced in Symfony 8.2.

When a message fails, your application might need to undo what the previous
messages did (e.g. cancel the order when charging the customer or shipping the
order fails). Add a
:class:`Symfony\\Component\\Messenger\\Stamp\\DispatchOnFailureStamp` that
holds the message to dispatch in that case::

    use App\Message\CancelOrder;
    use App\Message\ChargeCard;
    use App\Message\ShipOrder;
    use Symfony\Component\Messenger\Stamp\ChainStamp;
    use Symfony\Component\Messenger\Stamp\DispatchOnFailureStamp;

    $bus->dispatch(
        ChainStamp::envelope(new ChargeCard($orderId), new ShipOrder($orderId))
            ->with(new DispatchOnFailureStamp(new CancelOrder($orderId)))
    );

The failure message replaces the
:ref:`failure transport <messenger-failure-transport>`: when a message fails
for good, Messenger dispatches its failure message instead of sending the
failed message to the failure transport. The failed message only goes to the
failure transport when Messenger can't dispatch the failure message (e.g.
because the handler of the failure message throws an exception).

A message fails for good when a worker stops retrying it or, if the message is
handled synchronously, as soon as one of its handlers throws an exception. In
that last case, ``dispatch()`` dispatches the failure message and then throws
the exception. However, when the message is routed to a ``sync://`` transport
whose ``failure_transport`` option is enabled, ``dispatch()`` doesn't throw: it
returns the envelope of the failed message with a new ``ErrorDetailsStamp``.

In a chain, each message passes its ``DispatchOnFailureStamp`` to the next
message, unless that message has its own one. This way, Messenger dispatches
the failure message only once, no matter which message of the chain fails.

The failure message gets a
:class:`Symfony\\Component\\Messenger\\Stamp\\FailedMessageStamp` that holds
the message that failed and an
:class:`Symfony\\Component\\Messenger\\Stamp\\ErrorDetailsStamp` that describes
the error. Its handler can get them by adding arguments typed with these stamp
classes::

    // src/MessageHandler/CancelOrderHandler.php
    namespace App\MessageHandler;

    use App\Message\CancelOrder;
    use App\Message\ShipOrder;
    use Symfony\Component\Messenger\Attribute\AsMessageHandler;
    use Symfony\Component\Messenger\Stamp\ErrorDetailsStamp;
    use Symfony\Component\Messenger\Stamp\FailedMessageStamp;

    #[AsMessageHandler]
    final class CancelOrderHandler
    {
        public function __invoke(
            CancelOrder $message,
            FailedMessageStamp $failedMessage,
            ErrorDetailsStamp $errorDetails,
        ): void {
            if ($failedMessage->getMessage() instanceof ShipOrder) {
                // ... refund the customer, who was charged already
            }

            // ... cancel the order and log $errorDetails->getExceptionMessage()
        }
    }

.. _messenger-handler-transport:

Binding Handlers to Different Transports
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Each message can have multiple handlers, and when a message is consumed
*all* of its handlers are called. But you can also configure a handler to only
be called when it's received from a *specific* transport. This allows you to
have a single message where each handler is called by a different "worker"
that's consuming a different transport.

Suppose you have an ``UploadedImage`` message with two handlers:

* ``ThumbnailUploadedImageHandler``: you want this to be handled by
  a transport called ``image_transport``

* ``NotifyAboutNewUploadedImageHandler``: you want this to be handled
  by a transport called ``async_priority_normal``

To do this, add the ``transport`` option to each handler::

    // src/MessageHandler/ThumbnailUploadedImageHandler.php
    namespace App\MessageHandler;

    use App\Message\UploadedImage;
    use Symfony\Component\Messenger\Attribute\AsMessageHandler;

    #[AsMessageHandler(transport: 'image_transport')]
    class ThumbnailUploadedImageHandler
    {
        public function __invoke(UploadedImage $uploadedImage): void
        {
            // do some thumbnailing
        }
    }

And similarly::

    // src/MessageHandler/NotifyAboutNewUploadedImageHandler.php
    // ...

    #[AsMessageHandler(transport: 'async_priority_normal')]
    class NotifyAboutNewUploadedImageHandler
    {
        // ...
    }

This option routes the ``UploadedImage`` message to *both* transports and binds
each handler to its own transport, so you don't need to add anything to the
``routing`` configuration. You can now consume each transport:

.. code-block:: terminal

    # will only call ThumbnailUploadedImageHandler when handling the message
    $ php bin/console messenger:consume image_transport -vv

    $ php bin/console messenger:consume async_priority_normal -vv

The transports declared by handlers are added to the rest of the routing of the
message (defined in the ``routing`` configuration, with the ``#[AsMessage]``
attribute or with a namespace wildcard) and a message is never sent twice to
the same transport. Run the ``debug:messenger`` command to see which routes
come from the ``#[AsMessageHandler]`` attribute.

.. versionadded:: 8.2

    The ``transport`` option of ``#[AsMessageHandler]`` was introduced in
    Symfony 8.2.

.. warning::

    If a handler is not bound to any transport, it will be executed on *every*
    transport that the message is received from. To keep a handler synchronous
    while other handlers of the same message are asynchronous, bind it to a
    :ref:`sync transport <messenger-handling-messages-synchronously>`.

The ``from_transport`` option only binds the handler to a transport, without
routing the message to it. If you use it, keep the ``routing`` configuration in
sync with the handlers::

    // src/MessageHandler/ThumbnailUploadedImageHandler.php
    namespace App\MessageHandler;

    use App\Message\UploadedImage;
    use Symfony\Component\Messenger\Attribute\AsMessageHandler;

    #[AsMessageHandler(fromTransport: 'image_transport')]
    class ThumbnailUploadedImageHandler
    {
        // ...
    }

    // src/MessageHandler/NotifyAboutNewUploadedImageHandler.php
    // ...

    #[AsMessageHandler(fromTransport: 'async_priority_normal')]
    class NotifyAboutNewUploadedImageHandler
    {
        // ...
    }

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    async_priority_normal: # ...
                    image_transport: # ...

                routing:
                    # ...
                    'App\Message\UploadedImage': [image_transport, async_priority_normal]

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'async_priority_normal' => // ...,
                        'image_transport' => // ...,
                    ],
                    'routing' => [
                        'App\Message\UploadedImage' => ['image_transport', 'async_priority_normal'],
                    ],
                ],
            ],
        ]);

.. _messenger-handler-batch:

Process Messages by Batches
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Instead of processing messages one by one, you can group them into batches.
The handler collects messages until the batch is full, then processes them
all at once. To create a batch handler, implement
:class:`Symfony\\Component\\Messenger\\Handler\\BatchHandlerInterface` and
use :class:`Symfony\\Component\\Messenger\\Handler\\BatchHandlerTrait`::

    use Symfony\Component\Messenger\Handler\Acknowledger;
    use Symfony\Component\Messenger\Handler\BatchHandlerInterface;
    use Symfony\Component\Messenger\Handler\BatchHandlerTrait;

    class MyBatchHandler implements BatchHandlerInterface
    {
        use BatchHandlerTrait;

        public function __invoke(MyMessage $message, ?Acknowledger $ack = null): mixed
        {
            return $this->handle($message, $ack);
        }

        private function process(array $jobs): void
        {
            foreach ($jobs as [$message, $ack]) {
                try {
                    // compute $result from $message...

                    // acknowledge the processing of the message
                    $ack->ack($result);
                } catch (\Throwable $e) {
                    $ack->nack($e);
                }
            }
        }
    }

When the ``$ack`` argument of ``__invoke()`` is ``null``, the message is
expected to be handled synchronously. Otherwise, ``__invoke()`` is expected to
return the number of pending messages. The :class:`Symfony\\Component\\Messenger\\Handler\\BatchHandlerTrait`
handles this for you.

By default, batches are processed in groups of ``10`` messages. Override the
``getBatchSize()`` method to change this::

    class MyBatchHandler implements BatchHandlerInterface
    {

        // ...

        private function getBatchSize(): int
        {
            return 100;
        }
    }

Pending batches are also **flushed when the worker is idle or stopped**. The
trait defines a default idle timeout of ``1`` second: if no new messages arrive
within that time, the pending batch is flushed regardless of its size. Override
the ``getIdleTimeout()`` method to change this value, or return ``null`` to
disable the idle timeout entirely::

    class MyBatchHandler implements BatchHandlerInterface
    {

        // ...

        private function getIdleTimeout(): ?int
        {
            return 5;
        }
    }

.. versionadded:: 8.1

    The ``getIdleTimeout()`` method was introduced in Symfony 8.1.

The worker doesn't process a full batch while it handles the message that
completes the batch. Instead, it processes the batch in a separate dispatch,
right after the dispatch of that message. It does the same with pending batches
when it's idle or stopped. This way, if you use the
:ref:`doctrine_transaction middleware <middleware-doctrine>`, the ``process()``
method runs in its own database transaction: if another handler of the message
that completes the batch fails, the worker retries only that message and the
database keeps the changes made by the batch.

Batch handlers that don't use ``BatchHandlerTrait`` can get the same behavior
by calling the ``deferFlush()`` method of the ``Acknowledger`` when their batch
is full. If this method returns ``true``, the worker calls ``flush(true)`` on
the handler right after the dispatch::

    public function __invoke(MyMessage $message, ?Acknowledger $ack = null): mixed
    {
        // ... if $ack is null, handle the message now and return its result

        $this->jobs[] = [$message, $ack];

        // flush the batch now if the worker can't flush it after the dispatch
        if (\count($this->jobs) >= 100 && !$ack->deferFlush()) {
            $this->flush(true);
        }

        return \count($this->jobs);
    }

.. versionadded:: 8.2

    Processing a full batch in a separate dispatch and the ``deferFlush()``
    method were introduced in Symfony 8.2.

Extending Messenger
-------------------

.. _messenger-envelopes-stamps:
.. _messenger-envelopes:

Envelopes & Stamps
~~~~~~~~~~~~~~~~~~

A message can be any PHP object. Sometimes, you may need to configure something
extra about the message - like the way it should be handled inside AMQP or adding
a delay before the message should be handled. You can do that by adding a "stamp"
to your message::

    use Symfony\Component\Messenger\Envelope;
    use Symfony\Component\Messenger\MessageBusInterface;
    use Symfony\Component\Messenger\Stamp\DelayStamp;

    public function index(MessageBusInterface $bus): void
    {
        // wait 5 seconds before processing
        $bus->dispatch(new SmsNotification('...'), [
            new DelayStamp(5000),
        ]);

        // or explicitly create an Envelope
        $bus->dispatch(new Envelope(new SmsNotification('...'), [
            new DelayStamp(5000),
        ]));

        // ...
    }

Internally, each message is wrapped in an ``Envelope``, which holds the message
and stamps. You can create this manually or allow the message bus to do it. There
are a variety of different stamps for different purposes and they're used internally
to track information about a message - like the message bus that's handling it
or if it's being retried after failure.

.. tip::

    A handler can receive the envelope and its stamps as
    :ref:`arguments <messenger-handler-arguments>`.

If you need to add metadata or some configuration to a message, wrap it with the
:class:`Symfony\\Component\\Messenger\\Envelope` class and add stamps. For
example, to set the serialization groups used when the message goes through the
transport layer, use the ``SerializerStamp`` stamp::

    use Symfony\Component\Messenger\Envelope;
    use Symfony\Component\Messenger\Stamp\SerializerStamp;

    $bus->dispatch(
        new Envelope($message)->with(new SerializerStamp([
            // groups are applied to the whole message, so make sure
            // to define the group for every embedded object
            'groups' => ['my_serialization_groups'],
        ]))
    );

Here are some important envelope stamps that are shipped with the Symfony Messenger:

* :class:`Symfony\\Component\\Messenger\\Stamp\\DelayStamp`,
  to delay handling of an asynchronous message.
* :class:`Symfony\\Component\\Messenger\\Bridge\\Amqp\\Transport\\AmqpPriorityStamp` and
  :class:`Symfony\\Component\\Messenger\\Bridge\\Beanstalkd\\Transport\\BeanstalkdPriorityStamp`,
  to prioritize messages of the same type within a queue.
* :class:`Symfony\\Component\\Messenger\\Stamp\\DispatchAfterCurrentBusStamp`,
  to make the message be handled after the current bus has executed. Read more
  at :ref:`messenger-transactional-messages`.
* :class:`Symfony\\Component\\Messenger\\Stamp\\HandledStamp`,
  a stamp that marks the message as handled by a specific handler.
  Allows accessing the handler returned value and the handler name.
* :class:`Symfony\\Component\\Messenger\\Stamp\\ReceivedStamp`,
  an internal stamp that marks the message as received from a transport.
* :class:`Symfony\\Component\\Messenger\\Stamp\\SentStamp`,
  a stamp that marks the message as sent by a specific sender.
  Allows accessing the sender FQCN and the alias if available from the
  :class:`Symfony\\Component\\Messenger\\Transport\\Sender\\SendersLocator`.
* :class:`Symfony\\Component\\Messenger\\Stamp\\SerializerStamp`,
  to configure the serialization groups used by the transport.
* :class:`Symfony\\Component\\Messenger\\Stamp\\ValidationStamp`,
  to configure the validation groups used when the validation middleware is enabled.
* :class:`Symfony\\Component\\Messenger\\Stamp\\ErrorDetailsStamp`,
  an internal stamp added when a message fails due to an exception in the handler.
* :class:`Symfony\\Component\\Scheduler\\Messenger\\ScheduledStamp`,
  a stamp that marks the message as produced by a scheduler. This helps
  differentiate it from messages created "manually". You can learn more about it
  in the :doc:`Scheduler documentation </scheduler>`.

.. versionadded:: 8.1

    The ``AmqpPriorityStamp`` was introduced in Symfony 8.1.

.. note::

    The :class:`Symfony\\Component\\Messenger\\Stamp\\ErrorDetailsStamp` stamp
    contains a :class:`Symfony\\Component\\ErrorHandler\\Exception\\FlattenException`,
    which is a representation of the exception that made the message fail. You can
    get this exception with the
    :method:`Symfony\\Component\\Messenger\\Stamp\\ErrorDetailsStamp::getFlattenException`
    method. This exception is normalized thanks to the
    :class:`Symfony\\Component\\Messenger\\Transport\\Serialization\\Normalizer\\FlattenExceptionNormalizer`
    which helps error reporting in the Messenger context.

If you want to examine all stamps on an envelope, use the ``$envelope->all()``
method, which returns all stamps grouped by type (FQCN). Alternatively, you can
iterate through all stamps of a specific type by using the FQCN as the first
parameter of this method (e.g. ``$envelope->all(ReceivedStamp::class)``).

.. note::

    Any stamp must be serializable using the Symfony Serializer component
    if it goes through a transport using the :class:`Symfony\\Component\\Messenger\\Transport\\Serialization\\Serializer`
    base serializer.

.. _messenger-default-stamps:

Default Stamps on Messages
~~~~~~~~~~~~~~~~~~~~~~~~~~

Messages can define their own default stamps when dispatched by implementing
:class:`Symfony\\Component\\Messenger\\Message\\DefaultStampsProviderInterface`.

This is useful when a message always requires the same stamps, such as a delay
stamp or a routing stamp. Instead of providing these stamps at every dispatch
call site, the message itself can declare them once::

    use Symfony\Component\Messenger\Message\DefaultStampsProviderInterface;
    use Symfony\Component\Messenger\Stamp\DelayStamp;

    class ExportReportMessage implements DefaultStampsProviderInterface
    {
        public function getDefaultStamps(): array
        {
            // this stamp will be added automatically on dispatch
            return [new DelayStamp(1000)];
        }
    }

When dispatching the message, default stamps are added only if no other stamp of
the same class already exists on the envelope::

    // DelayStamp(1000) is added by default
    $bus->dispatch(new ExportReportMessage());

    // the explicit DelayStamp(500) overrides the default one
    $bus->dispatch(
        new ExportReportMessage(),
        [new DelayStamp(500)]
    );

.. _messenger-propagated-stamps:

Propagating Stamps to Dispatched Messages
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``PropagatedStampInterface`` and the ``CorrelationStamp`` were
    introduced in Symfony 8.2.

Handlers often dispatch other messages, and those messages need some context
about the flow they belong to, such as the tenant or the user who started it.
Instead of adding this context as a property of every message class only to pass
it along, put it in a stamp that implements
:class:`Symfony\\Component\\Messenger\\Stamp\\PropagatedStampInterface`::

    // src/Message/Stamp/TenantStamp.php
    namespace App\Message\Stamp;

    use Symfony\Component\Messenger\Stamp\PropagatedStampInterface;

    final class TenantStamp implements PropagatedStampInterface
    {
        public function __construct(
            public readonly string $tenantId,
        ) {
        }
    }

Add the stamp only once, to the message that starts the flow::

    use App\Message\ImportCatalog;
    use App\Message\Stamp\TenantStamp;

    $bus->dispatch(new ImportCatalog($csvPath), [
        new TenantStamp($tenant->getId()),
    ]);

While a message is handled, Messenger copies its propagated stamps to every
message dispatched by its handler, so the handler of ``ImportCatalog`` doesn't
need to know about tenants::

    // src/MessageHandler/ImportCatalogHandler.php
    namespace App\MessageHandler;

    use App\Message\ImportCatalog;
    use App\Message\ImportRow;
    use Symfony\Component\Messenger\Attribute\AsMessageHandler;

    #[AsMessageHandler]
    final class ImportCatalogHandler
    {
        // ...

        public function __invoke(ImportCatalog $message): void
        {
            foreach ($this->csvReader->read($message->csvPath) as $row) {
                // each ImportRow message gets the TenantStamp of ImportCatalog
                $this->bus->dispatch(new ImportRow($row));
            }
        }
    }

The handler of ``ImportRow`` then gets the stamp as a
:ref:`handler argument <messenger-handler-arguments>`::

    // src/MessageHandler/ImportRowHandler.php
    namespace App\MessageHandler;

    use App\Message\ImportRow;
    use App\Message\Stamp\TenantStamp;
    use Symfony\Component\Messenger\Attribute\AsMessageHandler;

    #[AsMessageHandler]
    final class ImportRowHandler
    {
        public function __invoke(ImportRow $message, TenantStamp $tenant): void
        {
            // ... add the row to the catalog of $tenant->tenantId
        }
    }

Stamps propagate according to these rules:

* Messenger copies all the stamps of each propagated class, in order, unless
  the dispatched message already has a stamp of that class. To change the
  context for one part of the flow, add a stamp of the same class when
  dispatching that message;
* Copied stamps are propagated again: the messages dispatched by the handler of
  ``ImportRow`` also get the ``TenantStamp``, even when they are dispatched to
  another bus;
* The stamps are sent to transports together with the message, so propagated
  stamps must be serializable and must not implement
  :class:`Symfony\\Component\\Messenger\\Stamp\\NonSendableStampInterface`.

.. warning::

    Anyone who can write to a transport can add any propagated stamp to the
    messages. If a propagated stamp grants rights (e.g. it holds a tenant or a
    user identifier), :ref:`sign those messages <messenger-message-signing>` or
    check the stamp again in the handlers that use it.

Messenger provides one propagated stamp,
:class:`Symfony\\Component\\Messenger\\Stamp\\CorrelationStamp`. Give it the
identifier of the request or process that starts a flow (e.g. to group the logs
of all the messages of that flow)::

    use Symfony\Component\Messenger\Stamp\CorrelationStamp;

    // $requestId is the identifier of the current HTTP request
    // (e.g. the value of the X-Request-Id header added by your load balancer)
    $bus->dispatch(new ImportCatalog($csvPath), [
        new CorrelationStamp($requestId),
    ]);

Messenger only adds this stamp by itself when you enable
:ref:`identity stamps <messenger-identity-stamps>`.

.. _messenger-identity-stamps:

Identifying Messages and Flows
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``identity_stamps`` option was introduced in Symfony 8.2.

To follow a flow of messages in your logs across transports and retries, each
message needs its own identifier, the identifier of the message that caused it
and the identifier of the flow. Enable the ``identity_stamps`` option to make
Messenger add them to all dispatched messages:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                identity_stamps: true

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'identity_stamps' => true,
                ],
            ],
        ]);

When this option is enabled, Messenger adds the following stamps, except when
the message already has a stamp of that class:

* :class:`Symfony\\Component\\Messenger\\Stamp\\MessageIdStamp` identifies the
  message. Unlike ``TransportMessageIdStamp``, which identifies one delivery of
  the message in one transport, its value doesn't change when the message is
  retried, sent to the failure transport and retried from there;
* :class:`Symfony\\Component\\Messenger\\Stamp\\CausationStamp` holds the id of
  the message whose handler dispatched this message;
* :class:`Symfony\\Component\\Messenger\\Stamp\\CorrelationStamp` identifies the
  flow. The first message of a flow gets one with its own id, and the messages
  dispatched while it's handled :ref:`inherit it <messenger-propagated-stamps>`.

If the :doc:`Uid component </components/uid>` is installed, the ids are UUIDv7
values (which are ordered by creation time). Otherwise, they are strings of 32
random hexadecimal characters. To generate ids in another format, install the
Uid component and redefine the ``messenger.message_id_generator`` service as a
closure that returns the new id:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            # use ULIDs as message ids
            messenger.message_id_generator:
                from_callable: ['Symfony\Component\Uid\Ulid', 'generate']

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Symfony\Component\Uid\Ulid;

        return App::config([
            'services' => [
                // use ULIDs as message ids
                'messenger.message_id_generator' => [
                    'from_callable' => [Ulid::class, 'generate'],
                ],
            ],
        ]);

.. _messenger-on-behalf-of-stamp:

Recording the User Who Dispatched a Message
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.3

    The ``on_behalf_of_stamp`` option, the ``OnBehalfOfStamp`` class and the
    ``HandledEnvelopeProviderInterface`` interface were introduced in Symfony 8.3.

Workers have no security token, so a handler can't know which user caused the
message that it handles. Enable the ``on_behalf_of_stamp`` option to make
Messenger record it in all dispatched messages:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                on_behalf_of_stamp: true

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'on_behalf_of_stamp' => true,
                ],
            ],
        ]);

This option requires the :doc:`Security component </security>`. When it's
enabled, Messenger adds an :class:`Symfony\\Component\\Messenger\\Stamp\\OnBehalfOfStamp`
with the user identifier of the current security token to the messages that the
application dispatches. Messages dispatched without an authenticated user (e.g.
from a console command) don't get the stamp.

To read the stamp in a handler, :ref:`add an argument typed with its class
<messenger-handler-arguments>`::

    // src/MessageHandler/GenerateReportHandler.php
    namespace App\MessageHandler;

    use App\Message\GenerateReport;
    use Symfony\Component\Messenger\Attribute\AsMessageHandler;
    use Symfony\Component\Messenger\Stamp\OnBehalfOfStamp;

    #[AsMessageHandler]
    final class GenerateReportHandler
    {
        public function __invoke(GenerateReport $message, ?OnBehalfOfStamp $onBehalfOf): void
        {
            // null when the message was not dispatched on behalf of a user
            $userIdentifier = $onBehalfOf?->getUserIdentifier();

            // ...
        }
    }

When the user is :doc:`impersonating another one </security/impersonating_user>`,
``getUserIdentifier()`` returns the identifier of the impersonated user and
``getImpersonatorIdentifier()`` returns the identifier of the impersonator.

The stamp is :ref:`propagated <messenger-propagated-stamps>`: the messages
dispatched while a message is handled inherit its stamp instead of getting the
user of the current security token. For example, when an administrator retries
a failed message from a web interface, the message and the ones dispatched by
its handlers are still attributed to the user who caused the original message.
A message that already has the stamp keeps it too.

Outside a handler (e.g. in a Doctrine listener or a log processor), inject
:class:`Symfony\\Component\\Messenger\\HandledEnvelopeProviderInterface` to get
the envelope of the message being handled::

    use Symfony\Component\Messenger\HandledEnvelopeProviderInterface;
    use Symfony\Component\Messenger\Stamp\OnBehalfOfStamp;

    class AuditLogger
    {
        public function __construct(
            private HandledEnvelopeProviderInterface $handledEnvelopeProvider,
        ) {
        }

        public function log(string $action): void
        {
            // getHandledEnvelope() returns null when no message is being handled
            $userIdentifier = $this->handledEnvelopeProvider
                ->getHandledEnvelope()
                ?->last(OnBehalfOfStamp::class)
                ?->getUserIdentifier();

            // ...
        }
    }

.. warning::

    The stamp only tells who caused the message; it doesn't authenticate that
    user in the worker and it doesn't change the result of ``isGranted()``.
    Like the rest of the message, it can be set by anyone who can write to the
    transport. Only grant access based on it when all the transports of the
    flow :ref:`sign their messages <messenger-transport-signing>`.

.. _messenger_middleware:

Middleware
~~~~~~~~~~

What happens when you dispatch a message to a message bus depends on its
collection of middleware and their order. By default, the middleware configured
for each bus looks like this:

#. ``add_default_stamps_middleware`` - adds the
   :ref:`default stamps <messenger-default-stamps>` declared by the message;

#. ``add_bus_name_stamp_middleware`` - adds a stamp to record which bus this
   message was dispatched into;

#. ``reject_redelivered_message_middleware`` - throws a
   ``RejectRedeliveredMessageException`` when AMQP redelivers a message (e.g.
   after the connection was lost before acknowledging it), so the worker
   republishes it through the :ref:`retry logic <messenger-retries-failures>`
   instead of handling it directly, to avoid infinite redelivery loops. Remove
   it with the
   :ref:`reject_redelivered_messages <reference-messenger-reject-redelivered-messages>`
   option;

   .. versionadded:: 8.2

       The ``reject_redelivered_messages`` option was introduced in Symfony 8.2.

#. ``decode_failed_message_middleware`` - when a message cannot be decoded (e.g.
   its class was removed), this middleware attempts to re-decode it using the
   transport's serializer, enabling recovery after a fix is deployed;

   .. versionadded:: 8.1

       The ``decode_failed_message_middleware`` middleware was introduced in
       Symfony 8.1.

#. ``add_identity_stamps`` - adds the
   :ref:`identity stamps <messenger-identity-stamps>` to the message. It's only
   included when the
   :ref:`identity_stamps <reference-messenger-identity-stamps>` option is
   enabled;

#. ``propagate_stamps`` - copies the
   :ref:`propagated stamps <messenger-propagated-stamps>` of the message being
   handled to the messages dispatched by its handler. If you list the middleware
   yourself, keep this one at this position (right after ``add_identity_stamps``
   when the ``identity_stamps`` option is enabled) and include it in all buses,
   so stamps are propagated from one bus to another;

   .. versionadded:: 8.2

       The ``add_identity_stamps`` and ``propagate_stamps`` middleware were
       introduced in Symfony 8.2.

#. ``dispatch_on_failure`` - dispatches the
   :ref:`failure message <messenger-dispatch-on-failure>` of a message whose
   synchronous handling fails. If you configure your middleware manually,
   register it before ``dispatch_after_current_bus`` and
   ``doctrine_transaction``;

   .. versionadded:: 8.2

       The ``dispatch_on_failure`` middleware was introduced in Symfony 8.2.

#. ``dispatch_after_current_bus`` - see :ref:`messenger-transactional-messages`;

#. ``failed_message_processing_middleware`` - processes messages that are being
   retried via the :ref:`failure transport <messenger-failure-transport>` to make
   them properly function as if they were being received from their original transport;

#. ``deduplicate_middleware`` - skips a message when another message with the
   same :ref:`deduplication key <messenger-deduplication>` is already queued or
   being processed (added only when the :doc:`Lock component </lock>` is enabled);

#. Your own collection of middleware_;

#. ``send_message`` - if routing is configured for the transport, this sends
   messages to that transport and stops the middleware chain;

#. ``chain`` - dispatches the next message of a :ref:`chain <messenger-chain>`
   once the current one is handled. If you configure your middleware manually,
   register it between ``send_message`` and ``handle_message``;

   .. versionadded:: 8.2

       The ``chain`` middleware was introduced in Symfony 8.2.

#. ``handle_message`` - calls the message handler(s) for the given message.

.. note::

    These middleware names are actually shortcut names. The real service ids
    are prefixed with ``messenger.middleware.`` (e.g. ``messenger.middleware.handle_message``).

The middleware are executed when the message is dispatched but *also* again when
a message is received via the worker (for messages that were sent to a transport
to be handled asynchronously). Keep this in mind if you create your own middleware.

You can add your own middleware to this list, or completely disable the default
middleware and *only* include your own.

If a middleware service is abstract, you can configure its constructor's arguments
and a different instance will be created per bus.

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                buses:
                    messenger.bus.default:
                        # disable the default middleware
                        default_middleware: false

                        middleware:
                            # use and configure parts of the default middleware you want
                            - 'add_bus_name_stamp_middleware': ['messenger.bus.default']

                            # add your own services that implement Symfony\Component\Messenger\Middleware\MiddlewareInterface
                            - 'App\Middleware\MyMiddleware'
                            - 'App\Middleware\AnotherMiddleware'

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'buses' => [
                        'messenger.bus.default' => [
                            'default_middleware' => false,
                            'middleware' => [
                                // use and configure parts of the default middleware you want
                                'add_bus_name_stamp_middleware' => ['messenger.bus.default'],

                                // add your own services that implement Symfony\Component\Messenger\Middleware\MiddlewareInterface
                                'App\Middleware\MyMiddleware',
                                'App\Middleware\AnotherMiddleware',
                            ],
                        ],
                    ],
                ],
            ],
        ]);

.. tip::

    If you have installed the MakerBundle, you can use the ``make:messenger-middleware``
    command to generate your own messenger middleware.

Middleware must implement the
:class:`Symfony\\Component\\Messenger\\Middleware\\MiddlewareInterface`. Instead
of working directly with the messages, middleware receive the envelope.
Therefore, they can inspect the envelope content and its stamps, or add any::

    use App\Message\Stamp\AnotherStamp;
    use Symfony\Component\Messenger\Envelope;
    use Symfony\Component\Messenger\Middleware\MiddlewareInterface;
    use Symfony\Component\Messenger\Middleware\StackInterface;
    use Symfony\Component\Messenger\Stamp\ReceivedStamp;

    class MyOwnMiddleware implements MiddlewareInterface
    {
        public function handle(Envelope $envelope, StackInterface $stack): Envelope
        {
            if (null !== $envelope->last(ReceivedStamp::class)) {
                // Message has just been received...

                // You could for example add another stamp.
                $envelope = $envelope->with(new AnotherStamp(/* ... */));
            } else {
                // Message was just originally dispatched
            }

            return $stack->next()->handle($envelope, $stack);
        }
    }

The above example will forward the message to the next middleware with an
additional stamp *if* the message has just been received (i.e. has at least one
``ReceivedStamp`` stamp). You can create your own stamps by implementing
:class:`Symfony\\Component\\Messenger\\Stamp\\StampInterface`.

.. _messenger-middleware-attribute:

Adding Middleware without Editing the Bus Configuration
.......................................................

.. versionadded:: 8.2

    The ``#[AsMessageMiddleware]`` attribute and the ``messenger.middleware``
    tag were introduced in Symfony 8.2.

Instead of listing a middleware in the configuration of a bus, you can add the
``#[AsMessageMiddleware]`` attribute to the middleware class to register it in
the bus and define its position relative to the other middleware of that bus.
This is useful for middleware provided by bundles, which can't edit the bus
configuration of the application::

    // src/Middleware/AuditMiddleware.php
    namespace App\Middleware;

    use Symfony\Component\Messenger\Attribute\AsMessageMiddleware;
    use Symfony\Component\Messenger\Envelope;
    use Symfony\Component\Messenger\Middleware\MiddlewareInterface;
    use Symfony\Component\Messenger\Middleware\StackInterface;

    // runs before 'doctrine_transaction', so the audit log entry is kept
    // even when the database transaction is rolled back
    #[AsMessageMiddleware(bus: 'command.bus', before: 'doctrine_transaction')]
    class AuditMiddleware implements MiddlewareInterface
    {
        public function handle(Envelope $envelope, StackInterface $stack): Envelope
        {
            // ...

            return $stack->next()->handle($envelope, $stack);
        }
    }

The ``bus`` argument is required. Use ``'*'`` to add the middleware to all
buses, and repeat the attribute to add it to several buses with different
positions. If the configuration of a bus already lists the middleware, it keeps
the position defined there. For a given bus, an attribute that names that bus
takes precedence over an attribute that uses ``'*'``.

Without ``before`` or ``after``, the middleware runs after the middleware listed
in the configuration of the bus and right before the default ``send_message``
and ``handle_message`` middleware. Both options accept one or several middleware
names as used in the configuration (e.g. ``validation``), service IDs or class
names. Symfony ignores the names that don't match any middleware of the bus, so
you can refer to middleware that comes from optional packages.

If you don't use :ref:`autoconfiguration <services-autoconfigure>`, add the
``messenger.middleware`` tag to the service with the same options:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\Middleware\AuditMiddleware:
                tags:
                    - name: messenger.middleware
                      bus: command.bus
                      before: doctrine_transaction

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Middleware\AuditMiddleware;

        return App::config([
            'services' => [
                AuditMiddleware::class => [
                    'tags' => [
                        ['messenger.middleware' => [
                            'bus' => 'command.bus',
                            'before' => 'doctrine_transaction',
                        ]],
                    ],
                ],
            ],
        ]);

.. _messenger-deduplication:

Message Deduplication
~~~~~~~~~~~~~~~~~~~~~

Symfony provides a middleware to prevent the same message from being
dispatched or processed multiple times using :doc:`locks </lock>`.

This behavior is enabled by adding a
:class:`Symfony\\Component\\Messenger\\Stamp\\DeduplicateStamp`
to the message envelope. The middleware uses the stamp ``key`` to determine
whether a message should be skipped::

    use Symfony\Component\Messenger\Stamp\DeduplicateStamp;

    $message = new MyMessage($projectId);

    // prevent processing multiple messages for the same project at the same time
    $deduplicationKey = 'my_message.project.'.$projectId;

    $bus->dispatch($message, [
        new DeduplicateStamp($deduplicationKey),
    ]);

    // use the second argument to define the TTL of the lock (300 seconds by default)
    new DeduplicateStamp($deduplicationKey, 3600),

The deduplication key is a **business-level choice**: it encodes what "same message"
means for your application. It does not need to be globally unique, but it should
identify when two messages should be considered duplicates (for example, using a
project ID, an order ID, or a combination of relevant fields).

By default, deduplication applies while the message is in the queue and while
it is being processed. The lock is released when processing succeeds. If you want
deduplication only while the message is queued, set the third argument to ``true``::

    new DeduplicateStamp($deduplicationKey, 300, true)

In this mode, the lock is released as soon as the worker receives the message,
so another message with the same key can be processed concurrently.

When a handler throws and the message is going to be retried, the lock is kept
so that retries are deduplicated against new dispatches sharing the same key.
Once the retry flow gives up, the lock is released, including when the
message is moved to a :ref:`failure transport <messenger-failure-transport>`.

.. versionadded:: 8.1

    Releasing the deduplication lock on definitive failure was introduced in
    Symfony 8.1.

.. note::

    This middleware is automatically enabled when the :doc:`Lock component </lock>`
    is installed.

By default, the middleware creates its locks with the ``lock.factory`` service,
which uses the store of the default lock of your application. If that store
isn't suitable for deduplication (e.g. it's local to each server but your
workers run on several servers), define a :ref:`named lock <lock-named-locks>`
and use the ``deduplication.lock_factory`` option to pass its lock factory:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            lock:
                deduplication: 'redis://redis.example.com'

            messenger:
                deduplication:
                    # the factory of a named lock is called "lock.<lock name>.factory"
                    lock_factory: 'lock.deduplication.factory'

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'lock' => [
                    'deduplication' => 'redis://redis.example.com',
                ],
                'messenger' => [
                    'deduplication' => [
                        // the factory of a named lock is called "lock.<lock name>.factory"
                        'lock_factory' => 'lock.deduplication.factory',
                    ],
                ],
            ],
        ]);

.. versionadded:: 8.2

    The ``deduplication.lock_factory`` option was introduced in Symfony 8.2.

.. _middleware-doctrine:

Middleware for Doctrine
~~~~~~~~~~~~~~~~~~~~~~~

If you use Doctrine in your app, a number of optional middleware exist that you
may want to use:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                buses:
                    command_bus:
                        middleware:
                            # each time a message is handled, the Doctrine connection
                            # is "pinged" and reconnected if it's closed. Useful
                            # if your workers run for a long time and the database
                            # connection is sometimes lost
                            - doctrine_ping_connection

                            # After handling, the Doctrine connection is closed,
                            # which can free up database connections in a worker,
                            # instead of keeping them open forever
                            - doctrine_close_connection

                            # logs an error when a Doctrine transaction was opened but not closed
                            - doctrine_open_transaction_logger

                            # wraps all handlers in a single Doctrine transaction
                            # handlers do not need to call flush() and an error
                            # in any handler will cause a rollback
                            - doctrine_transaction

                            # or pass a different entity manager to any
                            #- doctrine_transaction: ['custom']

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'buses' => [
                        'command_bus' => [
                            'middleware' => [
                                // each time a message is handled, the Doctrine connection
                                // is "pinged" and reconnected if it's closed. Useful
                                // if your workers run for a long time and the database
                                // connection is sometimes lost
                                'doctrine_ping_connection',

                                // After handling, the Doctrine connection is closed,
                                // which can free up database connections in a worker,
                                // instead of keeping them open forever
                                'doctrine_close_connection',

                                // logs an error when a Doctrine transaction was opened but not closed
                                'doctrine_open_transaction_logger',

                                // wraps all handlers in a single Doctrine transaction
                                // handlers do not need to call flush() and an error
                                // in any handler will cause a rollback
                                'doctrine_transaction',

                                // or pass a different entity manager to any
                                // 'doctrine_transaction' => ['custom'],
                            ],
                        ],
                    ],
                ],
            ],
        ]);

.. _messenger-doctrine-dbal-middleware:

Middleware for DBAL Connections
...............................

The middleware above work with the entity managers of Doctrine ORM. The
following middleware work with DBAL connections instead, so you can also use
them in applications that don't use the ORM:

* :class:`Symfony\\Bridge\\Doctrine\\Messenger\\DoctrineDbalPingConnectionMiddleware`
  pings the open connections before a worker handles a message and reconnects
  the ones that were lost. Unlike ``doctrine_ping_connection``, it doesn't reset
  closed entity managers, because workers already reset them between messages;
* :class:`Symfony\\Bridge\\Doctrine\\Messenger\\DoctrineDbalCloseConnectionMiddleware`
  closes the connections after a worker handles a message. Unlike
  ``doctrine_close_connection``, which only closes the connection of one entity
  manager, it closes all DBAL connections by default;
* :class:`Symfony\\Bridge\\Doctrine\\Messenger\\DoctrineDbalOpenTransactionLoggerMiddleware`
  logs an error when a handler opens a transaction and doesn't close it. Unlike
  ``doctrine_open_transaction_logger``, which only checks the connection of one
  entity manager, it checks all DBAL connections by default;
* :class:`Symfony\\Bridge\\Doctrine\\Messenger\\DoctrineDbalTransactionMiddleware`
  wraps all handlers in a single DBAL transaction. Unlike
  ``doctrine_transaction``, it doesn't flush any entity manager before
  committing, so handlers that use the ORM must call ``flush()`` themselves.

These middleware don't have a configuration shortcut. Register them as services
and then add their service IDs to the ``middleware`` option of your bus:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            Symfony\Bridge\Doctrine\Messenger\DoctrineDbalPingConnectionMiddleware:
                arguments:
                    - '@doctrine'
                    # the name of a connection or a list of names; if omitted,
                    # all DBAL connections are pinged
                    #- ['default', 'legacy']

            Symfony\Bridge\Doctrine\Messenger\DoctrineDbalCloseConnectionMiddleware:
                arguments:
                    - '@doctrine'
                    # the name of a connection or a list of names; if omitted,
                    # all DBAL connections are closed
                    #- ['default', 'legacy']

            Symfony\Bridge\Doctrine\Messenger\DoctrineDbalOpenTransactionLoggerMiddleware:
                arguments:
                    - '@doctrine'
                    - '@logger'
                    # the name of a connection or a list of names; if omitted,
                    # all DBAL connections are checked
                    #- ['default', 'legacy']

            Symfony\Bridge\Doctrine\Messenger\DoctrineDbalTransactionMiddleware:
                arguments:
                    - '@doctrine'
                    # the name of a single connection, because a transaction
                    # can't span several connections; if omitted, the default
                    # connection is used
                    #- 'legacy'

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Symfony\Bridge\Doctrine\Messenger\DoctrineDbalCloseConnectionMiddleware;
        use Symfony\Bridge\Doctrine\Messenger\DoctrineDbalOpenTransactionLoggerMiddleware;
        use Symfony\Bridge\Doctrine\Messenger\DoctrineDbalPingConnectionMiddleware;
        use Symfony\Bridge\Doctrine\Messenger\DoctrineDbalTransactionMiddleware;

        return App::config([
            'services' => [
                DoctrineDbalPingConnectionMiddleware::class => [
                    'arguments' => [
                        service('doctrine'),
                        // the name of a connection or a list of names; if omitted,
                        // all DBAL connections are pinged
                        // ['default', 'legacy'],
                    ],
                ],
                DoctrineDbalCloseConnectionMiddleware::class => [
                    'arguments' => [
                        service('doctrine'),
                        // the name of a connection or a list of names; if omitted,
                        // all DBAL connections are closed
                        // ['default', 'legacy'],
                    ],
                ],
                DoctrineDbalOpenTransactionLoggerMiddleware::class => [
                    'arguments' => [
                        service('doctrine'),
                        service('logger'),
                        // the name of a connection or a list of names; if omitted,
                        // all DBAL connections are checked
                        // ['default', 'legacy'],
                    ],
                ],
                DoctrineDbalTransactionMiddleware::class => [
                    'arguments' => [
                        service('doctrine'),
                        // the name of a single connection, because a transaction
                        // can't span several connections; if omitted, the default
                        // connection is used
                        // 'legacy',
                    ],
                ],
            ],
        ]);

.. versionadded:: 8.2

    ``DoctrineDbalPingConnectionMiddleware``,
    ``DoctrineDbalCloseConnectionMiddleware``,
    ``DoctrineDbalOpenTransactionLoggerMiddleware`` and
    ``DoctrineDbalTransactionMiddleware`` were introduced in Symfony 8.2.

.. deprecated:: 8.2

    ``DoctrinePingConnectionMiddleware``,
    ``DoctrineCloseConnectionMiddleware`` and
    ``DoctrineOpenTransactionLoggerMiddleware``, used by the
    ``doctrine_ping_connection``, ``doctrine_close_connection`` and
    ``doctrine_open_transaction_logger`` shortcuts, were deprecated in
    Symfony 8.2.

Other Middlewares
~~~~~~~~~~~~~~~~~

Add the ``router_context`` middleware if you need to generate absolute URLs in
the consumer (e.g. render a template with links). This middleware stores the
original request context (e.g. the host, the HTTP port, etc.) which is needed
when building absolute URLs. It also stores the request context parameters
(e.g. ``_locale``), so the URLs generated in the consumer use the same locale
as the request that dispatched the message.

.. versionadded:: 8.2

    Storing the request context parameters in the ``router_context`` middleware
    was introduced in Symfony 8.2.

Add the ``validation`` middleware if you need to validate the message
object using the :doc:`Validator component </validation>` before handling it.
If validation fails, a ``ValidationFailedException`` will be thrown. The
:class:`Symfony\\Component\\Messenger\\Stamp\\ValidationStamp` can be used
to configure the validation groups.

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                buses:
                    command_bus:
                        middleware:
                            - router_context
                            - validation

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'buses' => [
                        'command_bus' => [
                            'middleware' => [
                                'router_context',
                                'validation',
                            ],
                        ],
                    ],
                ],
            ],
        ]);

Logging Middleware
~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``logging`` middleware was introduced in Symfony 8.2.

Add the ``logging`` middleware to log how long each message took to process and
how much memory it used. It's not enabled by default, so add it to each bus that
you want to monitor:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                buses:
                    command_bus:
                        middleware:
                            - logging

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    'buses' => [
                        'command_bus' => [
                            'middleware' => [
                                'logging',
                            ],
                        ],
                    ],
                ],
            ],
        ]);

This middleware measures everything that runs after it in the stack, including
sending or handling the message, so put it before any other middleware whose cost
you want to include. It logs the following messages in the ``messenger`` channel:

=========  ===========================================  ===============================
Level      Message                                      Logged when
=========  ===========================================  ===============================
``info``   ``"{class}" message successfully handled.``  The message was handled
``info``   ``"{class}" message sent to transport.``     The message was sent to a
                                                        transport instead of handled
``error``  ``Unable to handle "{class}" message.``      A middleware or handler threw
                                                        an exception
=========  ===========================================  ===============================

All messages include the ``class``, ``duration_ms`` and ``memory_usage`` context
keys. Error messages also include the ``exception`` key.

Messages handled asynchronously are logged at least twice: once when they are
dispatched (the duration is the time needed to send them to the transport) and
once in the worker (the duration is the time needed to handle them). Each
:ref:`retry <messenger-retries-failures>` adds another log entry. Keep this in
mind when building dashboards from these logs, so you don't count messages twice
or mistake the sending time for the handling time.

.. note::

    ``duration_ms`` is rounded to whole milliseconds, so very fast handlers
    report ``0``. ``memory_usage`` is the difference in bytes between two calls
    to :phpfunction:`memory_get_usage`, so it can be negative when a handler
    frees more memory than it allocates.

Messenger Events
~~~~~~~~~~~~~~~~

In addition to middleware, Messenger also dispatches several events. You can
:doc:`create an event listener </event_dispatcher>` to hook into various parts
of the process. For each, the event class is the event name:

* :class:`Symfony\\Component\\Messenger\\Event\\SendMessageToTransportsEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\MessageSentToTransportsEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\HandlerFailureEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\HandlerStartingEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\HandlerSuccessEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\SyncMessageFailedEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\SyncMessageRetryingEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\WorkerMessageFailedEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\WorkerMessageHandledEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\WorkerMessageReceivedEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\WorkerMessageRetriedEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\WorkerRateLimitedEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\WorkerRunningEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\WorkerStartedEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\WorkerStoppedEvent`
* :class:`Symfony\\Component\\Messenger\\Event\\WorkerTransportCoolingDownEvent`

.. note::

    The ``MessageSentToTransportsEvent`` event is dispatched **only** after a
    message was sent to at least one transport. If the message was sent to
    multiple transports, the event is dispatched only once.

Per-Handler Events
..................

.. versionadded:: 8.2

    The ``HandlerStartingEvent``, ``HandlerSuccessEvent`` and
    ``HandlerFailureEvent`` events were introduced in Symfony 8.2.

The ``WorkerMessage*`` events are dispatched once per message, only for
messages consumed by a worker, and they report the outcome of all the handlers
of the message as a single result. If you need to know what happened in each
handler, listen to the following events instead. They are dispatched once per
handler call, both for messages consumed by a worker and for messages handled
synchronously:

* :class:`Symfony\\Component\\Messenger\\Event\\HandlerStartingEvent`, right
  before calling the handler;
* :class:`Symfony\\Component\\Messenger\\Event\\HandlerSuccessEvent`, after the
  handler succeeds;
* :class:`Symfony\\Component\\Messenger\\Event\\HandlerFailureEvent`, after the
  handler fails.

All of them define an ``envelope`` property with the message being handled and
a ``handlerDescriptor`` property with the
:class:`Symfony\\Component\\Messenger\\Handler\\HandlerDescriptor` of the
handler. This way, you don't have to inspect the ``HandledStamp`` stamps or
unwrap the ``HandlerFailedException`` to know which handler ran::

    // src/EventListener/HandlerAuditListener.php
    namespace App\EventListener;

    use Psr\Log\LoggerInterface;
    use Symfony\Component\EventDispatcher\Attribute\AsEventListener;
    use Symfony\Component\Messenger\Event\HandlerFailureEvent;
    use Symfony\Component\Messenger\Event\HandlerSuccessEvent;

    class HandlerAuditListener
    {
        public function __construct(
            private LoggerInterface $logger,
        ) {
        }

        #[AsEventListener]
        public function onHandlerSuccess(HandlerSuccessEvent $event): void
        {
            $this->logger->info('Handler {handler} handled {message}', [
                'handler' => $event->handlerDescriptor->getName(),
                'message' => $event->envelope->getMessage()::class,
            ]);
        }

        #[AsEventListener]
        public function onHandlerFailure(HandlerFailureEvent $event): void
        {
            // the "exception" property holds the exception thrown by the handler
            $this->logger->error('Handler {handler} failed: {error}', [
                'handler' => $event->handlerDescriptor->getName(),
                'error' => $event->exception->getMessage(),
            ]);
        }
    }

Each handler call dispatches at most one of ``HandlerSuccessEvent`` or
``HandlerFailureEvent``. When a worker consumes messages with a
:ref:`batch handler <messenger-handler-batch>`, the result isn't known when
the message is added to the batch. In that case, ``HandlerStartingEvent`` is
dispatched when the handler is called, but the success or failure event is
dispatched later, when the batch is flushed and the
:class:`Symfony\\Component\\Messenger\\Handler\\Acknowledger` receives the
result or the error. If the worker process ends abruptly before flushing the
batch, no success or failure event is dispatched for its pending messages.

.. _messenger-handler-arguments:

Additional Handler Arguments
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To read the stamps of the message being handled, add handler arguments typed
with a stamp class after the message argument. For example, to send an invoice
without its PDF attachment after two failed attempts::

    // src/MessageHandler/SendInvoiceHandler.php
    namespace App\MessageHandler;

    use App\Message\SendInvoice;
    use Symfony\Component\Messenger\Attribute\AsMessageHandler;
    use Symfony\Component\Messenger\Stamp\RedeliveryStamp;

    #[AsMessageHandler]
    final class SendInvoiceHandler
    {
        public function __invoke(
            SendInvoice $message,
            // null on the first attempt, when the message carries no such stamp
            ?RedeliveryStamp $redelivery = null,
        ): void {
            if ($redelivery?->getRetryCount() >= 2) {
                // ... send the invoice without the PDF attachment
            }
        }
    }

Each of these arguments receives the last stamp of that exact class, as returned
by ``$envelope->last()``, so arguments typed with an interface or a parent class
never receive a stamp. When the envelope has no stamp of that class, the
argument keeps its default value if it has one or gets ``null`` if it's
nullable. Otherwise, handling the message fails.

Type an argument with :class:`Symfony\\Component\\Messenger\\Envelope` to get
the whole envelope (e.g. to read all the stamps of some class).

.. versionadded:: 8.2

    Stamp and envelope arguments in handlers were introduced in Symfony 8.2.

To pass other data to the handler, use the
:class:`Symfony\\Component\\Messenger\\Stamp\\HandlerArgumentsStamp`.
Add this stamp to the envelope in a middleware and fill it with any additional
data you want to have available in the handler::

    // src/Messenger/AdditionalArgumentMiddleware.php
    namespace App\Messenger;

    use Symfony\Component\Messenger\Envelope;
    use Symfony\Component\Messenger\Middleware\MiddlewareInterface;
    use Symfony\Component\Messenger\Middleware\StackInterface;
    use Symfony\Component\Messenger\Stamp\HandlerArgumentsStamp;

    final class AdditionalArgumentMiddleware implements MiddlewareInterface
    {
        public function handle(Envelope $envelope, StackInterface $stack): Envelope
        {
            $envelope = $envelope->with(new HandlerArgumentsStamp([
                $this->resolveAdditionalArgument($envelope->getMessage()),
            ]));

            return $stack->next()->handle($envelope, $stack);
        }

        private function resolveAdditionalArgument(object $message): mixed
        {
            // ...
        }
    }

Then your handler will look like this::

    // src/MessageHandler/SmsNotificationHandler.php
    namespace App\MessageHandler;

    use App\Message\SmsNotification;

    final class SmsNotificationHandler
    {
        public function __invoke(SmsNotification $message, mixed $additionalArgument)
        {
            // ...
        }
    }

When a handler also has stamp or envelope arguments, declare them after the
arguments passed by ``HandlerArgumentsStamp`` (and after the ``Acknowledger``
argument of :ref:`batch handlers <messenger-handler-batch>`).

Message Serializer For Custom Data Formats
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you receive messages from other applications, it's possible that they are not
exactly in the format you need. Not all applications will return a JSON message
with ``body`` and ``headers`` fields. In those cases, you'll need to create a
new message serializer implementing the
:class:`Symfony\\Component\\Messenger\\Transport\\Serialization\\SerializerInterface`.

For example, if another application sends JSON messages with ``data`` and ``token``
fields, first create a message class to hold those values::

    // src/Message/MessageWithToken.php
    namespace App\Message;

    final class MessageWithToken
    {
        public function __construct(
            public readonly array $data,
            public readonly string $token,
        ) {
        }
    }

Then, create a serializer that decodes the received contents, validates them and
wraps the message in an envelope::

    // src/Messenger/Serializer/MessageWithTokenDecoder.php
    namespace App\Messenger\Serializer;

    use App\Message\MessageWithToken;
    use Symfony\Component\Messenger\Envelope;
    use Symfony\Component\Messenger\Exception\MessageDecodingFailedException;
    use Symfony\Component\Messenger\Transport\Serialization\SerializerInterface;

    class MessageWithTokenDecoder implements SerializerInterface
    {
        public function decode(array $encodedEnvelope): Envelope
        {
            // most transports pass the raw message contents in the 'body' key
            $payload = json_decode($encodedEnvelope['body'] ?? '', true);
            $data = $payload['data'] ?? null;
            $token = $payload['token'] ?? null;

            if (!\is_array($data) || !\is_string($token)) {
                // return (don't throw) a decoding failure that keeps the received
                // payload, so the message can be retried and decoded again later
                return MessageDecodingFailedException::wrap($encodedEnvelope, 'Invalid message body.');
            }

            return new Envelope(new MessageWithToken($data, $token));
        }

        public function encode(Envelope $envelope): array
        {
            $message = $envelope->getMessage();
            // a message that failed to decode is sent again as it was received
            // (when it's retried or sent to the failure transport)
            if ($message instanceof MessageDecodingFailedException && $message->encodedEnvelope) {
                return $message->encodedEnvelope;
            }

            // this decoder does not encode messages, but you can implement it by returning
            // an array with serialized stamps if you need to send messages in a custom format
            throw new \LogicException('This serializer is only used for decoding messages.');
        }
    }

When the payload can't be decoded, return the envelope created by
:method:`Symfony\\Component\\Messenger\\Exception\\MessageDecodingFailedException::wrap`
instead of throwing the exception. That envelope keeps the received payload, so
Messenger can :ref:`retry it and decode it again <messenger-decode-failures>`
once the cause is fixed. Your ``encode()`` method must send that payload again
as it was received, like the example above does.

If you decoded some stamps before the failure (for example, the retry counter
stored in a ``RedeliveryStamp``), add them to the returned envelope with its
``with()`` method. If you throw a ``MessageDecodingFailedException`` instead,
the transport wraps it the same way but can only add its own stamps. Without the
stamps carried by the message, the retry counter restarts every time the message
is received, so an undecodable message is retried indefinitely instead of
reaching the failure transport.

.. versionadded:: 8.1

    The ``MessageDecodingFailedException::wrap()`` method was introduced in
    Symfony 8.1.

Stamps implementing
:class:`Symfony\\Component\\Messenger\\Stamp\\NonSendableStampInterface` are
never sent to transports: the application adds them while it processes the
message, like the ``ReceivedStamp`` added by the worker. Your decoder should not
create such stamps from the data it receives.

The next step is to tell Symfony to use this serializer in one or more of your
transports:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    my_transport:
                        dsn: '%env(MY_TRANSPORT_DSN)%'
                        serializer: 'App\Messenger\Serializer\MessageWithTokenDecoder'

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Messenger\Serializer\MessageWithTokenDecoder;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'my_transport' => [
                            'dsn' => env('MY_TRANSPORT_DSN'),
                            'serializer' => MessageWithTokenDecoder::class,
                        ],
                    ],
                ],
            ],
        ]);

Besides ``body`` and ``headers``, the array passed to ``decode()`` can include
an ``extra`` key with metadata added by the transport that received the
message. The AMQP transport adds the routing key of the message, which you can
use to decide which class to decode the body into::

    class MessageWithTokenDecoder implements SerializerInterface
    {
        public function decode(array $encodedEnvelope): Envelope
        {
            // 'extra' is optional: e.g. it's missing when a message is retried
            // from a failure transport that doesn't use AMQP
            $routingKey = $encodedEnvelope['extra']['routing_key'] ?? null;

            // ...
        }

        // ...
    }

Unlike ``body`` and ``headers``, ``encode()`` doesn't create the ``extra``
contents, so they are lost when the message is sent to another transport. Your
serializer must be able to decode messages without them.

.. warning::

    If your serializer implements
    :class:`Symfony\\Component\\Messenger\\Transport\\Serialization\\MessageTypeAwareSerializerInterface`,
    don't use ``extra`` to determine the message type. The
    :ref:`message signature <messenger-message-signing>` doesn't cover
    ``extra``, so a type taken from it can't be trusted.

    .. deprecated:: 8.2

        The ``MessageTypeAwareSerializerInterface`` was deprecated in Symfony 8.2.

.. versionadded:: 8.2

    The ``extra`` key was introduced in Symfony 8.2.

.. _messenger-multiple-buses:

Multiple Buses, Command & Event Buses
-------------------------------------

Messenger gives you a single message bus service by default. But, you can configure
as many as you want, creating "command", "query" or "event" buses and controlling
their middleware.

A common architecture when building applications is to separate commands from
queries. Commands are actions that do something and queries fetch data. This
is called CQRS (Command Query Responsibility Segregation). See Martin Fowler's
`article about CQRS`_ to learn more. This architecture could be used together
with the Messenger component by defining multiple buses.

A **command bus** is a little different from a **query bus**. For example, command
buses usually don't provide any results and query buses are rarely asynchronous.
You can configure these buses and their rules by using middleware.

It might also be a good idea to separate actions from reactions by introducing
an **event bus**. The event bus could have zero or more subscribers.

.. tip::

    A single bus is a **good default**. Add another bus only when you need a
    different middleware stack, not because an architecture pattern suggests it.
    For example, you might add ``doctrine_transaction`` middleware to a command
    bus but not to a query bus, since read operations do not need the overhead
    of a transaction.

    If you cannot identify a concrete behavioral difference between the buses,
    you likely do not need more than one yet.

.. configuration-block::

    .. code-block:: yaml

        framework:
            messenger:
                # The bus that is going to be injected when injecting MessageBusInterface
                default_bus: command.bus
                buses:
                    command.bus:
                        middleware:
                            - validation
                            - doctrine_transaction
                    query.bus:
                        middleware:
                            - validation
                    event.bus:
                        default_middleware:
                            enabled: true
                            # set "allow_no_handlers" to true (default is false) to allow having
                            # no handler configured for this bus without throwing an exception
                            allow_no_handlers: false
                            # set "allow_no_senders" to false (default is true) to throw an exception
                            # if no sender is configured for this bus
                            allow_no_senders: true
                        middleware:
                            - validation

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'messenger' => [
                    // The bus that is going to be injected when injecting MessageBusInterface
                    'default_bus' => 'command.bus',
                    'buses' => [
                        'command.bus' => [
                            'middleware' => [
                                'validation',
                                'doctrine_transaction',
                            ],
                        ],
                        'query.bus' => [
                            'middleware' => [
                                'validation',
                            ],
                        ],
                        'event.bus' => [
                            'default_middleware' => [
                                'enabled' => true,
                                // set "allow_no_handlers" to true (default is false) to allow having
                                // no handler configured for this bus without throwing an exception
                                'allow_no_handlers' => false,
                                // set "allow_no_senders" to true (default is false) to allow having
                                // no sender configured for this bus without throwing an exception
                                'allow_no_senders' => true,
                            ],
                            'middleware' => [
                                'validation',
                            ],
                        ],
                    ],
                ],
            ],
        ]);

This will create three new services:

* ``command.bus``: autowireable with the :class:`Symfony\\Component\\Messenger\\MessageBusInterface`
  type-hint (because this is the ``default_bus``);

* ``query.bus``: autowireable with ``MessageBusInterface $queryBus``;

* ``event.bus``: autowireable with ``MessageBusInterface $eventBus``.

Restrict Handlers per Bus
~~~~~~~~~~~~~~~~~~~~~~~~~

By default, each handler will be available to handle messages on *all*
of your buses. When your messages define which bus they belong to (e.g. by
implementing a ``CommandInterface`` or a ``QueryInterface``), list those classes
or interfaces in the ``messages`` option of each bus:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                buses:
                    command.bus:
                        # a class or interface name, or a list of them
                        messages: App\Message\CommandInterface
                    query.bus:
                        messages: App\Message\QueryInterface

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\Message\CommandInterface;
        use App\Message\QueryInterface;

        return App::config([
            'framework' => [
                'messenger' => [
                    'buses' => [
                        'command.bus' => [
                            // a class or interface name, or a list of them
                            'messages' => CommandInterface::class,
                        ],
                        'query.bus' => [
                            'messages' => QueryInterface::class,
                        ],
                    ],
                ],
            ],
        ]);

Now, dispatching any other message on these buses throws an exception, so you
don't need to restrict each handler to its bus. This check only applies to the
messages dispatched by your application; the bus doesn't check the messages
received from a transport.

Mailer, Notifier and Webhook dispatch their messages on the default bus (the
one set in the ``default_bus`` option). If you restrict that bus, add those
messages to its ``messages`` option too, or dispatch them on another bus with
the ``framework.mailer.message_bus``, ``framework.notifier.message_bus`` and
``framework.webhook.message_bus`` options.

If you don't configure any bus, Symfony creates one called
``messenger.bus.default``. To restrict it, define a bus with that same name
under the ``buses`` option.

.. versionadded:: 8.2

    The ``messages`` option was introduced in Symfony 8.2.

If your messages don't share a common class or interface, restrict each handler
to a specific bus with the ``messenger.message_handler`` tag:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            App\MessageHandler\SomeCommandHandler:
                tags: [{ name: messenger.message_handler, bus: command.bus }]

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\MessageHandler\SomeCommandHandler;

        return App::config([
            'services' => [
                SomeCommandHandler::class => [
                    'tags' => [
                        ['messenger.message_handler' => ['bus' => 'command.bus']],
                    ],
                ],
            ],
        ]);

This way, the ``App\MessageHandler\SomeCommandHandler`` handler will only be
known by the ``command.bus`` bus.

You can also automatically add this tag to a number of classes by using
the :ref:`_instanceof service configuration <di-instanceof>`. Using this,
you can determine the message bus based on an implemented interface:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            # ...

            _instanceof:
                # all services implementing the CommandHandlerInterface
                # will be registered on the command.bus bus
                App\MessageHandler\CommandHandlerInterface:
                    tags:
                        - { name: messenger.message_handler, bus: command.bus }

                # while those implementing QueryHandlerInterface will be
                # registered on the query.bus bus
                App\MessageHandler\QueryHandlerInterface:
                    tags:
                        - { name: messenger.message_handler, bus: query.bus }

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use App\MessageHandler\CommandHandlerInterface;
        use App\MessageHandler\QueryHandlerInterface;

        return App::config([
            'services' => [
                '_instanceof' => [
                    // all services implementing the CommandHandlerInterface
                    // will be registered on the command.bus bus
                    CommandHandlerInterface::class => [
                        'tags' => [
                            ['messenger.message_handler' => ['bus' => 'command.bus']],
                        ],
                    ],
                    // while those implementing QueryHandlerInterface will be
                    // registered on the query.bus bus
                    QueryHandlerInterface::class => [
                        'tags' => [
                            ['messenger.message_handler' => ['bus' => 'query.bus']],
                        ],
                    ],
                ],
            ],
        ]);

Debugging the Buses
~~~~~~~~~~~~~~~~~~~

The ``debug:messenger`` command lists available messages & handlers per bus,
along with the transports each message is routed to. You can also restrict
the list to a specific bus by providing its name as an argument.

.. versionadded:: 8.2

    The routing information in the ``debug:messenger`` command was introduced
    in Symfony 8.2.

.. code-block:: terminal

    $ php bin/console debug:messenger

      Messenger
      =========

      command.bus
      -----------

       The following messages can be dispatched:

       ---------------------------------------------------------------------------------------
         App\Message\DummyCommand
             handled by App\MessageHandler\DummyCommandHandler
             routed to async
         App\Message\MultipleBusesMessage
             handled by App\MessageHandler\MultipleBusesMessageHandler
       ---------------------------------------------------------------------------------------

      query.bus
      ---------

       The following messages can be dispatched:

       ---------------------------------------------------------------------------------------
         App\Message\DummyQuery
             handled by App\MessageHandler\DummyQueryHandler
             routed to audit
         App\Message\MultipleBusesMessage
             handled by App\MessageHandler\MultipleBusesMessageHandler
       ---------------------------------------------------------------------------------------

      Transports
      ----------

       [INFO] TransportNamesStamp can override this routing at dispatch time.

      async
          App\Message\DummyCommand
          App\Message\Sub\* (namespace)
          App\Message\AuditableInterface (interface, matches implementers)
          failed messages are routed to failed

      audit
          App\Message\DummyQuery (from #[AsMessage])
          failed messages are routed to failed

      failed
          No routing rules.

Routing is configured once for the whole application, so the ``Transports``
section is displayed once, after the buses. Rules defined with the
``#[AsMessage]`` attribute are marked as such (the
:ref:`configuration takes precedence <messenger-routing>` over them). The
:ref:`failure transport <messenger-failure-transport>` of each transport is
shown, except when a transport is its own failure transport.

Pass a message class to the ``--message`` option to see what happens when that
class is dispatched, even if the class is not registered as a service. The
class is resolved the way ``dispatch()`` resolves it, so handlers and rules
defined for a parent class, an interface or a namespace apply too. The output
only includes what applies to that message, and says ``not handled`` or
``not routed`` when nothing does:

.. code-block:: terminal

    $ php bin/console debug:messenger --message='App\Message\DummyCommand'

Add the ``--middleware`` option to also display the
:ref:`middleware <messenger_middleware>` of each bus, in the order they are
called. The list is built from the compiled container, so it includes the
default middleware added by Symfony and the middleware of buses that you
registered as services yourself. Each middleware shows its service ID, its
class and its PHPDoc description. Pass the bus name as an argument to inspect
only that bus:

.. code-block:: terminal

    $ php bin/console debug:messenger messenger.bus.default --middleware

      messenger.bus.default
      ---------------------

       The following middleware are called, in this order:

       -------------------------------------------------------------------------
        messenger.bus.default.middleware.traceable
            Symfony\Component\Messenger\Middleware\TraceableMiddleware
            Collects some data about a middleware.
        messenger.middleware.add_default_stamps_middleware
            Symfony\Component\Messenger\Middleware\AddDefaultStampsMiddleware
            Automatically add stamps from the DefaultStampsProviderInterface.
        messenger.bus.default.middleware.add_bus_name_stamp_middleware
            Symfony\Component\Messenger\Middleware\AddBusNameStampMiddleware
            Adds the BusNameStamp to the bus.
        ...
        messenger.bus.default.middleware.send_message
            Symfony\Component\Messenger\Middleware\SendMessageMiddleware
        ...
        messenger.bus.default.middleware.handle_message
            Symfony\Component\Messenger\Middleware\HandleMessageMiddleware
       -------------------------------------------------------------------------

       The following messages can be dispatched:

       ...

.. versionadded:: 8.2

    The ``--middleware`` option of the ``debug:messenger`` command was
    introduced in Symfony 8.2.

.. tip::

    The command will also show the PHPDoc description of the message and handler classes.

Redispatching a Message
-----------------------

To redispatch a message, dispatch it again through your bus and add a
:ref:`TransportNamesStamp <messenger-transport-names-stamp>` with the names of
the transports to send it to. Reusing the same ``SmsNotification`` example
shown earlier::

    // src/MessageHandler/SmsNotificationHandler.php
    namespace App\MessageHandler;

    use App\Message\SmsNotification;
    use Symfony\Component\Messenger\Attribute\AsMessageHandler;
    use Symfony\Component\Messenger\MessageBusInterface;
    use Symfony\Component\Messenger\Stamp\TransportNamesStamp;

    #[AsMessageHandler]
    class SmsNotificationHandler
    {
        public function __construct(private MessageBusInterface $bus)
        {
        }

        public function __invoke(SmsNotification $message): void
        {
            // do something with the message
            // then redispatch it based on your own logic

            if ($needsRedispatch) {
                $this->bus->dispatch($message, [new TransportNamesStamp('async')]);
            }
        }
    }

If you don't add this stamp, Messenger sends the message to the senders
:ref:`configured for its class <messenger-routing>`, whether they come from the
``framework.messenger.routing`` option or from the ``#[AsMessage]`` attribute.
If the message class has no configured sender, Messenger handles it right away
(synchronously).

Dispatching a
:class:`Symfony\\Component\\Messenger\\Message\\RedispatchMessage` to a bus
is deprecated, because the
:class:`Symfony\\Component\\Messenger\\Handler\\RedispatchMessageHandler`
that handles it is deprecated. Dispatch the message it wraps instead::

    // before
    $this->bus->dispatch(new RedispatchMessage($message, 'async'));

    // after
    $this->bus->dispatch($message, [new TransportNamesStamp('async')]);

The ``RedispatchMessage`` class itself is still used by the Scheduler to
:ref:`redispatch the messages of a schedule <scheduler-redispatch-messages>`.

.. deprecated:: 8.2

    Dispatching a ``RedispatchMessage`` to a bus and the
    ``RedispatchMessageHandler`` class were deprecated in Symfony 8.2.

If you create a transport that yields messages created in the same process (like
the Scheduler one), add a
:class:`Symfony\\Component\\Messenger\\Stamp\\RedispatchStamp` to them. The
worker then sends each message to its senders instead of handling it. This
stamp isn't sendable, so a message read from a queue never carries it.

.. versionadded:: 8.2

    The ``RedispatchStamp`` was introduced in Symfony 8.2.

Learn more
----------

.. toctree::
    :maxdepth: 1
    :glob:

    /messenger/*

.. _`blog posts about command buses`: https://matthiasnoback.nl/tags/command-bus/
.. _`SimpleBus project`: https://docs.simplebus.io/en/latest/
.. _`Enqueue's transport`: https://github.com/sroze/messenger-enqueue-transport
.. _`streams`: https://redis.io/topics/streams-intro
.. _`Supervisor docs`: http://supervisord.org/
.. _`PCNTL`: https://www.php.net/manual/book.pcntl.php
.. _`systemd docs`: https://systemd.io/
.. _`SymfonyCasts' message serializer tutorial`: https://symfonycasts.com/screencast/messenger/transport-serializer
.. _`Long polling`: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-short-and-long-polling.html
.. _`Visibility Timeout`: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html
.. _`FIFO queue`: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/FIFO-queues.html
.. _`SQS message deduplication`: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/API_SendMessage.html#SQS-SendMessage-request-MessageDeduplicationId
.. _`SQS fair queues`: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-fair-queues.html
.. _`LISTEN/NOTIFY`: https://www.postgresql.org/docs/current/sql-notify.html
.. _`AMQProxy`: https://github.com/cloudamqp/amqproxy
.. _`high connection churn`: https://www.rabbitmq.com/connections.html#high-connection-churn
.. _`article about CQRS`: https://martinfowler.com/bliki/CQRS.html
.. _`SSL context options`: https://php.net/context.ssl
.. _`SQS CreateQueue API`: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/API_CreateQueue.html
.. _`system attributes`: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/API_ReceiveMessage.html#API_ReceiveMessage_RequestSyntax
.. _`MongoDB connection string`: https://www.mongodb.com/docs/manual/reference/connection-string/
.. _`connection string option`: https://www.mongodb.com/docs/manual/reference/connection-string-options/
.. _`no more than 10 priority levels`: https://www.rabbitmq.com/docs/priority
.. _`amphp/parallel`: https://github.com/amphp/parallel
