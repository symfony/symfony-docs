Pushing Data to Clients Using the Mercure Protocol
==================================================

Being able to broadcast data in real-time from servers to clients is a
requirement for many modern web and mobile applications.

Creating a UI reacting live to changes made by other users
(e.g. a user changes the data currently browsed by several other users,
all UIs are instantly updated),
notifying the user when :doc:`an asynchronous job </messenger>` has been
completed or creating chat applications are among the typical use cases
requiring "push" capabilities.

Symfony provides a simple component, built on top of
`the Mercure protocol`_, specifically designed for this class of use cases.

Mercure is an open protocol designed from the start to publish updates from
server to clients. It is a modern and efficient alternative to timer-based
polling and to WebSocket.

Because it is built on top of `Server-Sent Events (SSE)`_, Mercure is supported
natively in modern browsers (old versions of Edge and IE require
`a polyfill`_) and has `high-level implementations`_ in many programming
languages.

Mercure comes with an authorization mechanism,
automatic reconnection in case of network issues
with retrieval of lost updates, a presence API,
"connection-less" push for smartphones and auto-discoverability (a supported
client can automatically discover and subscribe to updates of a given resource
thanks to a specific HTTP header).

All these features are supported in the Symfony integration.

.. tip::

    For simpler use cases with limited concurrent connections (e.g. progress
    updates, admin dashboards, or internal tools), you can use native
    Server-Sent Events directly via Symfony's ``EventStreamResponse`` class.
    See :ref:`controller-server-sent-events` for more information.

    Use Mercure when you need its advanced features like authorization,
    automatic reconnection with message recovery, broadcasting to many clients,
    or high-traffic scalability.

`In this recording`_ you can see how a Symfony web API uses Mercure
and API Platform to update, in real time, a React app and a mobile app
(React Native) generated using the API Platform client generator.

Installation
------------

Installing the Symfony Bundle
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Run this command to install the Mercure support:

.. code-block:: terminal

    $ composer require mercure

Running a Mercure Hub
~~~~~~~~~~~~~~~~~~~~~

To manage persistent connections, Mercure relies on a Hub: a dedicated server
that handles persistent SSE connections with the clients.
The Symfony app publishes the updates to the hub, which will broadcast them to
clients.

.. raw:: html

    <object data="_images/mercure/hub.svg" type="image/svg+xml"
        alt="Flow diagram showing a Symfony app communicating with the Mercure Hub using a POST request, and the Mercure Hub using SSE to communicate to the clients."
    ></object>

In production, you have to install a Mercure hub by yourself.
An official and open source (AGPL) hub based on the Caddy web server
can be downloaded as a static binary from `Mercure.rocks`_.
A Docker image, a Helm chart for Kubernetes
and a managed, High Availability Hub are also provided.

Thanks to :ref:`the Docker integration of Symfony <setup-docker>`,
:ref:`Flex <symfony-flex>` offers to install a Mercure hub for development.
Run ``docker compose up`` to start the hub if you have chosen this option.

If you use the :ref:`Symfony local web server <symfony-cli-server>`,
you must start it with the ``--no-tls`` option to prevent mixed content and
invalid TLS certificate issues:

.. code-block:: terminal

    $ symfony server:start --no-tls -d

Alternatively, start it with the ``--proxy-mercure`` option to serve the hub on
the same origin as your application, which also works with HTTPS (see
:ref:`Mercure integration of the local web server <symfony-server-mercure>`):

.. code-block:: terminal

    $ symfony server:start --proxy-mercure -d

If you use the Docker integration, a hub is already running.

Using FrankenPHP's Built-in Hub
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

