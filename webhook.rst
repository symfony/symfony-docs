Webhook
=======

A webhook is a mechanism for sending event notifications between systems,
typically delivered via HTTP POST requests.

The Webhook component provides two primary capabilities:

#. **Consuming**: receive and process webhook calls from remote systems;
#. **Sending**: dispatch webhook callbacks to registered endpoints when events occur.

Installation
------------

.. code-block:: terminal

    $ composer require symfony/webhook

Consuming Webhooks
------------------

The Webhook component, combined with RemoteEvent, enables you to receive and
process webhooks through three phases:

#. Receiving the webhook via a dedicated endpoint
#. Verifying the webhook and converting it to a RemoteEvent object
#. Consuming the event in your application logic

.. admonition:: Screencast
    :class: screencast

    Like video tutorials? Check out the `Webhook Component for Email Events screencast`_.

.. _webhook-centralized-endpoint:

A Centralized Webhook Endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The :class:`Symfony\\Component\\Webhook\\Controller\\WebhookController`
provides a single entry point for receiving all incoming webhooks, regardless
of their source (third-party services, custom APIs, etc.).

By default, any URL prefixed with ``/webhook`` routes to this controller. You
can customize this prefix in your routing configuration:

.. configuration-block::

    .. code-block:: yaml

        # config/routes/webhook.yaml
        webhook:
            resource: '@FrameworkBundle/Resources/config/routing/webhook.php'
            prefix: /webhook  # customize as needed

    .. code-block:: php

        // config/routes/webhook.php
        use Symfony\Component\Routing\Loader\Configurator\RoutingConfigurator;

        return static function (RoutingConfigurator $routes): void {
            $routes->import('@FrameworkBundle/Resources/config/routing/webhook.php')
                ->prefix('/webhook');
        };

Next, configure the parser services that will handle incoming webhooks. The
controller uses a routing mechanism to map incoming requests to the appropriate parser:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/webhook.yaml
        framework:
            webhook:
                routing:
                    acme_webhook:  # routing name, maps to /webhook/acme_webhook
                        service: App\Webhook\AcmeWebhookRequestParser
                        secret: '%env(WEBHOOK_SECRET)%'

    .. code-block:: php

        // config/packages/framework.php
        use Symfony\Config\FrameworkConfig;

        return static function (FrameworkConfig $config): void {
            $config->webhook()
                ->routing('acme_webhook')
                ->service('App\Webhook\AcmeWebhookRequestParser')
                ->secret('%env(WEBHOOK_SECRET)%');
        };

