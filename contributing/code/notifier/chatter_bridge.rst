Create your First Chatter Bridge
================================

To create your bridge, you must go through:

1. the feature,
2. its recipe,
3. its documentation.

This guide uses a simplified version of the GitHub bridge as an example. Rename files, references, and versions to match your use case.

.. warning::

    You must always add the ``#[\SensitiveParameter]`` attribute to the arguments that contain sensitive information (API keys, passwords, tokens, etc.).

1. The feature
--------------

Target repository: `symfony/symfony`_.

Folder structure
~~~~~~~~~~~~~~~~

Your bridge must be located in the ``src/Symfony/Component/Notifier/Bridge`` directory with the following files:

.. code-block:: text

    Github/
    ├─ Tests/
    │  └─ GithubOptionsTest.php
    │  └─ GithubTransportTest.php
    │  └─ GithubTransportFactoryTest.php
    ├─ .gitattributes
    ├─ .gitignore
    ├─ CHANGELOG.md
    ├─ composer.json
    ├─ GithubOptions.php
    ├─ GithubTransport.php
    ├─ GithubTransportFactory.php
    ├─ LICENSE
    ├─ phpunit.xml.dist
    └─ README.md

Copy those from another bridge.

.. warning::

    Tests are case-sensitive when it comes to the folder name. For example:

    * ``GitHub`` will match the ``symfony/git-hub-notifier`` package,
    * ``Github`` will match the ``symfony/github-notifier`` package.

Quick changes
~~~~~~~~~~~~~

* Add the target version and a description in the ``CHANGELOG.md`` file:

.. code-block:: markdown

    CHANGELOG
    =========

    8.3
    ---

     * Add the bridge

* Replace bridge references and credit yourself (if you want) in the ``composer.json`` file:

.. code-block:: diff

      {
    +     "name": "symfony/github-notifier",
          "type": "symfony-notifier-bridge",
    +     "description": "Symfony GitHub Notifier Bridge",
    +     "keywords": ["github", "issue", "notifier"],
          "authors": [
    +         {
    +             "name": "Me",
    +             "homepage": "https://github.com/me"
    +         },
              // ...
          ],
          "autoload": {
    +         "psr-4": { "Symfony\\Component\\Notifier\\Bridge\\Github\\": "" },
              // ...
          },
          "minimum-stability": "dev"
      }

* Use the current year in the ``LICENSE`` file:

.. code-block:: diff

    + Copyright (c) 2026-present Fabien Potencier

    // ...

* Rename the bridge reference in the ``phpunit.xml.dist`` file:

.. code-block:: diff

      // ...

    + <testsuite name="Symfony GitHub Notifier Bridge Test Suite">

      // ...

Components
~~~~~~~~~~

Your bridge consists of:

* A DSN, that enables the user to configure your bridge,
* Message options, that enable the user to share data with your bridge,
* A transport factory, that validates the DSN and provides the transport,
* A transport, that sends the message or notification to the related provider.

DSN
~~~

Your DSN consists of:

* A scheme, that identifies your bridge to hook the proper transport factory,
* Credentials, that authenticate your bridge to the related provider,
* Query parameters, that enable the user to influence the behavior of your bridge.

Its format is up to you. For example:

.. code-block:: env

    # .env
    # SCHEME://USER@HOST
    GITHUB_DSN=github://access_token@default

    # SCHEME://:PASSWORD@HOST
    GITHUB_DSN=github://:password@default

    # SCHEME://USER:PASSWORD@HOST?QUERY_PARAMETER=
    GITHUB_DSN=github://username:password@default?repository=owner/name

Transport factory
~~~~~~~~~~~~~~~~~

Your transport factory receives the DSN provided by the user and acts upon it.

Multiple schemes can be supported. For example, the true GitHub bridge supports both a ``github`` and ``github+discussion`` schemes.

.. tip::

    Use the format ``scheme+type`` to support multiple schemes.

To define a factory:

.. code-block:: php

    namespace Symfony\Component\Notifier\Bridge\Github;

    use Symfony\Component\Notifier\Exception\UnsupportedSchemeException;
    use Symfony\Component\Notifier\Transport\AbstractTransportFactory;
    use Symfony\Component\Notifier\Transport\Dsn;

    final class GithubTransportFactory extends AbstractTransportFactory
    {
        public function create(Dsn $dsn): GithubTransport
        {
            $scheme = $dsn->getScheme();

            // Scheme must be validated by the factory.
            if ('github' !== $scheme) {
                throw new UnsupportedSchemeException($dsn, 'github', $this->getSupportedSchemes());
            }

            // Extract the required credentials.
            $accessToken = $this->getUser($dsn);

            // Extract the optional host.
            $host = 'default' === $dsn->getHost() ? null : $dsn->getHost();

            // Extract the optional query parameter.
            $repository = $dsn->getOption('repository');

            // Create and provide the transport.
            return new GithubTransport($accessToken, $repository, $this->client, $this->dispatcher)
                ->setHost($host)
                ->setPort($dsn->getPort())
                ->setSsl($this->getSsl($dsn));
        }

        protected function getSupportedSchemes(): array
        {
            return ['github'];
        }
    }

.. warning::

    DSN host must be customizable. For example, it happens when the related provider is self-hosted or a proxy exists between it and the application.

.. tip::

    You can use the ``$dsn->getUser()``, ``$dsn->getPassword()``, and ``$dsn->getSsl()`` methods instead of those provided by the ``AbstractTransportFactory`` class to make the related parts optional.

Message options
~~~~~~~~~~~~~~~

The user can use message options to influence the behavior of your bridge. For example, additional data can be added for the transport to use.

Options are often optional since they can be overwritten by message and notification properties or DSN query parameters. Required options will be validated by the transport.

To define a set of options:

.. code-block:: php

    namespace Symfony\Component\Notifier\Bridge\Github;

    use Symfony\Component\Notifier\Message\MessageOptionsInterface;

    final class GithubOptions implements MessageOptionsInterface
    {
        private ?string $repository = null;
        private ?string $title = null;
        private ?string $body = null;

        /**
         * @return array Options used by the transport (often as the request payload).
         */
        public function toArray(): array
        {
            return [
                'title' => $this->title,
                'body' => $this->body,
            ];
        }

        /**
         * @return string|null Identifier used by the related provider.
         */
        public function getRecipientId(): ?string
        {
            return $this->repository;
        }

        /**
         * Setters must follow the "propertyName()" format.
         */
        public function repository(?string $repository): static
        {
            $this->repository = $repository;

            return $this;
        }

        public function title(string|int|null $title): static
        {
            $this->title = (string) $title;

            return $this;
        }

        public function body(?string $body): static
        {
            $this->body = $body;

            return $this;
        }
    }

.. warning::

    Use getters with parsimony. They are often unnecessary since you will use the ``toArray()`` method to read options in the transport.

.. tip::

    Add a ``@see`` tag above the class with a reference to the related provider documentation you used to define options. It will help future reviewers and contributors.

Transport
~~~~~~~~~

Your transport prepares and sends the request to the related provider, then handles its response.

For success, it returns a ``SentMessage`` with a unique identifier (often the one from the created resource).

For failure, it throws the proper exceptions or logs the proper messages to guide the user through troubleshooting.

To define a transport:

.. code-block:: php

    namespace Symfony\Component\Notifier\Bridge\Github;

    use Symfony\Component\Notifier\Exception\InvalidArgumentException;
    use Symfony\Component\Notifier\Exception\TransportException;
    use Symfony\Component\Notifier\Exception\UnsupportedMessageTypeException;
    use Symfony\Component\Notifier\Exception\UnsupportedOptionsException;
    use Symfony\Component\Notifier\Message\ChatMessage;
    use Symfony\Component\Notifier\Message\MessageInterface;
    use Symfony\Component\Notifier\Message\SentMessage;
    use Symfony\Component\Notifier\Transport\AbstractTransport;
    use Symfony\Contracts\EventDispatcher\EventDispatcherInterface;
    use Symfony\Contracts\HttpClient\Exception\DecodingExceptionInterface;
    use Symfony\Contracts\HttpClient\Exception\TransportExceptionInterface;
    use Symfony\Contracts\HttpClient\HttpClientInterface;
    use Symfony\Contracts\HttpClient\ResponseInterface;

    final class GithubTransport extends AbstractTransport
    {
        // Default host.
        protected const string HOST = 'api.github.com';

        public function __construct(
            #[\SensitiveParameter] private string $accessToken,
            private ?string $repository = null,
            ?HttpClientInterface $client = null,
            ?EventDispatcherInterface $dispatcher = null,
        ) {
            parent::__construct($client, $dispatcher);
        }

        public function __toString()
        {
            $options = array_filter(['repository' => $this->repository]);

            $query = $options
                ? '?'.http_build_query($options, '', '&')
                : '';

            return \sprintf('github://%s%s', $this->getEndpoint(), $query);
        }

        public function supports(MessageInterface $message): bool
        {
            // Options must be nullable.
            // For example, it happens when the message is created directly from a notification.
            return $message instanceof ChatMessage
                && (null === $message->getOptions() || $message->getOptions() instanceof GithubOptions);
        }

        protected function doSend(MessageInterface $message): SentMessage
        {
            // Message type must be validated.
            if (!$message instanceof ChatMessage) {
                throw new UnsupportedMessageTypeException(__CLASS__, ChatMessage::class, $message);
            }

            // Options type must be validated when set.
            if (($options = $message->getOptions()) && !$options instanceof GithubOptions) {
                throw new UnsupportedOptionsException(__CLASS__, GithubOptions::class, $options);
            }

            // Options must have priority over their related DSN query parameters.
            $repository = $message->getRecipientId() ?: $this->repository;

            if (!$repository) {
                throw new InvalidArgumentException(\sprintf('The "%s" transport requires either the DSN "repository" query parameter or the "%s" message options "repository".', __CLASS__, GithubOptions::class));
            }

            // Additional validations must be done by the transport.
            if (!preg_match('{^(?!\.\.?/)[\w.-]+/(?!\.\.?$)[\w.-]+$}', $repository)) {
                throw new InvalidArgumentException(\sprintf('The GitHub repository must be in the "owner/name" format, "%s" given.', $repository));
            }

            $path = "/repos/{$repository}/issues";
            $payload = $message->getOptions()?->toArray() ?? [];
            $payload['title'] ??= $message->getSubject();

            if (!is_numeric($payload['title']) && !$payload['title']) {
                throw new InvalidArgumentException(\sprintf('The "%s" transport requires either the "%s" message "subject" or the "%s" message options "title" to be a non-empty string.', self::class, ChatMessage::class, GithubOptions::class));
            }

            // Message content must be used when options don't have one.
            if (!isset($payload['body']) && '' !== $content = $message->getNotification()?->getContent() ?? '') {
                $payload['body'] = $content;
            }

            $response = $this->request('POST', $path, $payload);

            // Unreachable response must be handled.
            try {
                $statusCode = $response->getStatusCode();
            } catch (TransportExceptionInterface $e) {
                throw new TransportException('Could not reach the remote GitHub server.', $response, 0, $e);
            }

            // Unreachable response body must be handled.
            try {
                $data = $response->toArray(false);
            } catch (DecodingExceptionInterface) {
                $data = [];
            } catch (TransportExceptionInterface $e) {
                throw new TransportException('Could not reach the remote GitHub server.', $response, 0, $e);
            }

            // Request errors must be handled.
            if (400 <= $statusCode) {
                $errorMessage = \sprintf('Unable to create the GitHub issue (status code: %d).', $statusCode);

                throw new TransportException($errorMessage, $response);
            }

            // Empty responses must be handled.
            if (!\is_scalar($data['id'] ?? null)) {
                throw new TransportException('Unable to create the GitHub issue: the response contains no issue id.', $response);
            }

            $sentMessage = new SentMessage($message, (string) $this);

            // Message id must be set.
            $sentMessage->setMessageId($data['id']);

            return $sentMessage;
        }

        private function request(string $method, string $path, array $payload = []): ResponseInterface
        {
            $url = \sprintf('%s://%s%s', $this->getHttpScheme(), $this->getEndpoint(), $path);

            $options = [
                'auth_bearer' => $this->accessToken,
                'headers' => ['Accept' => 'application/vnd.github.raw+json'],
                'json' => $payload,
            ];

            return $this->client->request($method, $url, $options);
        }
    }