`FrankenPHP`_ embeds a Mercure hub. If your application runs on FrankenPHP
with `its Mercure support`_ enabled, MercureBundle can publish updates directly
in the same process, without sending HTTP requests or generating publisher
JWTs. To do so, leave the ``url`` option empty (or leave the ``MERCURE_URL``
env var empty or undefined) and only set ``public_url``, which is the URL that
browsers use to subscribe:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mercure.yaml
        mercure:
            hubs:
                default:
                    # don't define the 'url' option
                    public_url: '%env(string:MERCURE_PUBLIC_URL)%'
                    jwt:
                        # still needed to sign the JWT of subscribers
                        # (e.g. to receive private updates)
                        secret: '%env(string:MERCURE_JWT_SECRET)%'

    .. code-block:: xml

        <!-- config/packages/mercure.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <config>
            <!-- don't define the 'url' option -->
            <hub
                name="default"
                public_url="%env(string:MERCURE_PUBLIC_URL)%"
            >
                <!-- still needed to sign the JWT of subscribers
                     (e.g. to receive private updates) -->
                <jwt secret="%env(string:MERCURE_JWT_SECRET)%"/>
            </hub>
        </config>

    .. code-block:: php

        // config/packages/mercure.php
        $container->loadFromExtension('mercure', [
            'hubs' => [
                'default' => [
                    // don't define the 'url' option
                    'public_url' => '%env(string:MERCURE_PUBLIC_URL)%',
                    'jwt' => [
                        // still needed to sign the JWT of subscribers
                        // (e.g. to receive private updates)
                        'secret' => '%env(string:MERCURE_JWT_SECRET)%',
                    ],
                ],
            ],
        ]);

Publishing in the same process only works in code run by FrankenPHP (HTTP
requests and FrankenPHP workers). Console commands (including
``messenger:consume`` and the loading of data fixtures) run in a separate PHP
CLI process, so publishing updates from them throws an exception. This also
applies to entities broadcast by Symfony UX Turbo or API Platform when a
command changes them. To publish updates from those processes, set the ``url``
option to the URL of the hub. MercureBundle will then publish all updates via
HTTP requests signed with a publisher JWT.

Configuration
-------------

The preferred way to configure MercureBundle is using
:doc:`environment variables </configuration>`.

When MercureBundle has been installed, the ``.env`` file of your project
has been updated by the Flex recipe to include the available env vars.

Also, if you are using the Docker integration with the Symfony Local Web Server,
`Symfony Docker`_ or the `API Platform distribution`_,
the proper environment variables have been automatically set.
Go directly to the next section.