The routing name becomes part of the webhook URL (e.g.,
``https://example.com/webhook/acme_webhook``). Each routing name must be
unique as it connects the webhook source to your consumer code.

.. warning::

    Always set ``secret`` in production. When it's empty, some parsers throw
    an exception, but others skip verification entirely and accept requests
    from any sender. Depending on the service, the value is the signing key
    it gives you or the HTTP Basic credentials you set on the webhook URL.
    Store it using the :doc:`secrets management system </configuration/secrets>`
    or a ``.env`` file.

All parsers are automatically injected into the WebhookController.

Parsing Webhook Requests
~~~~~~~~~~~~~~~~~~~~~~~~

Once a webhook request arrives at your endpoint, it must be parsed and validated
before your application can process it. Parsing involves verifying the request's
authenticity (typically via signature validation), extracting the payload, and
converting it into a :class:`Symfony\\Component\\RemoteEvent\\RemoteEvent` object.

Symfony provides two approaches to handle parsing:

* **Built-in parser**: use the standard
  :class:`Symfony\\Component\\Webhook\\Client\\RequestParser` for webhooks
  from other Symfony applications;
* **Custom parser**: create your own parser for webhooks from third-party
  services or custom APIs.

Using the Built-in Parser
.........................

For webhooks originating from other Symfony applications, you can use the
built-in :class:`Symfony\\Component\\Webhook\\Client\\RequestParser` instead
of creating a custom parser. This parser handles the standard Symfony webhook
request format, and Symfony uses it when a webhook route doesn't define the
``service`` option:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/framework.yaml
        framework:
            webhook:
                routing:
                    acme_webhook:
                        secret: '%env(WEBHOOK_SECRET)%'

    .. code-block:: php

        // config/packages/framework.php
        use Symfony\Config\FrameworkConfig;

        return static function (FrameworkConfig $config): void {
            $config->webhook()
                ->routing('acme_webhook')
                ->secret('%env(WEBHOOK_SECRET)%');
        };

The built-in parser automatically handles request validation and signature verification,
allowing you to focus on consuming the RemoteEvent in your application logic.

.. versionadded:: 8.2

    The default value of the ``service`` option was introduced in Symfony 8.2.

.. deprecated:: 8.2

    Using the ``Symfony\Component\Webhook\Client\RequestParser`` alias as the
    ``service`` option was deprecated in Symfony 8.2.

Creating a Custom Parser
........................

For webhooks from custom APIs, implement a parser using
:class:`Symfony\\Component\\Webhook\\Client\\RequestParserInterface` or
extend :class:`Symfony\\Component\\Webhook\\Client\\AbstractRequestParser`.

The easiest way is using the maker command:

.. code-block:: terminal

    $ php bin/console make:webhook

.. tip::

    The ``make:webhook`` command generates both the parser and consumer classes
    and updates your configuration automatically.

When extending :class:`Symfony\\Component\\Webhook\\Client\\AbstractRequestParser`,
you need to implement two methods:

* :method:`Symfony\\Component\\Webhook\\Client\\AbstractRequestParser::getRequestMatcher`
  to validate the incoming request format;
* :method:`Symfony\\Component\\Webhook\\Client\\AbstractRequestParser::doParse`
  to verify the webhook and parse it into a RemoteEvent.

The resulting parser looks like this::

    // src/Webhook/AcmeWebhookRequestParser.php
    namespace App\Webhook;

    use Symfony\Component\HttpFoundation\ChainRequestMatcher;
    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\HttpFoundation\RequestMatcher\IsJsonRequestMatcher;
    use Symfony\Component\HttpFoundation\RequestMatcher\MethodRequestMatcher;
    use Symfony\Component\HttpFoundation\RequestMatcherInterface;
    use Symfony\Component\RemoteEvent\RemoteEvent;
    use Symfony\Component\Webhook\Client\AbstractRequestParser;

    final class AcmeWebhookRequestParser extends AbstractRequestParser
    {
        protected function getRequestMatcher(): RequestMatcherInterface
        {
            return new ChainRequestMatcher([
                new IsJsonRequestMatcher(),
                new MethodRequestMatcher('POST'),
            ]);
        }

        protected function doParse(
            Request $request,
            #[\SensitiveParameter] string $secret
        ): ?RemoteEvent {
            $payload = $request->toArray();

            return new RemoteEvent(
                $payload['event_type'],
                $payload['event_id'],
                $payload,
            );
        }
    }

The ``doParse()`` method receives the request and the secret. You should:

* Validate the request signature (typically HMAC-SHA256)
* Parse and validate the payload
* Throw a :class:`Symfony\\Component\\Webhook\\Exception\\RejectWebhookException`
  for invalid requests
* Return a :class:`Symfony\\Component\\RemoteEvent\\RemoteEvent` on success

Testing Your Parser
...................

Test your custom parser by extending :class:`Symfony\\Component\\Webhook\\Test\\AbstractRequestParserTestCase`.
This base class runs :method:`Symfony\\Component\\Webhook\\Test\\AbstractRequestParserTestCase::testParse`
with data from :method:`Symfony\\Component\\Webhook\\Test\\AbstractRequestParserTestCase::getPayloads`,
which loads files from ``Fixtures/*.json`` and pairs each with a ``.php`` expectation file::

    // tests/Webhook/AcmeWebhookRequestParserTest.php
    namespace App\Tests\Webhook;

    use App\Webhook\AcmeWebhookRequestParser;
    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\Webhook\Test\AbstractRequestParserTestCase;

    class AcmeWebhookRequestParserTest extends AbstractRequestParserTestCase
    {
        protected function createRequestParser(): AcmeWebhookRequestParser
        {
            return new AcmeWebhookRequestParser();
        }

        // default createRequest() builds a POST request with Content-Type: application/json
        // override it to add provider-specific headers (e.g., webhook signatures) or change the method
        protected function createRequest(string $payload): Request
        {
            return Request::create('/', 'POST', [], [], [], // the routing is not actually tested
                [
                    'CONTENT_TYPE' => 'application/json', // add headers as needed
                ],
                $payload
            );
        }
    }

Create the fixture files that the base test expects (e.g. in
``tests/Webhook/Fixtures/resource.created.json``):

.. code-block:: json

    {
        "event_type": "resource.created",
        "event_id": "550e8400-e29b-41d4-a716-446655440000",
        "email": "user@example.com"
    }

and::

    // tests/Webhook/Fixtures/resource.created.php
    use Symfony\Component\RemoteEvent\RemoteEvent;

    return new RemoteEvent(
        name: 'resource.created',
        id: '550e8400-e29b-41d4-a716-446655440000',
        payload: [
            'event_type' => 'resource.created',
            'event_id' => '550e8400-e29b-41d4-a716-446655440000',
            'email' => 'user@example.com',
        ]
    );

Your test must implement :method:`Symfony\\Component\\Webhook\\Test\\AbstractRequestParserTestCase::createRequestParser`
to return an instance of your :class:`Symfony\\Component\\Webhook\\Client\\RequestParserInterface`
implementation.

You can also override the following methods in your test:

* :method:`Symfony\\Component\\Webhook\\Test\\AbstractRequestParserTestCase::getSecret`
  if your parser validates signatures
* :method:`Symfony\\Component\\Webhook\\Test\\AbstractRequestParserTestCase::getFixtureExtension`
  if your fixtures are not ``.json`` (e.g., ``.txt`` for form-encoded payloads)

Handling Complex Payload Transformations
........................................

For complex webhook payloads, use
:class:`Symfony\\Component\\RemoteEvent\\PayloadConverterInterface` to
encapsulate transformation logic::

    // src/RemoteEvent/AcmeWebhookPayloadConverter.php
    namespace App\RemoteEvent;

    use Symfony\Component\RemoteEvent\PayloadConverterInterface;
    use Symfony\Component\RemoteEvent\RemoteEvent;

    final class AcmeWebhookPayloadConverter implements PayloadConverterInterface
    {
        public function convert(array $payload): RemoteEvent
        {
            // map external event names to your domain events
            $eventName = match ($payload['event_type']) {
                'resource.created' => 'acme.resource_created',
                'resource.updated' => 'acme.resource_updated',
                'resource.deleted' => 'acme.resource_deleted',
                default => 'acme.unknown_event',
            };

            return new RemoteEvent($eventName, $payload['event_id'], $payload);
        }
    }

Then inject it into your parser::

    // src/Webhook/AcmeWebhookRequestParser.php
    namespace App\Webhook;

    use App\RemoteEvent\AcmeWebhookPayloadConverter;
    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\RemoteEvent\PayloadConverterInterface;
    use Symfony\Component\RemoteEvent\RemoteEvent;
    use Symfony\Component\Webhook\Client\AbstractRequestParser;
    use Symfony\Component\Webhook\Exception\RejectWebhookException;
    use Symfony\DependencyInjection\Attribute\Autowire;

    final class AcmeWebhookRequestParser extends AbstractRequestParser
    {
        public function __construct(
            #[Autowire(service: AcmeWebhookPayloadConverter::class)]
            private readonly PayloadConverterInterface $converter,
        ) {
        }

        // ... getRequestMatcher() as before

        protected function doParse(
            Request $request,
            #[\SensitiveParameter] string $secret,
        ): ?RemoteEvent {
            try {
                return $this->converter->convert($request->toArray());
            } catch (ParseException|\JsonException $e) {
                throw new RejectWebhookException(406, $e->getMessage(), $e);
            }
        }
    }

.. tip::

    For inspiration, look at the built-in
    :class:`Symfony\\Component\\Mailer\\Bridge\\Mailgun\\RemoteEvent\\MailgunPayloadConverter`.

Consuming the RemoteEvent
~~~~~~~~~~~~~~~~~~~~~~~~~

Whether processed synchronously or asynchronously (via Messenger), you need
a consumer implementing
:class:`Symfony\\Component\\RemoteEvent\\Consumer\\ConsumerInterface`.

The ``make:webhook`` command generates one automatically. Otherwise, create
it manually using the
:class:`Symfony\\Component\\RemoteEvent\\Attribute\\AsRemoteEventConsumer`
attribute::

    // src/RemoteEvent/AcmeWebhookConsumer.php
    namespace App\RemoteEvent;

    use Symfony\Component\RemoteEvent\Attribute\AsRemoteEventConsumer;
    use Symfony\Component\RemoteEvent\Consumer\ConsumerInterface;
    use Symfony\Component\RemoteEvent\RemoteEvent;

    #[AsRemoteEventConsumer('acme_webhook')]  // must match routing name
    final class AcmeWebhookConsumer implements ConsumerInterface
    {
        public function consume(RemoteEvent $event): void
        {
            // handle the event based on your business logic
        }
    }

The name passed to the ``AsRemoteEventConsumer`` attribute must match the
routing name defined in your webhook configuration.

.. _webhook-unhandled-remote-events:

Reporting Unhandled Remote Events
.................................

Providers often send more event types than your consumer cares about (e.g.
a new event type the provider started sending). To tell such events apart
from the ones your consumer actually processed, throw an
:class:`Symfony\\Component\\RemoteEvent\\Exception\\UnhandledRemoteEventException`::

    // src/RemoteEvent/AcmeWebhookConsumer.php
    namespace App\RemoteEvent;

    use Symfony\Component\RemoteEvent\Attribute\AsRemoteEventConsumer;
    use Symfony\Component\RemoteEvent\Consumer\ConsumerInterface;
    use Symfony\Component\RemoteEvent\Exception\UnhandledRemoteEventException;
    use Symfony\Component\RemoteEvent\RemoteEvent;

    #[AsRemoteEventConsumer('acme_webhook')]
    final class AcmeWebhookConsumer implements ConsumerInterface
    {
        public function consume(RemoteEvent $event): void
        {
            if (!\in_array($event->getName(), ['issues', 'pull_request'], true)) {
                // the second argument is an optional custom message
                throw new UnhandledRemoteEventException($event);
            }

            // ...
        }
    }

This exception is caught by the handler of the
:class:`Symfony\\Component\\RemoteEvent\\Messenger\\ConsumeRemoteEventMessage`,
so the message is considered handled: it is not retried and it is not sent
to the failure transport. Any other exception thrown by the consumer is
rethrown as before.

When an event dispatcher is available, the handler dispatches one of these
events after calling the consumer:

:class:`Symfony\\Component\\RemoteEvent\\Messenger\\RemoteEventConsumedEvent`
    Dispatched when the consumer returned normally. It provides the consumer
    name (``getType()``) and the remote event (``getEvent()``).

:class:`Symfony\\Component\\RemoteEvent\\Messenger\\RemoteEventUnhandledEvent`
    Dispatched when the consumer threw an ``UnhandledRemoteEventException``.
    In addition to ``getType()`` and ``getEvent()``, it provides the thrown
    exception (``getException()``).

No event is dispatched when the consumer throws any other exception. Listen
to these events, for example, to log the remote events your application
ignores::

    // src/EventListener/UnhandledRemoteEventListener.php
    namespace App\EventListener;

    use Psr\Log\LoggerInterface;
    use Symfony\Component\EventDispatcher\Attribute\AsEventListener;
    use Symfony\Component\RemoteEvent\Messenger\RemoteEventUnhandledEvent;

    #[AsEventListener]
    final class UnhandledRemoteEventListener
    {
        public function __construct(
            private LoggerInterface $logger,
        ) {
        }

        public function __invoke(RemoteEventUnhandledEvent $event): void
        {
            $this->logger->info('Remote event "{name}" of "{type}" was not handled: {reason}', [
                'name' => $event->getEvent()->getName(),
                'type' => $event->getType(),
                'reason' => $event->getException()->getMessage(),
            ]);
        }
    }

.. versionadded:: 8.3

    The ``UnhandledRemoteEventException``, ``RemoteEventConsumedEvent`` and
    ``RemoteEventUnhandledEvent`` classes were introduced in Symfony 8.3.

Asynchronous Consuming
......................

By default, webhook consumers are invoked synchronously when the RemoteEvent
is dispatched. To process webhooks asynchronously, configure
:ref:`Messenger routing <messenger-routing>` for
:class:`Symfony\\Component\\RemoteEvent\\Messenger\\ConsumeRemoteEventMessage`:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                routing:
                    'Symfony\Component\RemoteEvent\Messenger\ConsumeRemoteEventMessage': async

    .. code-block:: php

        // config/packages/messenger.php
        use Symfony\Component\RemoteEvent\Messenger\ConsumeRemoteEventMessage;
        use Symfony\Config\FrameworkConfig;

        return static function (FrameworkConfig $config): void {
            $config->messenger()
                ->routing(ConsumeRemoteEventMessage::class)
                ->senders(['async']);
        };

With this configuration, consumers are invoked asynchronously via the
message bus. Without it, consumers are processed synchronously during
the webhook request.

Reporting Unhandled Events
..........................

.. versionadded:: 8.3

    The ``UnhandledRemoteEventException`` class and the events dispatched
    after consuming a remote event were introduced in Symfony 8.3.

Webhook providers can send events that your consumer doesn't handle (e.g.
event types that the provider added recently). Throw an
:class:`Symfony\\Component\\RemoteEvent\\Exception\\UnhandledRemoteEventException`
to tell them apart from the events that you processed::

    // src/RemoteEvent/AcmeWebhookConsumer.php
    namespace App\RemoteEvent;

    use Symfony\Component\RemoteEvent\Attribute\AsRemoteEventConsumer;
    use Symfony\Component\RemoteEvent\Consumer\ConsumerInterface;
    use Symfony\Component\RemoteEvent\Exception\UnhandledRemoteEventException;
    use Symfony\Component\RemoteEvent\RemoteEvent;

    #[AsRemoteEventConsumer('acme_webhook')]
    final class AcmeWebhookConsumer implements ConsumerInterface
    {
        public function consume(RemoteEvent $event): void
        {
            if ('order.paid' !== $event->getName()) {
                // the webhook request still succeeds; when consuming
                // asynchronously, the message is neither retried nor
                // sent to the failure transport
                throw new UnhandledRemoteEventException($event);
            }

            // handle the paid order
        }
    }

After the consumer runs, Symfony dispatches one of these events (unless the
consumer throws any other exception):

:class:`Symfony\\Component\\RemoteEvent\\Messenger\\RemoteEventConsumedEvent`
    Dispatched when the consumer finishes without throwing any exception.

:class:`Symfony\\Component\\RemoteEvent\\Messenger\\RemoteEventUnhandledEvent`
    Dispatched when the consumer throws ``UnhandledRemoteEventException``.

The type of both events (returned by their ``getType()`` method) is the name
passed to the ``AsRemoteEventConsumer`` attribute (e.g. ``acme_webhook``), not
the name of the remote event.

For example, use an :doc:`event listener </event_dispatcher>` to log the events
that consumers don't handle::

    // src/EventListener/UnhandledRemoteEventListener.php
    namespace App\EventListener;

    use Psr\Log\LoggerInterface;
    use Symfony\Component\EventDispatcher\Attribute\AsEventListener;
    use Symfony\Component\RemoteEvent\Messenger\RemoteEventUnhandledEvent;

    #[AsEventListener]
    final class UnhandledRemoteEventListener
    {
        public function __construct(
            private readonly LoggerInterface $logger,
        ) {
        }

        public function __invoke(RemoteEventUnhandledEvent $event): void
        {
            $this->logger->info('Unhandled remote event.', [
                'type' => $event->getType(),
                'name' => $event->getEvent()->getName(),
                'reason' => $event->getException()->getMessage(),
            ]);
        }
    }

Built-in Integrations
~~~~~~~~~~~~~~~~~~~~~

Symfony provides pre-built parsers for common services, so you don't need to
create custom parsers for them. You still need to create your own consumer
to handle the RemoteEvent according to your business logic.

Mailer Webhooks
...............

Receive delivery and engagement notifications from third-party mailers:

==============  ============================================  ================================================================================================
Mailer Service  Parser service name                           Payload converter
==============  ============================================  ================================================================================================
AhaSend         ``mailer.webhook.request_parser.ahasend``     :class:`Symfony\\Component\\Mailer\\Bridge\\AhaSend\\RemoteEvent\\AhaSendPayloadConverter`
Azure           ``mailer.webhook.request_parser.azure``       :class:`Symfony\\Component\\Mailer\\Bridge\\Azure\\RemoteEvent\\AzurePayloadConverter`
Brevo           ``mailer.webhook.request_parser.brevo``       :class:`Symfony\\Component\\Mailer\\Bridge\\Brevo\\RemoteEvent\\BrevoPayloadConverter`
Mandrill        ``mailer.webhook.request_parser.mailchimp``   :class:`Symfony\\Component\\Mailer\\Bridge\\Mailchimp\\RemoteEvent\\MailchimpPayloadConverter`
MailerSend      ``mailer.webhook.request_parser.mailersend``  :class:`Symfony\\Component\\Mailer\\Bridge\\MailerSend\\RemoteEvent\\MailerSendPayloadConverter`
Mailgun         ``mailer.webhook.request_parser.mailgun``     :class:`Symfony\\Component\\Mailer\\Bridge\\Mailgun\\RemoteEvent\\MailgunPayloadConverter`
Mailjet         ``mailer.webhook.request_parser.mailjet``     :class:`Symfony\\Component\\Mailer\\Bridge\\Mailjet\\RemoteEvent\\MailjetPayloadConverter`
Mailomat        ``mailer.webhook.request_parser.mailomat``    :class:`Symfony\\Component\\Mailer\\Bridge\\Mailomat\\RemoteEvent\\MailomatPayloadConverter`
Mailtrap        ``mailer.webhook.request_parser.mailtrap``    :class:`Symfony\\Component\\Mailer\\Bridge\\Mailtrap\\RemoteEvent\\MailtrapPayloadConverter`
Postmark        ``mailer.webhook.request_parser.postmark``    :class:`Symfony\\Component\\Mailer\\Bridge\\Postmark\\RemoteEvent\\PostmarkPayloadConverter`
Resend          ``mailer.webhook.request_parser.resend``      :class:`Symfony\\Component\\Mailer\\Bridge\\Resend\\RemoteEvent\\ResendPayloadConverter`
Scaleway        ``mailer.webhook.request_parser.scaleway``    :class:`Symfony\\Component\\Mailer\\Bridge\\Scaleway\\RemoteEvent\\ScalewayPayloadConverter`
Sendgrid        ``mailer.webhook.request_parser.sendgrid``    :class:`Symfony\\Component\\Mailer\\Bridge\\Sendgrid\\RemoteEvent\\SendgridPayloadConverter`
Sweego          ``mailer.webhook.request_parser.sweego``      :class:`Symfony\\Component\\Mailer\\Bridge\\Sweego\\RemoteEvent\\SweegoPayloadConverter`
==============  ============================================  ================================================================================================

.. versionadded:: 8.2

    The Scaleway webhook parser was introduced in Symfony 8.2.

.. note::

    Install the third-party mailer provider you want to use as described in
    the documentation of the :ref:`Mailer component <mailer_3rd_party_transport>`.
    Mailgun is used as the provider in this document as an example.

.. versionadded:: 8.2

    The Azure mailer webhook parser was introduced in Symfony 8.2.

Configure the routing:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/framework.yaml
        framework:
            webhook:
                routing:
                    mailer_mailgun:
                        service: 'mailer.webhook.request_parser.mailgun'
                        secret: '%env(MAILER_MAILGUN_SECRET)%'

    .. code-block:: php

        // config/packages/framework.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'webhook' => [
                    'routing' => [
                        'mailer_mailgun' => [
                            'service' => 'mailer.webhook.request_parser.mailgun',
                            'secret' => env('MAILER_MAILGUN_SECRET'),
                        ],
                    ],
                ],
            ],
        ]);

The routing name becomes part of your webhook URL (e.g.,
``https://example.com/webhook/mailer_mailgun``). Configure this URL at your
mailer provider and store the webhook secret in your environment (via the
:doc:`secrets management system </configuration/secrets>` or in a ``.env`` file).

.. warning::

    At your mailer provider, subscribe only to the events supported by the
    Symfony bridge instead of subscribing to all events. The webhook endpoint
    returns a ``406`` HTTP status code for any event that the bridge can't
    convert into a :class:`Symfony\\Component\\RemoteEvent\\RemoteEvent`
    object, and providers may add new event types at any time. Check the
    payload converter listed in the table above to see the supported events.

Then create a consumer to handle delivery and engagement events::

    // src/RemoteEvent/MailerWebhookConsumer.php
    namespace App\RemoteEvent;

    use Symfony\Component\RemoteEvent\Attribute\AsRemoteEventConsumer;
    use Symfony\Component\RemoteEvent\Consumer\ConsumerInterface;
    use Symfony\Component\RemoteEvent\Event\Mailer\MailerDeliveryEvent;
    use Symfony\Component\RemoteEvent\Event\Mailer\MailerEngagementEvent;
    use Symfony\Component\RemoteEvent\RemoteEvent;

    #[AsRemoteEventConsumer('mailer_mailgun')]
    final class MailerWebhookConsumer implements ConsumerInterface
    {
        public function consume(RemoteEvent $event): void
        {
            if ($event instanceof MailerDeliveryEvent) {
                $this->handleDelivery($event);
            } elseif ($event instanceof MailerEngagementEvent) {
                $this->handleEngagement($event);
            }
        }

        private function handleDelivery(MailerDeliveryEvent $event): void
        {
            // Update message status in database, log delivery, etc.
        }

        private function handleEngagement(MailerEngagementEvent $event): void
        {
            // Handle opens, clicks, bounces, etc.
        }
    }

Notifier Webhooks
.................

Receive SMS status notifications from :ref:`SMS providers <sending-sms>`:

============  ==========================================
SMS service   Parser service name
============  ==========================================
LOX24         ``notifier.webhook.request_parser.lox24``
Smsbox        ``notifier.webhook.request_parser.smsbox``
Sweego        ``notifier.webhook.request_parser.sweego``
Twilio        ``notifier.webhook.request_parser.twilio``
Vonage        ``notifier.webhook.request_parser.vonage``
============  ==========================================

Configure similarly to mailers, then consume
:class:`Symfony\\Component\\RemoteEvent\\Event\\Sms\\SmsEvent`::

    // src/RemoteEvent/SmsWebhookConsumer.php
    namespace App\RemoteEvent;

    use Symfony\Component\RemoteEvent\Attribute\AsRemoteEventConsumer;
    use Symfony\Component\RemoteEvent\Consumer\ConsumerInterface;
    use Symfony\Component\RemoteEvent\Event\Sms\SmsEvent;
    use Symfony\Component\RemoteEvent\RemoteEvent;

    #[AsRemoteEventConsumer('notifier_twilio')]
    final class SmsWebhookConsumer implements ConsumerInterface
    {
        public function consume(RemoteEvent $event): void
        {
            if ($event instanceof SmsEvent) {
                $this->handleSms($event);
            }
        }

        private function handleSms(SmsEvent $event): void
        {
            // Update SMS delivery status in database, etc.
        }
    }

The ``getName()`` method of ``SmsEvent`` returns the type of the event as one
of these constants:

* ``SmsEvent::DELIVERED``: the SMS was delivered to the recipient;
* ``SmsEvent::FAILED``: the SMS couldn't be delivered;
* ``SmsEvent::CLICKED``: the recipient clicked a link included in the SMS;
* ``SmsEvent::UNSUBSCRIBED``: the recipient asked to stop receiving SMS
  messages (e.g. by replying ``STOP``).

Not all providers report all these events. For example, only the Sweego
provider reports the ``CLICKED`` and ``UNSUBSCRIBED`` events.

.. versionadded:: 8.2

    The ``SmsEvent::CLICKED`` and ``SmsEvent::UNSUBSCRIBED`` constants were
    introduced in Symfony 8.2.

Use these constants to handle each type of event in your consumer::

    // src/RemoteEvent/SmsWebhookConsumer.php

    // ...
    private function handleSms(SmsEvent $event): void
    {
        match ($event->getName()) {
            SmsEvent::DELIVERED, SmsEvent::FAILED => $this->updateStatus($event),
            SmsEvent::CLICKED => $this->trackClick($event),
            SmsEvent::UNSUBSCRIBED => $this->optOut($event->getRecipientPhone()),
            default => null,
        };
    }

.. tip::

    To inject one of these parsers in your own services, type the argument
    with :class:`Symfony\\Component\\Webhook\\Client\\RequestParserInterface`
    and select the parser with the ``#[Target]`` attribute, using the component
    and provider names (e.g. ``#[Target('mailer.mailgun')]`` or
    ``#[Target('notifier.twilio')]``). Use ``#[Target('webhook')]`` to inject
    the built-in parser.

    .. versionadded:: 8.2

        The ``#[Target]`` names of the webhook parsers were introduced in
        Symfony 8.2.

Sending Webhooks
----------------

The Webhook component also enables your application to dispatch webhook
callbacks to remote endpoints. This is useful when building APIs that notify
subscribers of important events.

To send webhooks, ensure you have installed both the HttpClient and Serializer components:

.. code-block:: terminal

    $ composer require symfony/http-client symfony/serializer

Basic Usage
~~~~~~~~~~~

To send a webhook, dispatch a
:class:`Symfony\\Component\\Webhook\\Messenger\\SendWebhookMessage` via
the :doc:`Messenger component </messenger>`::

    use Symfony\Component\Messenger\MessageBusInterface;
    use Symfony\Component\RemoteEvent\RemoteEvent;
    use Symfony\Component\Webhook\Messenger\SendWebhookMessage;
    use Symfony\Component\Webhook\Subscriber;

    class StockNotifier
    {
        public function __construct(
            private readonly MessageBusInterface $messageBus,
        ) {
        }

        public function notifyOutOfStock(int $productId): void
        {
            $subscriber = new Subscriber(
                url: 'https://example.com/webhook/stock',
                secret: 'your-shared-secret',
            );

            $event = new RemoteEvent(
                name: 'resource.created',
                id: '550e8400-e29b-41d4-a716-446655440000',
                payload: [
                    'resource_id' => 12345,
                    'email' => 'user@example.com',
                    'created_at' => time(),
                ]
            );

            $this->messageBus->dispatch(
                new SendWebhookMessage($subscriber, $event)
            );
        }
    }

The message is processed by
:class:`Symfony\\Component\\Webhook\\Messenger\\SendWebhookHandler`, which:

#. Constructs the HTTP request body (JSON-encoded payload)
#. Adds standard headers: ``Webhook-Event`` (event name), ``Webhook-Id``
   (event ID), ``Webhook-Timestamp`` (Unix timestamp of when the request is
   sent), ``Webhook-Signature`` (HMAC-SHA256 signature of the concatenated
   event name, ID, and body), and ``Content-Type: application/json``
#. Signs the request using the subscriber's secret
#. Sends the HTTP request using the Symfony HttpClient component

Resulting HTTP Request
~~~~~~~~~~~~~~~~~~~~~~

When the webhook is sent, it generates an HTTP POST request with the following format:

.. code-block:: text

    POST /webhook/stock HTTP/1.1
    Host: example.com
    Content-Type: application/json
    Webhook-Event: resource.created
    Webhook-Id: 550e8400-e29b-41d4-a716-446655440000
    Webhook-Timestamp: 1234567890
    Webhook-Signature: sha256=9f86d081884c7d6d9ffd60bb51d3263112c4b2486f80fa12ab5807265dc789d6

    {
        "resource_id": 12345,
        "email": "user@example.com",
        "created_at": 1234567890
    }

By default, the signature uses HMAC-SHA256 of the concatenated event name,
event ID, and JSON body. Receiving endpoints should verify this signature
using the shared secret to ensure webhook authenticity.

.. warning::

    The signature joins the event name and ID without a separator. For example,
    the signature of the ``invoice.paid`` event with ID ``evt_123`` is also valid
    for an ``invoice.paidevt`` event with ID ``_123`` and the same body. It
    doesn't include a timestamp either, so anyone who gets a copy of a request
    can send it again later.

    Always send webhooks over HTTPS and include the event name, the event ID and
    a timestamp in the payload. Receiving endpoints should use those values,
    instead of the ones from the HTTP headers, to make sensitive decisions and
    to reject old or duplicated requests.

.. versionadded:: 8.2

    The ``Webhook-Timestamp`` header was introduced in Symfony 8.2.

Customizing Header Names and Signing Algorithm
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.1

    The ability to configure header names and signing algorithm was introduced
    in Symfony 8.1.

You can customize the header names and the signing algorithm used for outgoing
webhooks via the ``framework.webhook`` configuration. The following options are
available:

* ``event_header_name`` (default: ``Webhook-Event``): the HTTP header for the event name
* ``id_header_name`` (default: ``Webhook-Id``): the HTTP header for the event ID
* ``timestamp_header_name`` (default: ``Webhook-Timestamp``): the HTTP header for the timestamp
* ``signature_header_name`` (default: ``Webhook-Signature``): the HTTP header for the HMAC signature
* ``signing_algorithm`` (default: ``sha256``): the hash algorithm (e.g. ``sha512``)

See the :doc:`framework configuration reference </reference/configuration/framework>`
for details.

.. _webhook-standard-webhooks:

Using Standard Webhooks Signatures
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``signature_format`` and ``timestamp_tolerance`` options were introduced
    in Symfony 8.2.

Symfony can also sign webhooks with the scheme defined by the
`Standard Webhooks`_ specification. Use it when your subscribers verify webhooks
with a Standard Webhooks library instead of a Symfony application, or to protect
your endpoints against replay attacks. The ``signature_format`` option selects
the scheme that the sender emits and the built-in parser requires:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/framework.yaml
        framework:
            webhook:
                # 'legacy' (default), 'standard' or 'transitional'
                signature_format: 'standard'

    .. code-block:: php

        // config/packages/framework.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'webhook' => [
                    // 'legacy' (default), 'standard' or 'transitional'
                    'signature_format' => 'standard',
                ],
            ],
        ]);

``legacy``
    The ``<algo>=<hex>`` signature explained above, computed over the event
    name, the event ID and the body. The event name is sent in the
    ``Webhook-Event`` header.

``standard``
    The ``v1,<base64>`` signature, computed over the event ID, the timestamp
    and the body. This signature doesn't cover any header, so the
    ``Webhook-Event`` header isn't sent and the event name is stored in the
    ``type`` key of the payload instead (if your payload already defines a
    ``type`` key, its value is kept and used as the event name). Secrets that
    start with ``whsec_`` are base64-decoded, as the specification requires.

``transitional``
    Both signatures at once, separated by a space, with the event name in both
    the header and the payload. The built-in parser accepts either signature.

The built-in parser accepts a request when any of the space-separated entries of
the signature header matches. This also allows senders that rotate their secret
to send one signature per secret.

The built-in parser rejects Standard Webhooks requests whose timestamp differs
from the current time by more than ``timestamp_tolerance`` seconds (``300`` by
default; ``0`` disables this check). Legacy signatures don't include the
timestamp, so this check doesn't apply to them.

Receivers that don't support the ``signature_format`` option only understand
the ``legacy`` format. To migrate without downtime, switch all receivers to
``transitional``, then the sender to ``standard`` and finally the receivers to
``standard``. Don't keep receivers on ``transitional`` longer than needed,
because they still accept legacy requests, which have no replay protection.

Custom Sending Logic
~~~~~~~~~~~~~~~~~~~~

For advanced use cases, you can implement custom sending logic using
:class:`Symfony\\Component\\Webhook\\Server\\TransportInterface` to control
header generation, signing, and HTTP transport.

Testing Webhooks
----------------

.. versionadded:: 8.2

    The ``sendWebhook()`` method and the webhook assertions were introduced in
    Symfony 8.2.

Use the ``sendWebhook()`` method of the test client to test the webhooks that
your application receives. It sends a POST request to the webhook endpoint,
signed with the secret and the signature format configured for the given
routing name, and timestamped with the ``clock`` service. The following example
assumes a ``payments`` routing entry that uses the ``webhook.request_parser``
service::

    // tests/Webhook/PaymentWebhookTest.php
    namespace App\Tests\Webhook;

    use Symfony\Bundle\FrameworkBundle\Test\WebTestCase;

    class PaymentWebhookTest extends WebTestCase
    {
        public function testPaymentSucceeded(): void
        {
            $client = static::createClient();

            // the arguments are the routing name, the event name and the payload
            $client->sendWebhook('payments', 'payment.succeeded', [
                'data' => ['reference' => 'ORD-42'],
            ]);

            $this->assertResponseIsSuccessful();
        }

        public function testInvalidSignature(): void
        {
            $client = static::createClient();

            // the optional fourth argument signs the webhook with this secret
            // instead of the configured one, to check that it's rejected
            $client->sendWebhook('payments', 'payment.succeeded', [], 'bad-secret');

            // the webhook controller responds with 406 to rejected webhooks
            $this->assertResponseStatusCodeSame(406);
        }
    }

This method requires importing the routes of the
:ref:`centralized webhook endpoint <webhook-centralized-endpoint>`. It only
signs requests for routing entries that use the generic
``webhook.request_parser`` service. The parsers of third-party services use
their own signature schemes, so create those requests yourself.

To test the webhooks that your application sends, use the
:ref:`webhook assertions <testing-webhook-assertions>`. They check the webhooks
sent through the ``webhook.transport`` service, even when the client reboots
the kernel between two requests::

    // tests/Webhook/OrderWebhookTest.php
    namespace App\Tests\Webhook;

    use Symfony\Bundle\FrameworkBundle\Test\WebTestCase;

    class OrderWebhookTest extends WebTestCase
    {
        public function testOrderPaid(): void
        {
            $client = static::createClient();
            $client->request('POST', '/orders/42/pay');

            $subscriberUrl = 'https://example.com/webhook';

            // the event name and the payload arguments are optional
            $this->assertWebhookSent($subscriberUrl, 'order.paid', ['order' => 42]);
            $this->assertWebhookNotSent($subscriberUrl, 'order.refunded');
            $this->assertWebhookCount(1);
        }
    }

Sent webhooks still go through the HTTP client, so
:ref:`mock the HTTP client <http-client-testing>` in your tests to avoid making
real HTTP requests.

.. _`Standard Webhooks`: https://www.standardwebhooks.com/
.. _`Webhook Component for Email Events screencast`: https://symfonycasts.com/screencast/mailtrap/email-event-webhook