.. tip::

    You can send subsequent requests. For example, the Jira bridge can create an issue, then its attachment.

.. warning::

    For a failed subsequent request, you must not throw an exception if it was sent after a successful one. Use logs instead.

Use logs
~~~~~~~~

To use logs with your bridge, you must update:

* The ``composer.json`` file:

.. code-block:: diff

      {
          // ...

          "require": {
              "php": ">=8.4.1",
    +         "psr/log": "^1|^2|^3",
              "symfony/http-client": "^7.4|^8.0",
              "symfony/notifier": "^8.2"
          },

          // ...
      }

* The transport:

.. code-block:: diff

      namespace Symfony\Component\Notifier\Bridge\Github;

    + use Psr\Log\LoggerInterface;

      // ...

      final class GithubTransport extends AbstractTransport
      {
          // ...

          public function __construct(
              #[\SensitiveParameter] private string $accessToken,
              private ?string $repository = null,
    +         private ?LoggerInterface $logger = null,
              ?HttpClientInterface $client = null,
              ?EventDispatcherInterface $dispatcher = null,
          ) {
              parent::__construct($client, $dispatcher);
          }

          // ...

          protected function doSend(MessageInterface $message): SentMessage
          {
              // Primary request: success.

              // ...

              // Subsequent request: failure.
    +         try {
    +             $statusCode = $response->getStatusCode();
    +         } catch (TransportExceptionInterface $e) {
    +             $this->logger?->error('Could not reach the remote GitHub server. Tried to add a comment.', ['exception' => $e]);
    +             return;
    +         }

    +         if (200 !== $statusCode) {
    +             $this->logger?->error(\sprintf('Unable to add a comment to the created GitHub issue (status code: %d).', $statusCode));
    +         }

              $sentMessage = new SentMessage($message, (string) $this);
              $sentMessage->setMessageId($data['id']);

              return $sentMessage;
          }

          // ...
      }

* The transport factory:

.. code-block:: diff

      namespace Symfony\Component\Notifier\Bridge\Github;

    + use Psr\Log\LoggerInterface;

      // ...

      final class GithubTransportFactory extends AbstractTransportFactory
      {
    +     public function __construct(
    +         ?EventDispatcherInterface $dispatcher = null,
    +         ?HttpClientInterface $client = null,
    +         private ?LoggerInterface $logger = null,
    +     ) {
    +         parent::__construct($dispatcher, $client);
    +     }

          public function create(Dsn $dsn): GithubTransport
          {
    +         return new GithubTransport($accessToken, $repository, $this->logger, $this->client, $this->dispatcher)
                  ->setHost($host)
                  ->setPort($dsn->getPort())
                  ->setSsl($this->getSsl($dsn));
          }

          // ...
      }

* The Notifier component configuration:

.. code-block:: diff

      namespace Symfony\Component\Notifier;

      // ...

      class NotifierBundle extends AbstractBundle
      {
          // ...

          public function loadExtension(array $config, ContainerConfigurator $configurator, ContainerBuilder $container): void
          {
              // ...

              foreach ($classToServices as $class => [$package, $service]) {
                  if (!ContainerBuilder::willBeAvailable($package, $class, ['symfony/notifier'])) {
                      $container->removeDefinition($service);
                  }
              }

    +         if (ContainerBuilder::willBeAvailable('symfony/github-notifier', NotifierBridge\Github\GithubTransportFactory::class, ['symfony/notifier'])) {
    +            $container->getDefinition('notifier.transport_factory.github')->addArgument(new Reference('logger'));
    +         }

              // ...
          }
      }

2. The recipe
-------------

Target repository: `symfony/recipes`_.

When the user installs your bridge, the following lines must be added automatically in the Notifier component configuration:

.. code-block:: yaml

    # config/packages/notifier.yaml
    notifier:
        chatter_transports:
            github: '%env(GITHUB_DSN)%'

You need a recipe for this.

To define one, create the ``symfony/{PACKAGE_NAME}/{VERSION}/manifest.json`` file:

.. code-block:: json

    // symfony/github-notifier/8.3/manifest.json
    {
        "add-lines": [
            {
                "file": "config/packages/notifier.yaml",
                "position": "after_target",
                "warn_if_missing": true,
                "target": "    chatter_transports:",
                "content": [
                    "        github: '%env(GITHUB_DSN)%'"
                ]
            }
        ],
        "env": {
            "#1": "Send a message or notification as a new GitHub issue.",
            "GITHUB_DSN": "github://ACCESS_TOKEN@default?repository=OWNER/NAME"
        }
    }

3. The documentation
--------------------

Your bridge is ready, you must document it.

In the code
~~~~~~~~~~~

Target repository: `symfony/symfony`_.

Write a ``README.md`` in the reStructuredText format with the following parts:

* Title,
* Introduction,
* DSN examples,
* Adding Options to a Chat Message,
* Sponsor,
* Resources.

For example:

.. code-block:: rst

    GitHub Notifier
    ===============

    Provides GitHub Issues integration for Symfony Notifier.

    DSN example
    -----------

    ```bash
    # Default host.
    GITHUB_DSN=github://ACCESS_TOKEN@default

    # Custom host and repository.
    GITHUB_DSN=github://ACCESS_TOKEN@api.custom.ghe.com?repository=OWNER/NAME
    ```

    where:
     - `ACCESS_TOKEN` is a fine-grained personal access token, or a GitHub App user or installation access token,
     - `OWNER/NAME` is the repository to create the issues in (optional when the message options set it).

    Each message creates an issue. A notification sent to the `chat/github` channel creates an issue with its subject as the title and its content as the body.

    Adding Options to a Chat Message
    --------------------------------

    With a GitHub message, you can use the `GithubOptions` class to set the fields of the issue:

    ```php
    use Symfony\Component\Notifier\Bridge\Github\GithubOptions;
    use Symfony\Component\Notifier\Message\ChatMessage;

    $chatMessage = new ChatMessage('Payment service unavailable');

    $options = new GithubOptions()->repository('acme/e-commerce');

    $chatMessage->options($options);

    $chatter->send($chatMessage);
    ```

    Sponsor
    -------

    ...

    Resources
    ---------

    ...

On the site
~~~~~~~~~~~

Target repository: `symfony/symfony-docs`_.

Update the ``notifier.rst`` file:

.. code-block:: rst

      ======================================   =====================================================================================
      Service
      ======================================   =====================================================================================

      // ...

    + `GitHub`_                                **Install**: ``composer require symfony/github-notifier`` \
    +                                          **DSN**: ``GITHUB_DSN=github://ACCESS_TOKEN@default?repository=OWNER/NAME``

      // ...

    + .. versionadded:: 8.3
    +
    +     The ``GitHub`` integration was introduced in Symfony 8.3.

.. _`symfony/symfony`: https://github.com/symfony/symfony
.. _`symfony/recipes`: https://github.com/symfony/recipes
.. _`symfony/symfony-docs`: https://github.com/symfony/symfony-docs