Otherwise, set the URL of your hub as the value of the ``MERCURE_URL``
and ``MERCURE_PUBLIC_URL`` env vars.
Sometimes a different URL must be called by the Symfony app (usually to publish),
and the JavaScript client (usually to subscribe). It's especially common when
the Symfony app must use a local URL and the client-side JavaScript code a public one.
In this case, ``MERCURE_URL`` must contain the local URL used by the
Symfony app (e.g. ``https://mercure/.well-known/mercure``), and ``MERCURE_PUBLIC_URL``
the publicly available URL (e.g. ``https://example.com/.well-known/mercure``).

The clients must also send a `JSON Web Token`_ (JWT)
to the Mercure Hub to be authorized to publish updates and, sometimes, to subscribe.

This token must be signed with the same secret key as the one used by the Hub to verify the JWT (``!ChangeThisMercureHubJWTSecretKey!`` if you use the Docker integration).
This secret key must be stored in the ``MERCURE_JWT_SECRET`` environment variable.
MercureBundle will use it to automatically generate and sign the needed JWTs.

In addition to these environment variables,
MercureBundle provides a more advanced configuration:

* ``secret``: the key to use to sign the JWT - A key of the same size as the hash output (for instance, 256 bits for "HS256") or larger MUST be used (all other options, except ``algorithm``, ``subscribe`` and ``publish``, will be ignored)
* ``publish``: a list of topics to allow publishing to when generating the JWT (only usable when ``secret`` or ``factory`` is provided)
* ``subscribe``: a list of topics to allow subscribing to when generating the JWT (only usable when ``secret`` or ``factory`` is provided)
* ``algorithm``: The algorithm to use to sign the JWT (only usable when ``secret`` is provided)
* ``provider``: The ID of a service to call to provide the JWT (all other options will be ignored)
* ``factory``: The ID of a service to call to create the JWT (all other options, except ``subscribe`` and ``publish``, will be ignored)
* ``value``: the raw JWT to use (all other options will be ignored)

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mercure.yaml
        mercure:
            hubs:
                default:
                    url: '%env(string:MERCURE_URL)%'
                    public_url: '%env(string:MERCURE_PUBLIC_URL)%'
                    jwt:
                        secret: '%env(string:MERCURE_JWT_SECRET)%'
                        publish: ['https://example.com/foo1', 'https://example.com/foo2']
                        subscribe: ['https://example.com/bar1', 'https://example.com/bar2']
                        algorithm: 'hmac.sha256'
                        provider: 'My\Provider'
                        factory: 'My\Factory'
                        value: 'my.jwt'

    .. code-block:: xml

        <!-- config/packages/mercure.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <config>
            <hub
                name="default"
                url="%env(string:MERCURE_URL)%"
                public_url="%env(string:MERCURE_PUBLIC_URL)%"
            > <!-- public_url defaults to url -->
                <jwt
                    secret="%env(string:MERCURE_JWT_SECRET)%"
                    algorithm="hmac.sha256"
                    provider="My\Provider"
                    factory="My\Factory"
                    value="my.jwt"
                >
                    <publish>https://example.com/foo1</publish>
                    <publish>https://example.com/foo2</publish>
                    <subscribe>https://example.com/bar1</subscribe>
                    <subscribe>https://example.com/bar2</subscribe>
                </jwt>
            </hub>
        </config>

    .. code-block:: php

        // config/packages/mercure.php
        $container->loadFromExtension('mercure', [
            'hubs' => [
                'default' => [
                    'url' => '%env(string:MERCURE_URL)%',
                    'public_url' => '%env(string:MERCURE_PUBLIC_URL)%',
                    'jwt' => [
                        'secret' => '%env(string:MERCURE_JWT_SECRET)%',
                        'publish' => ['https://example.com/foo1', 'https://example.com/foo2'],
                        'subscribe' => ['https://example.com/bar1', 'https://example.com/bar2'],
                        'algorithm' => 'hmac.sha256',
                        'provider' => 'My\Provider',
                        'factory' => 'My\Factory',
                        'value' => 'my.jwt',
                    ],
                ],
            ],
        ]);

.. tip::

    The JWT payload must contain at least the following structure for the client to be allowed to
    publish:

    .. code-block:: json

        {
            "mercure": {
                "publish": ["*"]
            }
        }

    The jwt.io website is a convenient way to create and sign JWTs, check out this `example JWT`_.
    Make sure to set your secret key properly at the bottom of the right panel of the form!

Switching to the Mercure 1.0 Protocol
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``symfony/mercure-bundle`` 0.5 and later can also speak version 1.0 of the
Mercure protocol, and 0.6 uses it by default. This requires the following
versions:

==========================  ==================================
Package                     Constraint for 1.0
==========================  ==================================
``symfony/mercure-bundle``  ``>=0.5``
``symfony/mercure``         ``^0.8`` (pulled in by the bundle)
PHP                         ``>=8.2``
Symfony components          ``^6.4 | ^7.3 | ^8.0``
Mercure hub                 ``v1.0.0`` or later
==========================  ==================================

The protocol version is configured per hub with the ``protocol_version``
option. It defaults to ``1.0`` since MercureBundle 0.6, and to ``0.x`` in 0.5.
A 1.0 hub rejects legacy ``mercure``-claim tokens with a ``401 invalid_token``
error:

.. code-block:: yaml

    mercure:
        hubs:
            default:
                url: '%env(MERCURE_URL)%'
                public_url: '%env(MERCURE_PUBLIC_URL)%'
                # the default since MercureBundle 0.6,
                # set it to '0.x' to talk to a 0.x hub
                protocol_version: '1.0'
                jwt:
                    secret: '%env(MERCURE_JWT_SECRET)%'
                    publish: ['*']
                    claims:
                        iss: '%env(MERCURE_JWT_ISSUER)%'
                        sub: 'my-app'
                        client_id: 'my-app'

While migrating, the ``protocol_version_compatibility 8`` directive lets a 1.0
hub accept the legacy tokens too.

``protocol_version`` drives three things: the shape of the claims built from
``jwt.secret``, the default value of ``cookie_name``, and how the
``mercure()`` Twig function interprets matcher-typed topics.

Claims Required by the 1.0 Protocol
...................................

`RFC 9068`_ access tokens must carry an ``iss``, ``sub`` and ``client_id``
claim. Because of this, when ``protocol_version`` is set to ``'1.0'`` and
either ``jwt.secret`` or ``jwt.jwks_uri`` is used, ``jwt.claims`` must define
all three or the container fails to compile with the following error:

.. code-block:: text

    The ``mercure.hubs.default.jwt.claims`` option must define the ``iss``, ``sub``, ``client_id`` claim(s):
    they are required by RFC 9068 access tokens when ``protocol_version`` is ``1.0`` and
    ``jwt.secret`` or ``jwt.jwks_uri`` is used.

``iss`` must match one of the trusted issuers the hub declares. ``sub`` and
``client_id`` identify your application; the hub doesn't check their values,
but it does require them to be present.

This requirement doesn't apply when using ``jwt.value``, ``jwt.provider`` or a
custom ``jwt.factory`` - if you mint tokens yourself, their shape is yours to
get right.

How the ``aud`` Claim is Filled In
..................................

``aud`` is exempt from the requirement above: when ``jwt.claims.aud`` is
unset, the bundle defaults it to the hub's ``public_url``, falling back to
``url``. Since MercureBundle 0.6.1, publisher tokens, which never reach
browsers, also carry ``url``, where they are sent.

A 1.0 hub derives its expected audience from the request it receives, so with
0.6.1 this works when the app publishes through an internal ``url`` (e.g.
``http://mercure/.well-known/mercure``) while browsers subscribe through the
public one. If the hub pins its ``resource_identifier``, pin it to the public
URL.

Signing Keys From a JWKS Endpoint
.................................

``jwt.jwks_uri`` fetches the signing key from a JSON Web Key Set instead of
using a shared secret. Signing requires the private key, so serve this set
from a protected endpoint, never from a public ``jwks.json``. It requires
``protocol_version: '1.0'`` and the ``web-token/jwt-library`` package:

.. code-block:: terminal

    $ composer require web-token/jwt-library

.. code-block:: yaml

    mercure:
        hubs:
            default:
                url: '%env(MERCURE_URL)%'
                protocol_version: '1.0'
                jwt:
                    # a protected endpoint holding the private key
                    jwks_uri: '%env(MERCURE_SIGNING_JWKS_URI)%'
                    key_id: 'publisher-2026' # required when the set holds several matching keys
                    algorithm: 'RS256'
                    claims:
                        iss: 'https://auth.example.com'
                        sub: 'my-app'
                        client_id: 'my-app'

``jwt.secret`` and ``jwt.jwks_uri`` are mutually exclusive. Give the hub the
matching public keys, for instance through an issuer's ``jwks_uri``.

The ``algorithm`` Option Has Two Spellings
..........................................

``jwt.algorithm`` has no single default, because the two token factories
name algorithms differently:

================  ===================  ===============================================  ===============
With              Factory              Names                                            Default
================  ===================  ===============================================  ===============
``jwt.secret``    ``LcobucciFactory``  ``hmac.sha256``, ``hmac.sha384``, ...            ``hmac.sha256``
``jwt.jwks_uri``  ``WebTokenFactory``  JWA names: ``HS256``, ``RS256``, ``PS256``, ...  ``HS256``
================  ===================  ===============================================  ===============

Carrying an algorithm across from ``secret`` to ``jwks_uri`` without renaming
it is a common mistake.

Cookie Name
...........

``cookie_name`` defaults to a value computed from ``protocol_version``:
``mercureAuthorization`` on ``0.x``, ``__Secure-mercure_access_token`` on
``1.0``. The ``__Secure-`` prefix requires HTTPS, so since MercureBundle 0.6,
the 1.0 default is ``mercure_access_token`` when ``kernel.debug`` is enabled,
matching the hub's ``playground`` directive. If you serve plain HTTP outside
of debug mode, use a prefix-less name on **both** sides: the ``cookie_name``
option in the bundle and the equivalent setting on the hub.

.. seealso::

    See the `Mercure 1.0 upgrade guide`_ for the full protocol migration,
    including tokens minted by hand and subscriber-side changes.

Basic Usage
-----------

Publishing
~~~~~~~~~~

The Mercure Component provides an ``Update`` value object representing
the update to publish. It also provides a ``Publisher`` service to dispatch
updates to the Hub.

The ``Publisher`` service can be injected using the
:doc:`autowiring </service_container/autowiring>` in any other
service, including controllers::

    // src/Controller/PublishController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Mercure\HubInterface;
    use Symfony\Component\Mercure\Update;

    class PublishController extends AbstractController
    {
        public function publish(HubInterface $hub): Response
        {
            $update = new Update(
                'https://example.com/books/1',
                json_encode(['status' => 'OutOfStock'])
            );

            $hub->publish($update);

            return new Response('published!');
        }
    }

The first parameter to pass to the ``Update`` constructor is
the **topic** being updated. This topic should be an `IRI`_
(Internationalized Resource Identifier, RFC 3987): a unique identifier
of the resource being dispatched.

Usually, this parameter contains the original URL of the resource
transmitted to the client, but it can be any string or `IRI`_,
and it doesn't have to be a URL that exists (similarly to XML namespaces).

The second parameter of the constructor is the content of the update.
It can be anything, stored in any format.
However, serializing the resource in a hypermedia format such as JSON-LD,
Atom, HTML or XML is recommended.

Subscribing
~~~~~~~~~~~

Subscribing to updates in JavaScript from a Twig template looks like this:

.. code-block:: html+twig

    <script>
    const eventSource = new EventSource("{{ mercure('https://example.com/books/1')|escape('js') }}");
    eventSource.onmessage = event => {
        // Will be called every time an update is published by the server
        console.log(JSON.parse(event.data));
    }
    </script>

The ``mercure()`` Twig function generates the URL of the Mercure hub
according to the configuration. The URL includes the ``topic`` query
parameters corresponding to the topics passed as the first argument.

If you want to access this URL from an external JavaScript file, generate the
URL in a dedicated HTML element:

.. code-block:: html+twig

    <script type="application/json" id="mercure-url">
    {{ mercure('https://example.com/books/1')|json_encode(constant('JSON_UNESCAPED_SLASHES') b-or constant('JSON_HEX_TAG'))|raw }}
    </script>

    <!-- with Stimulus -->
    <div {{ stimulus_controller('my-controller', {
        mercureUrl: mercure('https://example.com/books/1'),
    }) }}>

Then retrieve it from your JS file:

.. code-block:: javascript

    const url = JSON.parse(document.getElementById("mercure-url").textContent);
    const eventSource = new EventSource(url);
    // ...

    // with Stimulus
    this.eventSource = new EventSource(this.mercureUrlValue);

Mercure also allows subscribing to several topics,
and using URI Templates or the special value ``*`` (matched by all topics)
as patterns:

.. code-block:: html+twig

    <script>
    {# Subscribe to updates of several Book resources and to all Review resources matching the given pattern #}
    const eventSource = new EventSource("{{ mercure([
        'https://example.com/books/1',
        'https://example.com/books/2',
        'https://example.com/reviews/{id}'
    ])|escape('js') }}");

    eventSource.onmessage = event => {
        console.log(JSON.parse(event.data));
    }
    </script>

However, on the client side (i.e. in JavaScript's ``EventSource``), there is no
built-in way to know which topic a certain message originates from. If this (or
any other meta information) is important to you, you need to include it in the
message's data (e.g. by adding a key to the JSON, or a ``data-*`` attribute to
the HTML).

.. tip::

    Test if a URI Template matches a URL using `the online debugger`_

.. tip::

    Google Chrome features a practical UI to display the received events:

    .. image:: /_images/mercure/chrome.png
        :alt: The Chrome DevTools showing the EventStream tab containing information about each SSE event.

    In DevTools, select the "Network" tab, then click on the request to the Mercure hub, then on the "EventStream" sub-tab.

Discovery
---------

The Mercure protocol comes with a discovery mechanism.
To use it, the Symfony application must expose the URL of the Mercure Hub
in a ``Link`` HTTP header.

.. raw:: html

    <object data="_images/mercure/discovery.svg" type="image/svg+xml"
        alt="Flow diagram showing the Link response header set by the Symfony app to respond to an API request for a book with ID 1."
    ></object>

You can create ``Link`` headers with the ``Discovery`` helper class
(internally, it uses the :doc:`WebLink Component </web_link>`)::

    // src/Controller/DiscoverController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\JsonResponse;
    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\Mercure\Discovery;

    class DiscoverController extends AbstractController
    {
        public function discover(Request $request, Discovery $discovery): JsonResponse
        {
            // Link: <https://hub.example.com/.well-known/mercure>; rel="mercure"
            $discovery->addLink($request);

            return $this->json([
                '@id' => '/books/1',
                'availability' => 'https://schema.org/InStock',
            ]);
        }
    }

Then, this header can be parsed client-side to find the URL of the Hub,
and to subscribe to it:

.. code-block:: javascript

    // Fetch the original resource served by the Symfony web API
    fetch('/books/1') // Has Link: <https://hub.example.com/.well-known/mercure>; rel="mercure"
        .then(response => {
            // Extract the hub URL from the Link header
            const hubUrl = response.headers.get('Link').match(/<([^>]+)>;\s+rel=(?:mercure|"[^"]*mercure[^"]*")/)[1];

            // Append the topic(s) to subscribe as query parameter
            const hub = new URL(hubUrl, window.origin);
            hub.searchParams.append('topic', 'https://example.com/books/{id}');

            // Subscribe to updates
            const eventSource = new EventSource(hub);
            eventSource.onmessage = event => console.log(event.data);
        });

Authorization
-------------

Mercure also allows dispatching updates only to authorized clients.
To do so, mark the update as **private** by setting the third parameter
of the ``Update`` constructor to ``true``::

    // src/Controller/Publish.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Mercure\Update;

    class PublishController extends AbstractController
    {
        public function publish(HubInterface $hub): Response
        {
            $update = new Update(
                'https://example.com/books/1',
                json_encode(['status' => 'OutOfStock']),
                true // private
            );

            // Publisher's JWT must contain this topic, a URI template it matches or * in mercure.publish or you'll get a 401
            // Subscriber's JWT must contain this topic, a URI template it matches or * in mercure.subscribe to receive the update
            $hub->publish($update);

            return new Response('private update published!');
        }
    }

To subscribe to private updates, subscribers must provide the Hub
with a JWT containing a topic selector matching the topic of the update.

To provide this JWT, the subscriber can use a cookie,
or an ``Authorization`` HTTP header.

Cookies can be set automatically by Symfony by passing the appropriate options
to the ``mercure()`` Twig function. Cookies set by Symfony are automatically
passed by the browsers to the Mercure hub if the ``withCredentials`` attribute
of the ``EventSource`` class is set to ``true``. Then, the Hub verifies the
validity of the provided JWT, and extracts the topic selectors from it.

.. code-block:: html+twig

    <script>
    const eventSource = new EventSource("{{ mercure('https://example.com/books/1', { subscribe: 'https://example.com/books/1' })|escape('js') }}", {
        withCredentials: true
    });
    </script>

The supported options are:

* ``subscribe``: the list of topic selectors to include in the ``mercure.subscribe`` claim of the JWT
* ``publish``: the list of topic selectors to include in the ``mercure.publish`` claim of the JWT
* ``additionalClaims``: extra claims to include in the JWT (expiration date, token ID...)

Using cookies is the most secure and preferred way when the client is a web
browser. If the client is not a web browser, then using an authorization header
is the recommended option.

.. warning::

    To use the cookie authentication method, the Symfony app and the Hub
    must be served from the same domain (they can use different subdomains).

.. tip::

    The native implementation of EventSource doesn't allow specifying headers.
    For example, authorization using a Bearer token. In order to achieve that, use `a polyfill`_.

    .. code-block:: html+twig

        <script>
        const es = new EventSourcePolyfill("{{ mercure('https://example.com/books/1') }}", {
            headers: {
                'Authorization': 'Bearer ' + token,
            }
        });
        </script>

Programmatically Setting The Cookie
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Sometimes, it can be convenient to set the authorization cookie from your code
instead of using the Twig function. MercureBundle provides a convenient service,
``Authorization``, to do so.

In the following example controller, the added cookie contains a JWT, itself
containing the appropriate topic selector.

And here is the controller::

    // src/Controller/DiscoverController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\JsonResponse;
    use Symfony\Component\HttpFoundation\Request;
    use Symfony\Component\Mercure\Authorization;
    use Symfony\Component\Mercure\Discovery;

    class DiscoverController extends AbstractController
    {
        public function publish(Request $request, Discovery $discovery, Authorization $authorization): JsonResponse
        {
            $discovery->addLink($request);
            $authorization->setCookie($request, ['https://example.com/books/1']);

            return $this->json([
                '@id' => '/demo/books/1',
                'availability' => 'https://schema.org/InStock'
            ]);
        }
    }

.. tip::

    You cannot use the ``mercure()`` helper and the ``setCookie()``
    method at the same time (it would set the cookie twice on a single request). Choose
    either one method or the other.

Programmatically Generating The JWT Used to Publish
---------------------------------------------------

Instead of directly storing a JWT in the configuration,
you can create a token provider that will return the token used by
the ``HubInterface`` object::

    // src/Mercure/MyTokenProvider.php
    namespace App\Mercure;

    use Symfony\Component\Mercure\Jwt\TokenProviderInterface;

    final class MyTokenProvider implements TokenProviderInterface
    {
        public function getJwt(): string
        {
            return 'the-JWT';
        }
    }

Then, reference this service in the bundle configuration:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mercure.yaml
        mercure:
            hubs:
                default:
                    url: https://mercure-hub.example.com/.well-known/mercure
                    jwt:
                        provider: App\Mercure\MyTokenProvider

    .. code-block:: xml

        <!-- config/packages/mercure.xml -->
        <?xml version="1.0" encoding="UTF-8" ?>
        <config>
            <hub
                name="default"
                url="https://mercure-hub.example.com/.well-known/mercure"
            >
                <jwt provider="App\Mercure\MyTokenProvider"/>
            </hub>
        </config>

    .. code-block:: php

        // config/packages/mercure.php
        use App\Mercure\MyJwtProvider;

        $container->loadFromExtension('mercure', [
            'hubs' => [
                'default' => [
                    'url' => 'https://mercure-hub.example.com/.well-known/mercure',
                    'jwt' => [
                        'provider' => MyJwtProvider::class,
                    ],
                ],
            ],
        ]);

This method is especially convenient when using tokens that have an expiration
date and can be refreshed programmatically.

Web APIs
--------

When creating a web API, it's convenient to be able to instantly push
new versions of the resources to all connected devices, and to update
their views.

API Platform can use the Mercure Component to dispatch updates automatically,
every time an API resource is created, modified or deleted.

Start by installing the library using its official recipe:

.. code-block:: terminal

    $ composer require api

Then, creating the following entity is enough to get a fully-featured
hypermedia API, and automatic update broadcasting through the Mercure hub::

    // src/Entity/Book.php
    namespace App\Entity;

    use ApiPlatform\Metadata\ApiResource;
    use Doctrine\ORM\Mapping as ORM;

    #[ApiResource(mercure: true)]
    #[ORM\Entity]
    class Book
    {
        #[ORM\Id]
        #[ORM\Column]
        public string $name = '';

        #[ORM\Column]
        public string $status = '';
    }

As shown `in this recording`_, the API Platform Client Generator also
allows you to generate complete React and React Native applications from this API.
These applications will render the content of Mercure updates in real-time.

Check out `the dedicated API Platform documentation`_ to learn more about
its Mercure support.

Testing
-------

During unit testing it's usually not needed to send updates to Mercure.

You can instead use the ``MockHub`` class::

    // tests/Unit/Controller/FunctionalTest.php
    namespace App\Tests\Unit\Controller;

    use App\Controller\MessageController;
    use Symfony\Component\Mercure\HubInterface;
    use Symfony\Component\Mercure\JWT\StaticTokenProvider;
    use Symfony\Component\Mercure\MockHub;
    use Symfony\Component\Mercure\Update;

    class MessageControllerTest extends TestCase
    {
        public function testPublishing(): void
        {
            $hub = new MockHub('https://internal/.well-known/mercure', new StaticTokenProvider('foo'), function(Update $update): string {
                // $this->assertTrue($update->isPrivate());

                return 'id';
            });

            $controller = new MessageController($hub);

            // ...
        }
    }

For functional testing, you can instead create a stub of the Hub::

    // tests/Functional/Stub/HubStub.php
    namespace App\Tests\Functional\Stub;

    use Symfony\Component\Mercure\HubInterface;
    use Symfony\Component\Mercure\Update;

    class HubStub implements HubInterface
    {
        public function publish(Update $update): string
        {
            return 'id';
        }

        // implement the rest of the HubInterface methods here
    }

Use ``HubStub`` to replace the default hub service so no updates are actually
sent:

.. code-block:: yaml

    # config/services_test.yaml
    services:
        mercure.hub.default:
            class: App\Tests\Functional\Stub\HubStub

As MercureBundle supports multiple hubs, you may have to replace
the other service definitions accordingly.

.. tip::

    Symfony Panther has `a feature to test applications using Mercure`_.

Debugging
---------

MercureBundle is shipped with a debug panel. Install the Debug pack to
enable it:

.. code-block:: terminal

    $ composer require --dev symfony/debug-pack

.. image:: /_images/mercure/panel.png
    :alt: The Mercure panel of the Symfony Profiler, showing information like time, memory, topics and data of each message sent by Mercure.
    :class: with-browser

The Mercure hub itself provides a debug tool that can be enabled and is
available at ``/.well-known/mercure/ui/``.

Async Dispatching
-----------------

.. tip::

    Async dispatching is discouraged. Most Mercure hubs already
    handle publications asynchronously and using Messenger is
    usually not necessary.

Instead of calling the ``Publisher`` service directly, you can also let Symfony
dispatch the updates asynchronously thanks to the provided integration with
the Messenger component.

First, be sure :doc:`to install the Messenger component </messenger>`
and to properly configure a transport and :ref:`route <messenger-routing>` the
``Update`` class to it (if you don't, the handler will be called
synchronously).

Then, dispatch the Mercure ``Update`` to the Messenger's Message Bus;
it will be handled automatically::

    // src/Controller/PublishController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Mercure\Update;
    use Symfony\Component\Messenger\MessageBusInterface;

    class PublishController extends AbstractController
    {
        public function publish(MessageBusInterface $bus): Response
        {
            $update = new Update(
                'https://example.com/books/1',
                json_encode(['status' => 'OutOfStock'])
            );

            // Sync, or async (Doctrine, RabbitMQ, Kafka...)
            $bus->dispatch($update);

            return new Response('published!');
        }
    }

Going Further
-------------

* The Mercure protocol is also supported by :doc:`the Notifier component </notifier>`.
  Use it to send push notifications to web browsers.
* `Symfony UX Turbo`_ is a library using Mercure to provide the same experience
  as with Single Page Applications but without having to write a single line of JavaScript!

.. _`the Mercure protocol`: https://mercure.rocks/spec
.. _`Server-Sent Events (SSE)`: https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events
.. _`a polyfill`: https://github.com/Yaffle/EventSource
.. _`high-level implementations`: https://mercure.rocks/docs/ecosystem/awesome
.. _`In this recording`: https://www.youtube.com/watch?v=UI1l0JOjLeI
.. _`Mercure.rocks`: https://mercure.rocks
.. _`FrankenPHP`: https://frankenphp.dev
.. _`its Mercure support`: https://frankenphp.dev/docs/mercure/
.. _`Symfony Docker`: https://github.com/dunglas/symfony-docker/
.. _`API Platform distribution`: https://api-platform.com/docs/distribution/
.. _`JSON Web Token`: https://tools.ietf.org/html/rfc7519
.. _`example JWT`: https://jwt.io/#debugger-io?token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJtZXJjdXJlIjp7InB1Ymxpc2giOlsiKiJdfX0.iHLdpAEjX4BqCsHJEegxRmO-Y6sMxXwNATrQyRNt3GY
.. _`IRI`: https://tools.ietf.org/html/rfc3987
.. _`the dedicated API Platform documentation`: https://api-platform.com/docs/core/mercure/
.. _`the online debugger`: https://uri-template-tester.mercure.rocks
.. _`a feature to test applications using Mercure`: https://github.com/symfony/panther#creating-isolated-browsers-to-test-apps-using-mercure-or-websocket
.. _`Symfony UX Turbo`: https://github.com/symfony/ux-turbo
.. _`RFC 9068`: https://www.rfc-editor.org/rfc/rfc9068
.. _`Mercure 1.0 upgrade guide`: https://github.com/dunglas/mercure/blob/main/docs/UPGRADE.md
