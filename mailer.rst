Sending Emails with Mailer
==========================

Installation
------------

Symfony's Mailer component provides a *powerful* system for creating and sending
emails - complete with support for multipart messages, Twig integration, CSS
inlining, file attachments and a lot more. Install it with:

.. code-block:: terminal

    $ composer require symfony/mailer

This command also installs the Mime component, which creates the email messages
and provides :doc:`utilities to work with MIME types </mime_types>`.

.. _mailer-transport-setup:

Transport Setup
---------------

Emails are delivered via a "transport". By default, you can deliver emails
over SMTP by configuring the DSN in your ``.env`` file (the ``user``,
``pass`` and ``port`` parameters are optional):

.. code-block:: env

    # .env
    MAILER_DSN=smtp://user:pass@smtp.example.com:port

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        framework:
            mailer:
                dsn: '%env(MAILER_DSN)%'

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'mailer' => [
                    'dsn' => env('MAILER_DSN'),
                ],
            ],
        ]);

.. warning::

    If the username, password or host contains any character considered special in a
    URI (such as ``: / ? # [ ] @ ! $ & ' ( ) * + , ; =``), you must
    encode them. See `RFC 3986`_ for the full list of reserved characters or use the
    :phpfunction:`urlencode` function to encode them.

Using Built-in Transports
~~~~~~~~~~~~~~~~~~~~~~~~~

============  ========================================  ==============================================================
DSN protocol  Example                                   Description
============  ========================================  ==============================================================
smtp          ``smtp://user:pass@smtp.example.com:25``  Mailer uses an SMTP server to send emails
sendmail      ``sendmail://default``                    Mailer uses the local sendmail binary to send emails
native        ``native://default``                      Mailer uses the sendmail binary and options configured
                                                        in the ``sendmail_path`` setting of ``php.ini``. On Windows
                                                        hosts, Mailer falls back to ``smtp`` and ``smtp_port``
                                                        ``php.ini`` settings when ``sendmail_path`` is not configured.
============  ========================================  ==============================================================

.. warning::

    When using ``native://default``, if ``php.ini`` uses the ``sendmail -t``
    command, you won't have error reporting and ``Bcc`` headers won't be removed.
    It's highly recommended to NOT use ``native://default`` as you cannot control
    how sendmail is configured (prefer using ``sendmail://default`` if possible).

.. _mailer_3rd_party_transport:

Using a 3rd Party Transport
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Instead of using your own SMTP server or sendmail binary, you can send emails
via a third-party provider:

===================== =================================================== ===============
Service               Install with                                        Webhook support
===================== =================================================== ===============
`AhaSend`_            ``composer require symfony/aha-send-mailer``        yes
`Amazon SES`_         ``composer require symfony/amazon-mailer``
`Azure`_              ``composer require symfony/azure-mailer``
`Brevo`_              ``composer require symfony/brevo-mailer``           yes
`Cloudflare`_         ``composer require symfony/cloudflare-mailer``
`Infobip`_            ``composer require symfony/infobip-mailer``
`Mailgun`_            ``composer require symfony/mailgun-mailer``         yes
`Mailjet`_            ``composer require symfony/mailjet-mailer``         yes
`MailKite`_           ``composer require symfony/mail-kite-mailer``
`Mailomat`_           ``composer require symfony/mailomat-mailer``        yes
`MailPace`_           ``composer require symfony/mail-pace-mailer``
`MailerSend`_         ``composer require symfony/mailer-send-mailer``     yes
`Mailtrap`_           ``composer require symfony/mailtrap-mailer``        yes
`Mandrill`_           ``composer require symfony/mailchimp-mailer``       yes
`Microsoft Graph`_    ``composer require symfony/microsoft-graph-mailer``
`Postal`_             ``composer require symfony/postal-mailer``
`Postmark`_           ``composer require symfony/postmark-mailer``        yes
`PufferPost`_         ``composer require symfony/puffer-post-mailer``
`Resend`_             ``composer require symfony/resend-mailer``          yes
`Scaleway`_           ``composer require symfony/scaleway-mailer``        yes
`SendGrid`_           ``composer require symfony/sendgrid-mailer``        yes
`SendPulse`_          ``composer require symfony/sendpulse-mailer``
`Sweego`_             ``composer require symfony/sweego-mailer``          yes
`TurboSMTP`_          ``composer require symfony/turbo-smtp-mailer``      yes
`Zoho CPaaS`_         ``composer require symfony/zoho-cpaas-mailer``
===================== =================================================== ===============

.. versionadded:: 8.2

    The ``MailKite``, ``PufferPost``, ``TurboSMTP``, ``Cloudflare`` and
    ``Zoho CPaaS`` integrations were introduced in Symfony 8.2.
    Webhook support for ``Scaleway`` was also introduced in Symfony 8.2.

.. versionadded:: 8.3

    The ``SendPulse`` integration was introduced in Symfony 8.3.

.. note::

    As a convenience, Symfony also provides support for Gmail (``composer
    require symfony/google-mailer``), but this should not be used in
    production. In development, you should probably use an :ref:`email catcher
    <mail-catcher>` instead. Note that most supported providers also offer a
    free tier.

Each library includes a :ref:`Symfony Flex recipe <symfony-flex>` that will add
a configuration example to your ``.env`` file. For example, suppose you want to
use SendGrid. First, install it:

.. code-block:: terminal

    $ composer require symfony/sendgrid-mailer

You'll now have a new line in your ``.env`` file that you can uncomment:

.. code-block:: env

    # .env
    MAILER_DSN=sendgrid://KEY@default

The ``MAILER_DSN`` isn't a *real* address: it's a convenient format that
leaves most of the configuration work to Mailer. The ``sendgrid`` scheme
activates the SendGrid provider that you installed, which knows all about
how to deliver messages via SendGrid. The *only* part you need to change is the
``KEY`` placeholder.

Each provider has different environment variables that the Mailer uses to
configure the *actual* protocol, address and authentication for delivery. Some
also have options that can be configured with query parameters at the end of the
``MAILER_DSN`` - like ``?region=`` for Amazon SES, Mailgun or Scaleway. Some providers support
sending via ``http``, ``api`` or ``smtp``. Symfony chooses the best available
transport, but you can force it to use a specific one:

.. code-block:: env

    # .env
    # force the use of SMTP instead of HTTP (which is the default)
    MAILER_DSN=sendgrid+smtp://$SENDGRID_KEY@default

This table shows the full list of available DSN formats for each
third-party provider:

+------------------------+-------------------------------------------------------------------------------------------+
| Provider               | Formats                                                                                   |
+========================+===========================================================================================+
| `AhaSend`_             | - SMTP ``ahasend+smtp://USERNAME:PASSWORD@default``                                       |
|                        | - HTTP n/a                                                                                |
|                        | - API ``ahasend+api://KEY:ACCOUNT_ID@default``                                            |
|                        | - API (legacy v1, deprecated) ``ahasend+api://KEY@default``                               |
+------------------------+-------------------------------------------------------------------------------------------+
| `Amazon SES`_          | - SMTP ``ses+smtp://USERNAME:PASSWORD@default:PORT``                                      |
|                        | - HTTP ``ses+https://ACCESS_KEY:SECRET_KEY@default``                                      |
|                        | - API ``ses+api://ACCESS_KEY:SECRET_KEY@default``                                         |
+------------------------+-------------------------------------------------------------------------------------------+
| `Azure`_               | - SMTP n/a                                                                                |
|                        | - HTTP n/a                                                                                |
|                        | - API ``azure+api://ACS_RESOURCE_NAME:KEY@default``                                       |
+------------------------+-------------------------------------------------------------------------------------------+
| `Brevo`_               | - SMTP ``brevo+smtp://USERNAME:PASSWORD@default:PORT``                                    |
|                        | - HTTP n/a                                                                                |
|                        | - API ``brevo+api://KEY@default``                                                         |
+------------------------+-------------------------------------------------------------------------------------------+
| `Cloudflare`_          | - SMTP ``cloudflare+smtp://api_token:API_TOKEN@default``                                  |
|                        | - HTTP n/a                                                                                |
|                        | - API ``cloudflare+api://ACCOUNT_ID:API_TOKEN@default``                                   |
+------------------------+-------------------------------------------------------------------------------------------+
| `Google Gmail`_        | - SMTP ``gmail+smtp://USERNAME:APP-PASSWORD@default``                                     |
|                        | - HTTP n/a                                                                                |
|                        | - API ``gmail+api://SERVICE-ACCOUNT:PRIVATE-KEY@default?user=USER-EMAIL``                 |
+------------------------+-------------------------------------------------------------------------------------------+
| `Infobip`_             | - SMTP ``infobip+smtp://KEY@default``                                                     |
|                        | - HTTP n/a                                                                                |
|                        | - API ``infobip+api://KEY@BASE_URL``                                                      |
+------------------------+-------------------------------------------------------------------------------------------+
| `Mandrill`_            | - SMTP ``mandrill+smtp://USERNAME:PASSWORD@default``                                      |
|                        | - HTTP ``mandrill+https://KEY@default``                                                   |
|                        | - API ``mandrill+api://KEY@default``                                                      |
+------------------------+-------------------------------------------------------------------------------------------+
| `MailerSend`_          | - SMTP ``mailersend+smtp://USERNAME:PASSWORD@default``                                    |
|                        | - HTTP n/a                                                                                |
|                        | - API ``mailersend+api://KEY@default``                                                    |
+------------------------+-------------------------------------------------------------------------------------------+
| `Mailgun`_             | - SMTP ``mailgun+smtp://USERNAME:PASSWORD@default``                                       |
|                        | - HTTP ``mailgun+https://KEY:DOMAIN@default``                                             |
|                        | - API ``mailgun+api://KEY:DOMAIN@default``                                                |
+------------------------+-------------------------------------------------------------------------------------------+
| `Mailjet`_             | - SMTP ``mailjet+smtp://ACCESS_KEY:SECRET_KEY@default``                                   |
|                        | - HTTP n/a                                                                                |
|                        | - API ``mailjet+api://ACCESS_KEY:SECRET_KEY@default``                                     |
+------------------------+-------------------------------------------------------------------------------------------+
| `MailKite`_            | - SMTP ``mailkite+smtp://KEY@default``                                                    |
|                        | - HTTP n/a                                                                                |
|                        | - API ``mailkite+api://KEY@default``                                                      |
+------------------------+-------------------------------------------------------------------------------------------+
| `Mailomat`_            | - SMTP ``mailomat+smtp://USERNAME:PASSWORD@default``                                      |
|                        | - HTTP n/a                                                                                |
|                        | - API ``mailomat+api://KEY@default``                                                      |
+------------------------+-------------------------------------------------------------------------------------------+
| `MailPace`_            | - SMTP ``mailpace+smtp://API_TOKEN@default``                                              |
|                        | - HTTP n/a                                                                                |
|                        | - API ``mailpace+api://API_TOKEN@default``                                                |
+------------------------+-------------------------------------------------------------------------------------------+
| `Mailtrap`_            | - SMTP ``mailtrap+smtp://PASSWORD@default``                                               |
|                        | - HTTP n/a                                                                                |
|                        | - API (Live) ``mailtrap+api://API_TOKEN@default``                                         |
|                        | - API (Sandbox) ``mailtrap+sandbox://API_TOKEN@default/?inboxId=INBOX_ID``                |
+------------------------+-------------------------------------------------------------------------------------------+
| `Microsoft Graph`_     | - SMTP n/a                                                                                |
|                        | - HTTP n/a                                                                                |
|                        | - API ``microsoftgraph+api://CLIENT_APP_ID:CLIENT_APP_SECRET@default?tenantId=TENANT_ID`` |
+------------------------+-------------------------------------------------------------------------------------------+
| `Postal`_              | - SMTP n/a                                                                                |
|                        | - HTTP n/a                                                                                |
|                        | - API ``postal+api://API_KEY@BASE_URL``                                                   |
+------------------------+-------------------------------------------------------------------------------------------+
| `Postmark`_            | - SMTP ``postmark+smtp://ID@default``                                                     |
|                        | - HTTP n/a                                                                                |
|                        | - API ``postmark+api://KEY@default``                                                      |
+------------------------+-------------------------------------------------------------------------------------------+
| `PufferPost`_          | - SMTP n/a                                                                                |
|                        | - HTTP n/a                                                                                |
|                        | - API ``pufferpost+api://KEY@default``                                                    |
+------------------------+-------------------------------------------------------------------------------------------+
| `Resend`_              | - SMTP ``resend+smtp://resend:API_KEY@default``                                           |
|                        | - HTTP n/a                                                                                |
|                        | - API ``resend+api://API_KEY@default``                                                    |
+------------------------+-------------------------------------------------------------------------------------------+
| `Scaleway`_            | - SMTP ``scaleway+smtp://PROJECT_ID:API_KEY@default``                                     |
|                        | - HTTP n/a                                                                                |
|                        | - API ``scaleway+api://PROJECT_ID:API_KEY@default``                                       |
+------------------------+-------------------------------------------------------------------------------------------+
| `Sendgrid`_            | - SMTP ``sendgrid+smtp://KEY@default``                                                    |
|                        | - HTTP n/a                                                                                |
|                        | - API ``sendgrid+api://KEY@default``                                                      |
+------------------------+-------------------------------------------------------------------------------------------+
| `SendPulse`_           | - SMTP ``sendpulse+smtp://USERNAME:PASSWORD@default``                                     |
|                        | - HTTP n/a                                                                                |
|                        | - API ``sendpulse+api://API_KEY@default``                                                 |
+------------------------+-------------------------------------------------------------------------------------------+
| `Sweego`_              | - SMTP ``sweego+smtp://LOGIN:PASSWORD@HOST:PORT``                                         |
|                        | - HTTP n/a                                                                                |
|                        | - API ``sweego+api://API_KEY@default``                                                    |
+------------------------+-------------------------------------------------------------------------------------------+
| `TurboSMTP`_           | - SMTP ``turbosmtp+smtp://KEY:SECRET@default``                                            |
|                        | - HTTP n/a                                                                                |
|                        | - API ``turbosmtp+api://KEY:SECRET@default``                                              |
+------------------------+-------------------------------------------------------------------------------------------+
| `Zoho CPaaS`_          | - SMTP ``zohocpaas+smtp://USERNAME:PASSWORD@default``                                     |
|                        | - SMTP (implicit TLS) ``zohocpaas+smtps://USERNAME:PASSWORD@default``                     |
|                        | - HTTP n/a                                                                                |
|                        | - API ``zohocpaas+api://API_KEY@default``                                                 |
+------------------------+-------------------------------------------------------------------------------------------+

.. versionadded:: 8.2

    The option to define the port in the Brevo Mailer SMTP DSN was introduced
    in Symfony 8.2.

.. versionadded:: 8.2

    Support for the AhaSend v2 API was introduced in Symfony 8.2. Add your
    account ID to the DSN to use it.

.. warning::

    If your credentials contain special characters, you must URL-encode them.
    For example, the DSN ``ses+smtp://ABC1234:abc+12/345@default`` should be
    configured as ``ses+smtp://ABC1234:abc%2B12%2F345@default``.

.. warning::

    If you want to use the ``ses+smtp`` transport together with :doc:`Messenger </messenger>`
    to :ref:`send messages in the background <mailer-sending-messages-async>`,
    you need to add the ``ping_threshold`` parameter to your ``MAILER_DSN`` with
    a value lower than ``10``: ``ses+smtp://USERNAME:PASSWORD@default?ping_threshold=9``

.. note::

    When using SMTP, the default timeout for sending a message before throwing an
    exception is the value defined in the `default_socket_timeout`_ PHP.ini option.
    This value can be overridden with the ``timeout`` DSN parameter (e.g.
    ``smtp://smtp.example.com?timeout=10``).

.. note::

    Besides SMTP, many 3rd party transports offer a web API to send emails.
    To do so, you have to install (in addition to the bridge)
    the HttpClient component via ``composer require symfony/http-client``.

.. note::

    To use the ``gmail+smtp`` transport, you must have a Google Account with
    2-Step-Verification (2FA) enabled and you must use an `App Password`_ to
    authenticate. Also note that Google revokes your App Passwords when you
    change your Google Account password and then you need to generate a new one.
    Using ``XOAUTH2`` is not currently supported. You should use this transport
    for testing purposes only and use a real provider in production.

.. note::

    The ``gmail+api`` transport authenticates with a Google service account
    using domain-wide delegation, so it needs a Google Workspace and the
    ``openssl`` PHP extension. In its DSN, ``SERVICE-ACCOUNT`` is the email
    address of the service account and ``PRIVATE-KEY`` is its RSA private key in
    PEM format, base64-encoded so that it fits in the DSN. ``USER-EMAIL`` is the
    address of the user to impersonate, which is also the address the messages
    are sent from: the Gmail API always sends as the authenticated user, so a
    custom envelope sender is not supported.

.. versionadded:: 8.2

    The ``gmail+api`` transport was introduced in Symfony 8.2.

.. note::

    In Amazon SES, the default port used by SMTP is ``465`` (implicit TLS). When
    using port ``587`` or ``25``, STARTTLS is used instead of implicit TLS.

    .. versionadded:: 8.1

        Support for configuring the port in the ``ses+smtp`` DSN was introduced
        in Symfony 8.1.

.. note::

    ``turbosmtp`` is an alias for ``turbosmtp+smtp``. The DSN user and password
    are the Consumer Key and Consumer Secret from the TurboSMTP dashboard, not
    your account email and password.

    TurboSMTP provides separate regional endpoints. The ``default`` host uses
    the non-EU endpoints (``pro.turbo-smtp.com`` for SMTP and
    ``api.turbo-smtp.com`` for the API). To use the EU endpoints, set the host
    explicitly, such as ``turbosmtp+api://KEY:SECRET@api.eu.turbo-smtp.com``.

.. note::

    ``mailkite`` is an alias for ``mailkite+smtp``. The SMTP transport
    authenticates on the API key alone: the username is a fixed placeholder
    (``mailkite``) and is not checked, so the DSN is simply
    ``mailkite+smtp://KEY@default``. Use ``mailkite+smtps`` for implicit TLS
    on port 465.

.. note::

    ``pufferpost`` is an alias for ``pufferpost+api``. PufferPost has no SMTP
    relay, so the API transport is the only one. Templated sending goes through
    :class:`Symfony\\Component\\Mailer\\RemoteTemplateEmail`.

.. note::

    ``zohocpaas`` is an alias for ``zohocpaas+api``. ``zohocpaas+smtp`` uses
    STARTTLS on port 587 and ``zohocpaas+smtps`` uses implicit TLS on port 465.

    The API key only works with the hosts of your account's data center. The
    ``default`` host uses the US data center (``cpaas.zoho.com`` for the API and
    ``smtp.zeptomail.com`` for SMTP). For other data centers, set the host
    explicitly, such as ``zohocpaas+api://API_KEY@cpaas.zoho.eu``.

.. tip::

    If you want to override the default host for a provider (to debug an issue using
    a service like ``requestbin.com``), replace ``default`` with your host:

    .. code-block:: env

        # .env
        MAILER_DSN=mailgun+https://KEY:DOMAIN@requestbin.com

    Note that the protocol is *always* HTTPS and cannot be changed.

.. note::

    The specific transports, e.g. ``mailgun+smtp``, are designed to work without any manual configuration.
    Changing the port by appending it to your DSN is not supported for any of these ``<provider>+smtp`` transports.
    If you need to change the port, use the ``smtp`` transport instead, like so:

    .. code-block:: env

        # .env
        MAILER_DSN=smtp://USERNAME:PASSWORD@smtp.eu.mailgun.org:25

.. tip::

    Some third-party mailers, when using the API, support status callbacks
    via webhooks. See the :doc:`Webhook documentation </webhook>` for more
    details.

.. _mailer-high-availability:

High Availability
~~~~~~~~~~~~~~~~~

Symfony's mailer supports `high availability`_ via a technique called "failover"
to ensure that emails are sent even if one mailer server fails.

A failover transport is configured with two or more transports and the
``failover`` keyword:

.. code-block:: env

    MAILER_DSN="failover(postmark+api://ID@default sendgrid+smtp://KEY@default)"

The failover transport starts using the first transport and, if it fails, it
will retry the same delivery with the next transports until one of them succeeds
(or until all of them fail).

By default, delivery is retried 60 seconds after a failed attempt. You can adjust
the retry period by setting the ``retry_period`` option in the DSN:

.. code-block:: env

    MAILER_DSN="failover(postmark+api://ID@default sendgrid+smtp://KEY@default)?retry_period=15"

Load Balancing
~~~~~~~~~~~~~~

Symfony's mailer supports `load balancing`_ via a technique called "round-robin"
to distribute the mailing workload across multiple transports.

A round-robin transport is configured with two or more transports and the
``roundrobin`` keyword:

.. code-block:: env

    MAILER_DSN="roundrobin(postmark+api://ID@default sendgrid+smtp://KEY@default)"

The round-robin transport starts with a *randomly* selected transport and
then switches to the next available transport for each subsequent email.

As with the failover transport, round-robin retries deliveries until
a transport succeeds (or all fail). In contrast to the failover transport,
it *spreads* the load across all its transports.

By default, delivery is retried 60 seconds after a failed attempt. You can adjust
the retry period by setting the ``retry_period`` option in the DSN:

.. code-block:: env

    MAILER_DSN="roundrobin(postmark+api://ID@default sendgrid+smtp://KEY@default)?retry_period=15"

Preventing Duplicate Emails
~~~~~~~~~~~~~~~~~~~~~~~~~~~

When Symfony sends a whole message to an SMTP server but the connection is lost
or times out before the final reply, it can't know whether the server accepted
the message. In that case, the transport throws an
:class:`Symfony\\Component\\Mailer\\Exception\\UnconfirmedDeliveryException`.

By default, the ``failover`` and ``roundrobin`` transports handle this exception
like any other transport failure and try the next transport, so the recipient
might get the same email twice. Set the ``retry_unconfirmed`` option to ``0`` to
not try the next transport in this case, at the risk of losing the email:

.. code-block:: env

    MAILER_DSN="failover(smtp://smtp1.example.com smtp://smtp2.example.com)?retry_unconfirmed=0"

    # it can be combined with the retry_period option
    MAILER_DSN="roundrobin(smtp://smtp1.example.com smtp://smtp2.example.com)?retry_unconfirmed=0&retry_period=15"

The exception is then thrown to the code that sends the email, which can decide
whether to send it again::

    use Symfony\Component\Mailer\Exception\UnconfirmedDeliveryException;

    try {
        $mailer->send($email);
    } catch (UnconfirmedDeliveryException $e) {
        // the server may have accepted the message: sending it again
        // can deliver it twice, not sending it again can lose it
    }

Other transport failures, such as a refused connection or a reply that rejects
the message, still make Symfony try the next transport.

If you send emails :ref:`asynchronously with Messenger <mailer-sending-messages-async>`,
the exception is thrown in the worker instead of in your code. Messenger then
applies its :ref:`retry strategy <messenger-retries-failures>`, so the email can
still be sent twice.

When nesting ``failover`` and ``roundrobin`` transports, set the option on each
of them, because it only applies to the transport it's set on.

.. note::

    This exception is thrown by the SMTP transports and by the ``sendmail``
    transport in its default ``-bs`` mode. Transports that use the HTTP API of a
    provider can also lose the response to a request, but they report it as a
    regular failure, so ``retry_unconfirmed`` has no effect on them.

.. versionadded:: 8.3

    The ``retry_unconfirmed`` option and the ``UnconfirmedDeliveryException``
    class were introduced in Symfony 8.3.

TLS Peer Verification
~~~~~~~~~~~~~~~~~~~~~

By default, SMTP transports perform TLS peer verification, even when the SMTP
server runs on the same machine (e.g. ``localhost``). This behavior is
configurable with the ``verify_peer`` option. Although it's not recommended to
disable this verification for security reasons, it can be useful while developing
the application or when using a self-signed certificate::

    $dsn = 'smtp://user:pass@smtp.example.com?verify_peer=0';

TLS Peer Fingerprint Verification
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Additional fingerprint verification can be enforced with the ``peer_fingerprint``
option. This is especially useful when a self-signed certificate is used and
disabling ``verify_peer`` is needed, but security is still desired. The
fingerprint may be specified as a SHA1 or MD5 hash::

    $dsn = 'smtp://user:pass@smtp.example.com?peer_fingerprint=6A1CF3B08D175A284C30BC10DE19162307C7286E';

Disabling Automatic TLS
~~~~~~~~~~~~~~~~~~~~~~~

By default, the Mailer component will use encryption when the OpenSSL extension
is enabled and the SMTP server supports ``STARTTLS``. This behavior can be turned
off by calling ``setAutoTls(false)`` on the ``EsmtpTransport`` instance, or by
setting the ``auto_tls`` option to ``false`` in the DSN::

    $dsn = 'smtp://user:pass@10.0.0.25?auto_tls=false';

.. warning::

    It's not recommended to disable TLS while connecting to an SMTP server over
    the Internet, but it can be useful when both the application and the SMTP
    server are in a secured network, where there is no need for additional encryption.

.. note::

    This setting only works when the ``smtp://`` protocol is used.

Ensure TLS
~~~~~~~~~~

You may want to ensure that TLS is used (either directly or via ``STARTTLS``)
when sending mail over SMTP, regardless of other options or SMTP server support.
To require TLS, call ``setRequireTls(true)`` on the ``EsmtpTransport`` instance,
or set the ``require_tls`` option to ``true`` in the DSN::

    $dsn = 'smtp://user:pass@10.0.0.25?require_tls=true';

When TLS is required, a :class:`Symfony\\Component\\Mailer\\Exception\\TransportException`
is thrown if a TLS connection cannot be established during the initial communication
with the SMTP server.

.. note::

    This setting only applies when using the ``smtp://`` protocol.

Binding to IPv4 or IPv6
~~~~~~~~~~~~~~~~~~~~~~~

By default, the underlying ``SocketStream`` will bind to IPv4 or IPv6 based on the
available interfaces. You can enforce binding to a specific protocol or IP address
by using the ``source_ip`` option. To bind to IPv4, use::

    $dsn = 'smtp://smtp.example.com?source_ip=0.0.0.0';

As per RFC2732, IPv6 addresses must be enclosed in square brackets. To bind to IPv6, use::

    $dsn = 'smtp://smtp.example.com?source_ip=[::]';

.. note::

    This option only works when using the ``smtp://`` protocol.

Overriding Default SMTP Authenticators
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

By default, SMTP transports will try to log in using all authentication methods
available on the SMTP server, one after the other. In some cases, it may be
useful to redefine the supported authentication methods to ensure that the
preferred method will be used first.

This can be done from the ``EsmtpTransport`` constructor or using the
``setAuthenticators()`` method::

    use Symfony\Component\Mailer\Transport\Smtp\Auth\XOAuth2Authenticator;
    use Symfony\Component\Mailer\Transport\Smtp\EsmtpTransport;

    // Choose one of these two options:

    // Option 1: pass the authenticators to the constructor
    $transport = new EsmtpTransport(
        host: 'oauth-smtp.domain.tld',
        authenticators: [new XOAuth2Authenticator()]
    );

    // Option 2: call a method to redefine the authenticators
    $transport->setAuthenticators([new XOAuth2Authenticator()]);

Other Options
~~~~~~~~~~~~~

``command``
    Command to be executed by the ``sendmail`` transport::

        $dsn = 'sendmail://default?command=/usr/sbin/sendmail%20-oi%20-t'

``local_domain``
    The domain name to use in the ``HELO`` command::

        $dsn = 'smtps://smtp.example.com?local_domain=example.org'

``restart_threshold``
    The maximum number of messages to send before restarting the transport. It
    can be used together with ``restart_threshold_sleep``::

        $dsn = 'smtps://smtp.example.com?restart_threshold=10&restart_threshold_sleep=1'

``restart_threshold_sleep``
    The number of seconds to sleep between stopping and restarting the transport.
    It's common to combine it with ``restart_threshold``::

        $dsn = 'smtps://smtp.example.com?restart_threshold=10&restart_threshold_sleep=1'

``ping_threshold``
    The minimum number of seconds between two messages required to ping the server::

        $dsn = 'smtps://smtp.example.com?ping_threshold=200'

``max_per_second``
    The number of messages to send per second (0 to disable this limitation)::

        $dsn = 'smtps://smtp.example.com?max_per_second=2'

``timeout``
    The number of seconds to wait before timing out when connecting to the SMTP
    server and when reading or writing data (it defaults to the value of the
    ``default_socket_timeout`` PHP.ini option)::

        $dsn = 'smtps://smtp.example.com?timeout=10'

    .. versionadded:: 8.2

        The ``timeout`` option was introduced in Symfony 8.2.

Custom Transport Factories
~~~~~~~~~~~~~~~~~~~~~~~~~~

If you want to support your own custom DSN (``acme://...``), you can create a
custom transport factory. To do so, create a class that implements
:class:`Symfony\\Component\\Mailer\\Transport\\TransportFactoryInterface` or, if
you prefer, extend the :class:`Symfony\\Component\\Mailer\\Transport\\AbstractTransportFactory`
class to save some boilerplate code::

    // src/Mailer/AcmeTransportFactory.php
    final class AcmeTransportFactory extends AbstractTransportFactory
    {
        public function create(Dsn $dsn): TransportInterface
        {
            // parse the given DSN, extract data/credentials from it
            // and then, create and return the transport
        }

        protected function getSupportedSchemes(): array
        {
            // this supports DSNs starting with `acme://`
            return ['acme'];
        }
    }

After creating the custom transport class, register it as a service in your
application and :doc:`tag it </service_container/tags>` with the
``mailer.transport_factory`` tag.

Creating & Sending Messages
---------------------------

To send an email, get a :class:`Symfony\\Component\\Mailer\\Mailer`
instance by type-hinting :class:`Symfony\\Component\\Mailer\\MailerInterface`
and create an :class:`Symfony\\Component\\Mime\\Email` object::

    // src/Controller/MailerController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Mailer\MailerInterface;
    use Symfony\Component\Mime\Email;
    use Symfony\Component\Routing\Attribute\Route;

    class MailerController extends AbstractController
    {
        #[Route('/email')]
        public function sendEmail(MailerInterface $mailer): Response
        {
            $email = new Email()
                ->from('hello@example.com')
                ->to('you@example.com')
                //->cc('cc@example.com')
                //->bcc('bcc@example.com')
                //->replyTo('fabien@example.com')
                //->priority(Email::PRIORITY_HIGH)
                ->subject('Time for Symfony Mailer!')
                ->text('Sending emails is fun again!')
                ->html('<p>See Twig integration for better HTML integration!</p>');

            $mailer->send($email);

            // ...
        }
    }

The message will be sent immediately via the transport you configured.
If you prefer to send emails asynchronously to improve performance, read the
:ref:`Sending Messages Async <mailer-sending-messages-async>` section. Also, if
your application has the :doc:`Messenger component </messenger>` installed, all
emails will be sent asynchronously by default
(but :ref:`you can change that <messenger-handling-messages-synchronously>`).

Email Addresses
~~~~~~~~~~~~~~~

All the methods that require email addresses (``from()``, ``to()``, etc.) accept
both strings and address objects::

    // ...
    use Symfony\Component\Mime\Address;

    $email = new Email()
        // email address as a simple string
        ->from('fabien@example.com')

        // non-ASCII characters are supported both in the local part and the domain;
        // if the SMTP server doesn't support this feature, you'll see an exception
        ->from('jânë.dœ@ëxãmplę.com')

        // email address as an object
        ->from(new Address('fabien@example.com'))

        // defining the email address and name as an object
        // (email clients will display the name)
        ->from(new Address('fabien@example.com', 'Fabien'))

        // defining the email address and name as a string
        // (the format must match: 'Name <email@example.com>')
        ->from(Address::create('Fabien Potencier <fabien@example.com>'))

        // ...
    ;

.. tip::

    Instead of calling ``->from()`` *every* time you create a new email, you can
    :ref:`configure emails globally <mailer-configure-email-globally>` to set the
    same ``From`` email to all messages.

.. note::

    The local part of the address (what goes before the ``@``) can include UTF-8
    characters, except for the sender address (to avoid issues with bounced emails).
    For example: ``föóbàr@example.com``, ``用户@example.com``, ``θσερ@example.com``, etc.

Use ``addTo()``, ``addCc()``, or ``addBcc()`` methods to add more addresses::

    $email = new Email()
        ->to('foo@example.com')
        ->addTo('bar@example.com')
        ->cc('cc@example.com')
        ->addCc('cc2@example.com')

        // ...
    ;

Alternatively, you can pass multiple addresses to each method::

    $toAddresses = ['foo@example.com', new Address('bar@example.com')];

    $email = new Email()
        ->to(...$toAddresses)
        ->cc('cc1@example.com', 'cc2@example.com')

        // ...
    ;

.. _mailer-address-groups:

Groups of Addresses
~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``Group`` class was introduced in Symfony 8.2.

The email specification (`RFC 5322`_) allows listing several addresses under a
single display name, which email clients show as a group. The ``to()``,
``cc()`` and similar methods only accept individual addresses, so add a
:class:`Symfony\\Component\\Mime\\Group` object to the header yourself::

    use Symfony\Component\Mime\Address;
    use Symfony\Component\Mime\Group;

    $email = new Email()
        ->from('fabien@example.com')
        ->subject('Dinner on Friday')
        ->text('...')
    ;

    // calling to() afterward replaces this whole header (including the group);
    // call addTo() instead to add more addresses next to the group
    $email->getHeaders()->addMailboxListHeader('To', [
        new Group('Friends', [
            'helene@example.com',
            new Address('thomas@example.com', 'Thomas'),
        ]),
        'fabien@example.com',
    ]);

The message then includes the following header:

.. code-block:: text

    To: Friends: helene@example.com, Thomas <thomas@example.com>;, fabien@example.com

The addresses of a group are recipients like any other, so the message is
delivered to all of them. A group without any address doesn't add any
recipient. This is the standard way of hiding the recipients of a message that
you only send to ``Bcc`` addresses::

    $email->bcc('helene@example.com', 'thomas@example.com');

    // this results in the "To: undisclosed-recipients:;" header
    $email->getHeaders()->addMailboxListHeader('To', [
        new Group('undisclosed-recipients'),
    ]);

Groups are allowed in the ``To``, ``Cc``, ``Bcc`` and ``Reply-To`` headers.
`RFC 6854`_ also allows them in the ``From`` header, but it tells email clients
not to use them there in the messages they send, so only do it when you know
that your recipients handle them. Symfony doesn't support groups in the
``Sender`` header, which must contain a single address::

    // a group without addresses leaves the message without an author address,
    // which Symfony needs to generate the "Message-ID" header and the sender of
    // the SMTP envelope; define a "Sender" header in that case
    $email->getHeaders()->addMailboxListHeader('From', [
        new Group('Automated System'),
    ]);
    $email->sender('robot@example.com');

.. tip::

    Methods like ``getTo()`` and ``getFrom()`` return all the addresses of the
    header, including the ones inside groups. To get the groups themselves, call
    the ``getAddressList()`` method of the header::

        $toAddressList = $email->getHeaders()->get('To')->getAddressList();

Message Headers
~~~~~~~~~~~~~~~

Messages include a number of header fields to describe their contents. Symfony
sets all the required headers automatically, but you can set your own headers
too. There are different types of headers (Id header, Mailbox header, Date
header, etc.) but most of the time you'll set text headers::

    $email = new Email()
        ->getHeaders()
            // this non-standard header tells compliant autoresponders ("email holiday mode")
            // to not reply to this message because it's an automated email
            ->addTextHeader('X-Auto-Response-Suppress', 'OOF, DR, RN, NRN, AutoReply')

            // use an array if you want to add a header with multiple values
            // (for example in the "References" or "In-Reply-To" header)
            ->addIdHeader('References', ['123@example.com', '456@example.com'])

            // ...
    ;

.. tip::

    Instead of calling ``->addTextHeader()`` *every* time you create a new email, you can
    :ref:`configure emails globally <mailer-configure-email-globally>` to set the same
    headers to all sent emails.

Message Contents
~~~~~~~~~~~~~~~~

The text and HTML contents of the email messages can be strings (usually the
result of rendering some template) or PHP resources::

    $email = new Email()
        // ...
        // simple contents defined as a string
        ->text('Lorem ipsum...')
        ->html('<p>Lorem ipsum...</p>')

        // attach a file stream
        ->text(fopen('/path/to/emails/user_signup.txt', 'r'))
        ->html(fopen('/path/to/emails/user_signup.html', 'r'))
    ;

.. tip::

    You can also use Twig templates to render the HTML and text contents. Read
    the `Twig: HTML & CSS`_ section later in this article to
    learn more.

File Attachments
~~~~~~~~~~~~~~~~

Use the ``addPart()`` method with a ``File`` to add files that exist on your
file system::

    use Symfony\Component\Mime\Part\DataPart;
    use Symfony\Component\Mime\Part\File;
    // ...

    $email = new Email()
        // ...
        ->addPart(new DataPart(new File('/path/to/documents/terms-of-use.pdf')))
        // optionally you can tell email clients to display a custom name for the file
        ->addPart(new DataPart(new File('/path/to/documents/privacy.pdf'), 'Privacy Policy'))
        // optionally you can provide an explicit MIME type (otherwise it's guessed)
        ->addPart(new DataPart(new File('/path/to/documents/contract.doc'), 'Contract', 'application/msword'))
    ;

Alternatively, you can attach contents from a stream by passing it directly to
the ``DataPart``::

    $email = new Email()
        // ...
        ->addPart(new DataPart(fopen('/path/to/documents/contract.doc', 'r')))
    ;

Calendar Invitations
~~~~~~~~~~~~~~~~~~~~

Emails can include iCalendar (``.ics``) data so that email clients offer actions
such as adding an event to the recipient's calendar. Symfony doesn't generate
this data, so create it by hand or with a dedicated library. Then, attach it
with a ``DataPart`` and use ``setContentTypeParameter()`` (see
:ref:`mailer-content-type-parameters`) to add the ``method`` parameter
defined by `RFC 5546`_::

    use Symfony\Component\Mime\Part\DataPart;
    // ...

    // the iCalendar contents, generated by hand or with a dedicated library
    $ics = '...';

    $email = new Email()
        // ...
        ->addPart(
            new DataPart($ics, 'invite.ics', 'text/calendar', '8bit')
                ->setContentTypeParameter('charset', 'utf-8')
                ->setContentTypeParameter('method', 'REQUEST')
                ->setContentTypeParameter('component', 'VEVENT')
        )
    ;

.. note::

    Always define the charset and use the ``8bit`` encoding for calendar parts.
    Some calendar clients fail to process parts that are base64-encoded or that
    don't define a charset.

The ``method`` parameter tells the email client which action the invitation
performs (e.g. ``PUBLISH``, ``REQUEST`` or ``REPLY``). Its value must be
uppercase and must match the ``METHOD`` property of the iCalendar data. The
optional ``component`` parameter indicates the type of calendar component
included (e.g. ``VEVENT``, ``VTODO`` or ``VFREEBUSY``).

For broader client support, `RFC 6047`_ recommends sending the calendar data as
the last part of a ``multipart/alternative`` message, next to the text and HTML
contents. To do so, define the email body explicitly instead of calling the
``text()`` and ``html()`` methods::

    use Symfony\Component\Mime\Part\Multipart\AlternativePart;
    use Symfony\Component\Mime\Part\TextPart;
    // ...

    $email = new Email()
        // ...
        ->setBody(new AlternativePart(
            new TextPart($text),
            new TextPart($html, 'utf-8', 'html'),
            new TextPart($ics, 'utf-8', 'calendar', '8bit')
                ->setContentTypeParameter('method', 'REQUEST'),
        ))
    ;

Embedding Images
~~~~~~~~~~~~~~~~

If you want to display images inside your email, you must embed them
instead of adding them as attachments. When using Twig to render the email
contents, as explained :ref:`later in this article <mailer-twig-embedding-images>`,
the images are embedded automatically. Otherwise, you need to embed them manually.

First, use the ``addPart()`` method to add an image from a
file or stream::

    $email = new Email()
        // ...
        // get the image contents from a PHP resource
        ->addPart(new DataPart(fopen('/path/to/images/logo.png', 'r'), 'logo', 'image/png')->asInline())
        // get the image contents from an existing file
        ->addPart(new DataPart(new File('/path/to/images/signature.gif'), 'footer-signature', 'image/gif')->asInline())
    ;

Use the ``asInline()`` method to embed the content instead of attaching it.

The second optional argument of both methods is the image name ("Content-ID" in
the MIME standard). Its value is an arbitrary string that must be unique in each
email message and is used later to reference the images inside the HTML contents::

    $email = new Email()
        // ...
        ->addPart(new DataPart(fopen('/path/to/images/logo.png', 'r'), 'logo', 'image/png')->asInline())
        ->addPart(new DataPart(new File('/path/to/images/signature.gif'), 'footer-signature', 'image/gif')->asInline())

        // reference images using the syntax 'cid:' + "image embed name"
        ->html('<img src="cid:logo"> ... <img src="cid:footer-signature"> ...')

        // use the same syntax for images included as HTML background images
        ->html('... <div background="cid:footer-signature"> ... </div> ...')
    ;

The actual Content-ID value present in the email source will be randomly generated by Symfony.
You can also use the :method:`DataPart::setContentId() <Symfony\\Component\\Mime\\Part\\DataPart::setContentId>`
method to define a custom Content-ID for the image and use it as its ``cid`` reference::

    $part = new DataPart(new File('/path/to/images/signature.gif'));
    // according to the spec, the Content-ID value must include at least one '@' character
    $part->setContentId('footer-signature@my-app');

    $email = new Email()
        // ...
        ->addPart($part->asInline())
        ->html('... <img src="cid:footer-signature@my-app"> ...')
    ;

.. _mailer-raw-messages:

Creating Raw Email Messages
~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``Email`` class is a high-level API that covers the needs of most
applications. If your application needs absolute control over every email
part, use the low-level :class:`Symfony\\Component\\Mime\\Message` class
instead. This is not recommended for applications with regular email
requirements because it adds complexity for no real gain.

Before continuing, it's important to have a look at the low-level structure of
an email message. Consider a message which includes some content as both text
and HTML, a single PNG image embedded in those contents and a PDF file attached
to it. The MIME standard allows structuring this message in different ways, but
the following tree is the one that works on most email clients:

.. code-block:: text

    multipart/mixed
    ├── multipart/related
    │   ├── multipart/alternative
    │   │   ├── text/plain
    │   │   └── text/html
    │   └── image/png
    └── application/pdf

This is the purpose of each MIME message part:

* ``multipart/alternative``: used when two or more parts are alternatives of the
  same (or very similar) content. The preferred format must be added last.
* ``multipart/mixed``: used to send different content types in the same message,
  such as when attaching files.
* ``multipart/related``: used to indicate that each message part is a component
  of an aggregate whole. The most common usage is to display images embedded
  in the message contents.

When using the low-level :class:`Symfony\\Component\\Mime\\Message` class to
create the email message, you must keep all the above in mind to define the
different parts of the email by hand::

    use Symfony\Component\Mime\Header\Headers;
    use Symfony\Component\Mime\Message;
    use Symfony\Component\Mime\Part\Multipart\AlternativePart;
    use Symfony\Component\Mime\Part\TextPart;

    $headers = new Headers()
        ->addMailboxListHeader('From', ['fabien@symfony.com'])
        ->addMailboxListHeader('To', ['foo@example.com'])
        ->addTextHeader('Subject', 'Important Notification')
    ;

    $textContent = new TextPart('Lorem ipsum...');
    $htmlContent = new TextPart('<h1>Lorem ipsum</h1> <p>...</p>', null, 'html');
    $body = new AlternativePart($textContent, $htmlContent);

    $email = new Message($headers, $body);

Embedding images and attaching files is possible by creating the appropriate
email multiparts::

    // ...
    use Symfony\Component\Mime\Part\DataPart;
    use Symfony\Component\Mime\Part\Multipart\MixedPart;
    use Symfony\Component\Mime\Part\Multipart\RelatedPart;

    // ...
    $embeddedImage = new DataPart(fopen('/path/to/images/logo.png', 'r'), null, 'image/png');
    $imageCid = $embeddedImage->getContentId();

    $attachedFile = new DataPart(fopen('/path/to/documents/terms-of-use.pdf', 'r'), null, 'application/pdf');

    $textContent = new TextPart('Lorem ipsum...');
    $htmlContent = new TextPart(sprintf(
        '<img src="cid:%s"/> <h1>Lorem ipsum</h1> <p>...</p>', $imageCid
    ), null, 'html');
    $bodyContent = new AlternativePart($textContent, $htmlContent);
    $body = new RelatedPart($bodyContent, $embeddedImage);

    $messageParts = new MixedPart($body, $attachedFile);

    $email = new Message($headers, $messageParts);

You can choose the content transfer encoding used by ``TextPart`` and
``DataPart``. Use ``binary`` when the message part must be sent with its bytes
unchanged::

    use Symfony\Component\Mime\Part\DataPart;
    use Symfony\Component\Mime\Part\TextPart;

    $textContent = new TextPart($rawText, null, 'plain', 'binary');
    $attachedFile = new DataPart($rawBytes, 'report.bin', 'application/octet-stream', 'binary');

.. versionadded:: 8.2

    The ``binary`` content transfer encoding was introduced in Symfony 8.2.

.. _mailer-content-type-parameters:

Some media types define additional ``Content-Type`` parameters, such as the
``method`` of a ``text/calendar`` part. Use ``setContentTypeParameter()`` to
define them on any part::

    use Symfony\Component\Mime\Part\TextPart;

    $invitation = new TextPart($icalContent, 'utf-8', 'calendar', '8bit')
        ->setContentTypeParameter('method', 'REQUEST');
    // the part is now sent with the following header:
    // Content-Type: text/calendar; method=REQUEST; charset=utf-8

.. versionadded:: 8.2

    The ``setContentTypeParameter()`` method was introduced in Symfony 8.2.

.. _mailer-configure-email-globally:

Configuring Emails Globally
---------------------------

Instead of calling ``->from()`` on each Email you create, you can configure this
value globally so that it is set on all sent emails. The same is true for ``->to()``
and headers.

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        framework:
            mailer:
                envelope:
                    sender: 'fabien@example.com'
                    recipients: ['foo@example.com', 'bar@example.com']
                headers:
                    From: 'Fabien <fabien@example.com>'
                    Bcc: 'baz@example.com'
                    X-Custom-Header: 'foobar'

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'mailer' => [
                    'envelope' => [
                        'sender' => 'fabien@example.com',
                        'recipients' => ['foo@example.com', 'bar@example.com'],
                    ],
                    'headers' => [
                        'From' => 'Fabien <fabien@example.com>',
                        'Bcc' => 'baz@example.com',
                        'X-Custom-Header' => 'foobar',
                    ],
                ],
            ],
        ]);

.. warning::

    Some third-party providers don't support the usage of keywords like ``from``
    in the ``headers``. Check your provider's documentation before setting
    any global header.

Handling Sending Failures
-------------------------

Symfony Mailer considers that sending was successful when your transport (SMTP
server or third-party provider) accepts the mail for further delivery. The message
can later be lost or not delivered because of some problem in your provider, but
your Symfony application can't control that. However, many providers can
notify your application about these problems using :doc:`webhooks </webhook>`.

If there's an error when passing the email to your transport, Symfony throws
a :class:`Symfony\\Component\\Mailer\\Exception\\TransportExceptionInterface`.
Catch that exception to recover from the error or to display some message::

    use Symfony\Component\Mailer\Exception\TransportExceptionInterface;

    $email = new Email();
    // ...
    try {
        $mailer->send($email);
    } catch (TransportExceptionInterface $e) {
        // some error prevented the email from being sent; display an
        // error message or try to resend the message
    }

.. _mailer-debugging-emails:

Debugging Emails
----------------

The ``send()`` method of the mailer service injected when using ``MailerInterface``
doesn't return anything, so you can't access the sent email information. This is because
it sends email messages **asynchronously** when the :doc:`Messenger component </messenger>`
is used in the application.

To access information about the sent email, update your code to replace the
:class:`Symfony\\Component\\Mailer\\MailerInterface` with
:class:`Symfony\\Component\\Mailer\\Transport\\TransportInterface`:

.. code-block:: diff

    -use Symfony\Component\Mailer\MailerInterface;
    +use Symfony\Component\Mailer\Transport\TransportInterface;
     // ...

     class MailerController extends AbstractController
     {
         #[Route('/email')]
    -    public function sendEmail(MailerInterface $mailer): Response
    +    public function sendEmail(TransportInterface $mailer): Response
         {
             $email = new Email()
                 // ...

             $sentEmail = $mailer->send($email);

             // ...
         }
     }

The ``send()`` method of ``TransportInterface`` returns an object of type
:class:`Symfony\\Component\\Mailer\\SentMessage`. This is because it always sends
the emails **synchronously**, even if your application uses the Messenger component.

The ``SentMessage`` object provides access to the original message
(``getOriginalMessage()``) and to some debug information (``getDebug()``) such
as the HTTP calls done by the HTTP transports, which is useful to debug errors.

You can also access the :class:`Symfony\\Component\\Mailer\\SentMessage` object
by listening to the :ref:`SentMessageEvent <mailer-sent-message-event>`, and retrieve
``getDebug()`` by listening to the :ref:`FailedMessageEvent <mailer-failed-message-event>`.

.. note::

    Some mailer providers change the ``Message-Id`` when sending the email. The
    ``getMessageId()`` method from ``SentMessage`` always returns the final ID
    of the message - whether it's the original random ID generated by Symfony or
    a new one generated by the provider.

Exceptions related to mailer transports (those implementing
:class:`Symfony\\Component\\Mailer\\Exception\\TransportException`) also provide
this debug information via the ``getDebug()`` method.

.. _mailer-twig:

Twig: HTML & CSS
----------------

The Mime component integrates with the :ref:`Twig template engine <twig-language>`
to provide advanced features such as CSS style inlining and support for HTML/CSS
frameworks to create complex HTML email messages. First, make sure Twig is installed:

.. code-block:: terminal

    $ composer require symfony/twig-bundle

    # or if you're using the component in a non-Symfony app:
    # composer require symfony/twig-bridge

.. seealso::

    If the templates of your emails are stored in your email provider account
    instead of your application, let the provider render them with a
    :ref:`RemoteTemplateEmail <mailer-remote-templates>`.

HTML Content
~~~~~~~~~~~~

To define the contents of your email with Twig, use the
:class:`Symfony\\Bridge\\Twig\\Mime\\TemplatedEmail` class. This class extends
the normal :class:`Symfony\\Component\\Mime\\Email` class but adds some new methods
for Twig templates::

    use Symfony\Bridge\Twig\Mime\TemplatedEmail;

    $email = new TemplatedEmail()
        ->from('fabien@example.com')
        ->to(new Address('ryan@example.com'))
        ->subject('Thanks for signing up!')

        // path of the Twig template to render
        ->htmlTemplate('emails/signup.html.twig')

        // change the locale used in the template, e.g. to match the user's locale
        ->locale('de')

        // pass variables (name => value) to the template
        ->context([
            'expiration_date' => new \DateTime('+7 days'),
            'username' => 'foo',
        ])
    ;

Then, create the template:

.. code-block:: html+twig

    {# templates/emails/signup.html.twig #}
    <h1>Welcome {{ email.toName }}!</h1>

    <p>
        You signed up as {{ username }} the following email:
    </p>
    <p><code>{{ email.to[0].address }}</code></p>

    <p>
        <a href="#">Activate your account</a>
        (this link is valid until {{ expiration_date|date('F jS') }})
    </p>

The Twig template has access to any of the parameters passed in the ``context()``
method of the ``TemplatedEmail`` class and also to a special variable called
``email``, which is an instance of
:class:`Symfony\\Bridge\\Twig\\Mime\\WrappedTemplatedEmail`.

In Symfony applications, the email contents are rendered automatically when
the message is sent. In any other application, use the
:class:`Symfony\\Bridge\\Twig\\Mime\\BodyRenderer` class to render the
template and update the email contents with the result:

.. configuration-block::

    .. code-block:: php-symfony

        // the email contents are rendered automatically when sending the message
        $mailer->send($email);

    .. code-block:: php-standalone

        use Symfony\Bridge\Twig\Mime\BodyRenderer;
        use Twig\Environment;
        use Twig\Loader\FilesystemLoader;

        $twig = new Environment(new FilesystemLoader(__DIR__.'/templates'));

        $renderer = new BodyRenderer($twig);
        // this updates the $email object contents with the result of rendering
        // the template with the given context
        $renderer->render($email);

Text Content
~~~~~~~~~~~~

When the text content of a ``TemplatedEmail`` is not explicitly defined, it is
automatically generated from the HTML contents.

Symfony uses the following strategy when generating the text version of an
email:

* If an explicit HTML to text converter has been configured (see
  :ref:`twig.mailer.html_to_text_converter
  <config-twig-html-to-text-converter>`), it calls it;

* If not, and if you have `league/html-to-markdown`_ installed in your
  application, it uses it to turn HTML into Markdown (so the text email has
  some visual appeal);

* Otherwise, it applies the :phpfunction:`strip_tags` PHP function to the
  original HTML contents.

If you want to define the text content yourself, use the ``text()`` method
explained in the previous sections or the ``textTemplate()`` method provided by
the ``TemplatedEmail`` class:

.. code-block:: diff

    +use Symfony\Bridge\Twig\Mime\TemplatedEmail;

     $email = new TemplatedEmail()
         // ...

         ->htmlTemplate('emails/signup.html.twig')
    +     ->textTemplate('emails/signup.txt.twig')
         // ...
     ;

.. _mailer-twig-embedding-images:

Embedding Images
~~~~~~~~~~~~~~~~

Instead of using the ``<img src="cid: ...">`` syntax explained in the
previous sections, when using Twig to render email contents you can refer to
image files as usual. First, to simplify things, define a Twig namespace called
``images`` that points to the directory where your images are stored:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/twig.yaml
        twig:
            # ...

            paths:
                # point this wherever your images live
                '%kernel.project_dir%/assets/images': images

    .. code-block:: php

        // config/packages/twig.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'twig' => [
                // ...
                'paths' => [
                    // point this wherever your images live
                    '%kernel.project_dir%/assets/images' => 'images',
                ],
            ],
        ]);

Now, use the special ``email.image()`` Twig helper to embed the images inside
the email contents:

.. code-block:: html+twig

    {# '@images/' refers to the Twig namespace defined earlier #}
    <img src="{{ email.image('@images/logo.png') }}" alt="Logo">

    <h1>Welcome {{ email.toName }}!</h1>
    {# ... #}

By default, this will create an attachment using the file path as the file name:
``Content-Disposition: inline; name="cid..."; filename="@images/logo.png"``.
This behavior can be overridden by passing a custom file name as the third argument:

.. code-block:: html+twig

    <img src="{{ email.image('@images/logo.png', 'image/png', 'logo-acme.png') }}" alt="ACME Logo">

.. _mailer-inline-css:

Inlining CSS Styles
~~~~~~~~~~~~~~~~~~~

Designing the HTML contents of an email is very different from designing a
normal HTML page. First, most email clients only support a subset of all
CSS features. In addition, popular email clients like Gmail don't support
defining styles inside ``<style> ... </style>`` sections and you must **inline
all the CSS styles**.

CSS inlining means that every HTML tag must define a ``style`` attribute with
all its CSS styles. This can make your CSS hard to organize. That's why Twig
provides a ``CssInlinerExtension`` that automates everything for you. Install
it with:

.. code-block:: terminal

    $ composer require twig/extra-bundle twig/cssinliner-extra

The extension is enabled automatically in Symfony applications. In any other
application, install only the ``twig/cssinliner-extra`` package and enable
the extension yourself (the same applies to the Markdown and Inky extensions
explained below)::

    use Twig\Extra\CssInliner\CssInlinerExtension;

    // ...
    $twig->addExtension(new CssInlinerExtension());

To use this extension, wrap the entire template with the ``inline_css`` filter:

.. code-block:: html+twig

    {% apply inline_css %}
        <style>
            {# here, define your CSS styles as usual #}
            h1 {
                color: #333;
            }
        </style>

        <h1>Welcome {{ email.toName }}!</h1>
        {# ... #}
    {% endapply %}

Using External CSS Files
........................

You can also define CSS styles in external files and pass them as
arguments to the filter:

.. code-block:: html+twig

    {% apply inline_css(source('@styles/email.css')) %}
        <h1>Welcome {{ username }}!</h1>
        {# ... #}
    {% endapply %}

You can pass an unlimited number of arguments to ``inline_css()`` to load multiple
CSS files. For this example to work, you also need to define a new Twig namespace
called ``styles`` that points to the directory where ``email.css`` lives:

.. _mailer-css-namespace:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/twig.yaml
        twig:
            # ...

            paths:
                # point this wherever your css files live
                '%kernel.project_dir%/assets/styles': styles

    .. code-block:: php

        // config/packages/twig.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'twig' => [
                // ...
                'paths' => [
                    // point this wherever your css files live
                    '%kernel.project_dir%/assets/styles' => 'styles',
                ],
            ],
        ]);

.. _mailer-markdown:

Rendering Markdown Content
~~~~~~~~~~~~~~~~~~~~~~~~~~

Twig provides another extension called ``MarkdownExtension`` that lets you
define the email contents using `Markdown syntax`_. To use this, install the
extension and a Markdown conversion library (the extension is compatible with
several popular libraries):

.. code-block:: terminal

    # instead of league/commonmark, you can also use erusev/parsedown or michelf/php-markdown
    $ composer require twig/extra-bundle twig/markdown-extra league/commonmark

The extension adds a ``markdown_to_html`` filter, which you can use to convert parts or
the entire email contents from Markdown to HTML:

.. code-block:: twig

    {% apply markdown_to_html %}
        Welcome {{ email.toName }}!
        ===========================

        You signed up to our site using the following email:
        `{{ email.to[0].address }}`

        [Activate your account]({{ url('...') }})
    {% endapply %}

.. _mailer-inky:

Inky Email Templating Language
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. tip::

    Symfony recommends Inky, but you can also use `MJML`_, a more actively
    maintained alternative for responsive email templates.

Creating beautifully designed emails that work on every email client is so
complex that there are HTML/CSS frameworks dedicated to that. One of the most
popular frameworks is called `Inky`_. It defines a syntax based on some HTML-like
tags which are later transformed into the real HTML code sent to users:

.. code-block:: html

    <!-- a simplified example of the Inky syntax -->
    <container>
        <row>
            <columns>This is a column.</columns>
        </row>
    </container>

Twig provides integration with Inky via the ``InkyExtension``. First, install
the extension in your application:

.. code-block:: terminal

    $ composer require twig/extra-bundle twig/inky-extra

The extension adds an ``inky_to_html`` filter, which can be used to convert
parts or the entire email contents from Inky to HTML:

.. code-block:: html+twig

    {% apply inky_to_html %}
        <container>
            <row class="header">
                <columns>
                    <spacer size="16"></spacer>
                    <h1 class="text-center">Welcome {{ email.toName }}!</h1>
                </columns>

                {# ... #}
            </row>
        </container>
    {% endapply %}

You can combine all filters to create complex email messages:

.. code-block:: twig

    {% apply inky_to_html|inline_css(source('@styles/foundation-emails.css')) %}
        {# ... #}
    {% endapply %}

This makes use of the :ref:`styles Twig namespace <mailer-css-namespace>` you created
earlier. You could, for example, `download the foundation-emails.css file`_
directly from GitHub and save it in ``assets/styles``.

.. _mailer-remote-templates:

Rendering Emails with Provider-Hosted Templates
-----------------------------------------------

.. versionadded:: 8.2

    The ``RemoteTemplateEmail`` class was introduced in Symfony 8.2.

Most third-party providers can render an email from a template stored on their
side. This lets non-developers update the contents of an email without
deploying the application.

.. note::

    This is different from the :ref:`Twig integration <mailer-twig>`, where the
    template lives in your application and is rendered by it. Here, the
    provider renders the template.

Instead of building the body yourself, send the reference of the template and
the variables used to render it with the
:class:`Symfony\\Component\\Mailer\\RemoteTemplateEmail` class::

    use Symfony\Component\Mailer\RemoteTemplateEmail;

    $email = new RemoteTemplateEmail()
        ->from('sales@example.com')
        ->to('kevin@example.com')
        ->template('order-confirmation', [
            'firstName' => 'Kevin',
            'orderId' => 4321,
        ])
    ;

    $mailer->send($email);

The first argument of the ``template()`` method is the reference of the template
in your provider account. Providers identify their templates differently (with
an id, a UUID, a name or an alias), so Symfony always passes it as a string and
each transport converts it to the type its API expects. The second argument is
the array of variables the provider uses to render the template.

Everything else works as with a regular ``Email``: recipients, ``Cc``, ``Bcc``,
``Reply-To``, attachments, :ref:`tags and metadata <mailer-tags-metadata>` and
:ref:`tracking <mailer-tracking>` are sent along with the template. The only
exception is the body: an email that defines a remote template and a text or
HTML part at the same time throws a ``LogicException``. These emails are also
serializable, so you can :ref:`send them asynchronously <mailer-sending-messages-async>`.

.. deprecated:: 8.2

    Some bridges used to select a provider template through email headers.
    The ``templateid`` and ``params`` headers (Brevo), the ``template`` header
    (Mailgun) and the ``X-MJ-TemplateID`` header (Mailjet) were deprecated in
    Symfony 8.2. Use ``RemoteTemplateEmail`` instead.

Overriding the Subject of the Template
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The subject is optional in a ``RemoteTemplateEmail``, because the provider
template usually defines it. When you do define a subject, most providers use
it instead of the one of the template::

    $email = new RemoteTemplateEmail()
        // ...
        ->subject('Your order #4321 is on its way')
        ->template('order-confirmation', ['orderId' => 4321])
    ;

Some providers can't override the subject of a template. They throw an exception
instead of dropping your subject silently, so define it in the template itself.
Check the "Custom Subject" column of the table below.

.. _mailer-remote-templates-transports:

Supported Transports
~~~~~~~~~~~~~~~~~~~~

Only the API transports of the following providers can send emails rendered
from a provider-hosted template:

==============  ==============================  ===============
Transport       Template Reference              Custom Subject
==============  ==============================  ===============
Amazon SES      template name                   no
Brevo           numeric template id             yes
MailerSend      template id                     yes
Mailgun         template name                   yes
Mailjet         numeric template id             yes
Mailtrap        template UUID                   no
Mandrill        template name                   yes
Postmark        template id or alias            no
PufferPost      template id                     no
Resend          template id                     yes
Sendgrid        template id                     yes
==============  ==============================  ===============

Some providers add their own constraints:

* **Amazon SES** can't send attachments together with a template;
* **Brevo** and **Mailjet** only accept numeric template ids, so any other
  reference throws an ``InvalidArgumentException``;
* **MailerSend** applies the same variables to every recipient of the email;
* **Mailtrap** doesn't allow a tag (its "category") together with a template;
* **Postmark** reads a numeric reference as a template id and any other
  reference as a template alias.

Any other transport (including the SMTP transports of these same providers)
throws a ``LogicException`` when sending a ``RemoteTemplateEmail`` that defines
a template. This is not a transport error, so a
:ref:`failover or round-robin transport <mailer-high-availability>` doesn't try
the next transport of the chain. The ``null://`` transport accepts these emails,
so they keep working in tests.

.. _signing-and-encrypting-messages:

Signing and Encrypting Messages
-------------------------------

It's possible to sign and/or encrypt email messages to increase their
integrity/security. Both options can be combined to encrypt a signed message
and/or to sign an encrypted message.

Before signing/encrypting messages, make sure to have:

* The `OpenSSL PHP extension`_ properly installed and configured;
* A valid `S/MIME`_ security certificate.

.. tip::

    When using OpenSSL to generate certificates, make sure to add the
    ``-addtrust emailProtection`` command option.

.. warning::

    Signing and encrypting messages require their contents to be fully rendered.
    For example, the content of :ref:`templated emails <mailer-twig>` is rendered
    by a :class:`Symfony\\Component\\Mailer\\EventListener\\MessageListener`.
    So, if you want to sign and/or encrypt such a message, you need to do it in
    a :ref:`MessageEvent <messageevent>` listener run after it (you need to set
    a negative priority for your listener).

Signing Messages
~~~~~~~~~~~~~~~~

When signing a message, a cryptographic hash is generated for the entire content
of the message (including attachments). This hash is added as an attachment so
the recipient can validate the integrity of the received message. However, the
contents of the original message are still readable for mailing agents not
supporting signed messages, so you must also encrypt the message if you want to
hide its contents.

You can sign messages using either ``S/MIME`` or ``DKIM``. In both cases, the
certificate and private key must be `PEM encoded`_, and can be either created
using, for example, OpenSSL or obtained from an official Certificate Authority (CA).
The email recipient must have the CA certificate in the list of trusted issuers
in order to verify the signature.

.. warning::

    If you use message signature, sending to ``Bcc`` will be removed from the
    message. If you need to send a message to multiple recipients, you need
    to compute a new signature for each recipient.

S/MIME Signer
.............

`S/MIME`_ is a standard for public key encryption and signing of MIME data. It
requires using both a certificate and a private key::

    use Symfony\Component\Mime\Crypto\SMimeSigner;
    use Symfony\Component\Mime\Email;

    $email = new Email()
        ->from('hello@example.com')
        // ...
        ->html('...');

    $signer = new SMimeSigner('/path/to/certificate.crt', '/path/to/certificate-private-key.key');
    // if the private key has a passphrase, pass it as the third argument
    // new SMimeSigner('/path/to/certificate.crt', '/path/to/certificate-private-key.key', 'the-passphrase');

    $signedEmail = $signer->sign($email);
    // now use the Mailer component to send this $signedEmail instead of the original email

.. tip::

    The ``SMimeSigner`` class defines other optional arguments to pass
    intermediate certificates and to configure the signing process using
    bitwise operator options for the :phpfunction:`openssl_pkcs7_sign` PHP function.

DKIM Signer
...........

`DKIM`_ is an email authentication method that adds a digital signature,
linked to a domain name, to each outgoing email message. It requires a private
key but not a certificate::

    use Symfony\Component\Mime\Crypto\DkimSigner;
    use Symfony\Component\Mime\Email;

    $email = new Email()
        ->from('hello@example.com')
        // ...
        ->html('...');

    // first argument: same as openssl_pkey_get_private(), either a string with the
    // contents of the private key or the absolute path to it (prefixed with 'file://')
    // second and third arguments: the domain name and "selector" used to perform a DNS lookup
    // (the selector is a string used to point to a specific DKIM public key record in your DNS)
    $signer = new DkimSigner('file:///path/to/private-key.key', 'example.com', 'sf');
    // if the private key has a passphrase, pass it as the fifth argument
    // new DkimSigner('file:///path/to/private-key.key', 'example.com', 'sf', [], 'the-passphrase');

    $signedEmail = $signer->sign($email);
    // now use the Mailer component to send this $signedEmail instead of the original email

    // the DKIM signer provides many config options and a helper object to configure them
    use Symfony\Component\Mime\Crypto\DkimOptions;

    $signedEmail = $signer->sign($email, (new DkimOptions())
        ->bodyCanon('relaxed')
        ->headerCanon('relaxed')
        ->headersToIgnore(['Message-ID'])
        ->toArray()
    );

Signing Messages Globally
.........................

Instead of creating a signer instance for each email, you can configure a global
signer that automatically applies to all outgoing messages. This approach
minimizes repetition and centralizes your configuration for DKIM and S/MIME signing.

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        framework:
            mailer:
                dkim_signer:
                    key: 'file://%kernel.project_dir%/var/certificates/dkim.pem'
                    domain: 'symfony.com'
                    select: 's1'
                smime_signer:
                    key: '%kernel.project_dir%/var/certificates/smime.key'
                    certificate: '%kernel.project_dir%/var/certificates/smime.crt'
                    passphrase: ''

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'mailer' => [
                    'dkim_signer' => [
                        'key' => 'file://%kernel.project_dir%/var/certificates/dkim.pem',
                        'domain' => 'symfony.com',
                        'select' => 's1',
                    ],
                    'smime_signer' => [
                        'key' => '%kernel.project_dir%/var/certificates/smime.key',
                        'certificate' => '%kernel.project_dir%/var/certificates/smime.crt',
                        'passphrase' => '',
                    ],
                ],
            ],
        ]);

Encrypting Messages
~~~~~~~~~~~~~~~~~~~

When encrypting a message, the entire message (including attachments) is
encrypted using a certificate. Therefore, only the recipients that have the
corresponding private key can read the original message contents::

    use Symfony\Component\Mime\Crypto\SMimeEncrypter;
    use Symfony\Component\Mime\Email;

    $email = new Email()
        ->from('hello@example.com')
        // ...
        ->html('...');

    $encrypter = new SMimeEncrypter('/path/to/certificate.crt');
    $encryptedEmail = $encrypter->encrypt($email);
    // now use the Mailer component to send this $encryptedEmail instead of the original email

You can pass more than one certificate to the ``SMimeEncrypter`` constructor
and it will select the appropriate certificate depending on the ``To`` option::

    $firstEmail = new Email()
        // ...
        ->to('jane@example.com');

    $secondEmail = new Email()
        // ...
        ->to('john@example.com');

    // the second optional argument of SMimeEncrypter defines which encryption algorithm is used
    // (it must be one of these constants: https://www.php.net/manual/en/openssl.ciphers.php)
    $encrypter = new SMimeEncrypter([
        // key = email recipient; value = path to the certificate file
        'jane@example.com' => '/path/to/first-certificate.crt',
        'john@example.com' => '/path/to/second-certificate.crt',
    ]);

    $firstEncryptedEmail = $encrypter->encrypt($firstEmail);
    $secondEncryptedEmail = $encrypter->encrypt($secondEmail);

Encrypting Messages Globally
............................

Instead of creating a new encrypter for each email, you can configure a global
S/MIME encrypter that applies to the messages having the ``X-SMime-Encrypt``
header::

    $email->getHeaders()->addTextHeader('X-SMime-Encrypt', 'true');

Enable it and define the certificates of the recipients:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        framework:
            mailer:
                smime_encrypter:
                    enabled: true
                    # email address => path to its certificate
                    certificates:
                        'jane@example.com': '%kernel.project_dir%/var/certificates/jane.crt'
                        'john@example.com': '%kernel.project_dir%/var/certificates/john.crt'
                    # what to do if some recipients have no certificate
                    on_missing_certificate: 'fail'

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'mailer' => [
                    'smime_encrypter' => [
                        'enabled' => true,
                        // email address => path to its certificate
                        'certificates' => [
                            'jane@example.com' => '%kernel.project_dir%/var/certificates/jane.crt',
                            'john@example.com' => '%kernel.project_dir%/var/certificates/john.crt',
                        ],
                        // what to do if some recipients have no certificate
                        'on_missing_certificate' => 'fail',
                    ],
                ],
            ],
        ]);

.. versionadded:: 8.2

    The ``certificates`` and ``on_missing_certificate`` options were introduced
    in Symfony 8.2.

The ``on_missing_certificate`` option defines what happens when some recipients
have no certificate:

``send_unencrypted`` (default)
    Send the message unencrypted to all recipients. This behavior is deprecated,
    so set the option to one of the other values.
``fail``
    Throw an exception, so the message is not sent.
``encrypt``
    Encrypt the message for the recipients that have a certificate. The other
    recipients still receive it, but they can't read it.
``skip``
    Encrypt the message for the recipients that have a certificate and remove
    the other recipients from the envelope. If you also set the
    ``envelope.recipients`` option (see :ref:`mailer-configure-email-globally`),
    its value replaces this filtered list of recipients.

When no recipient has a certificate, ``encrypt`` and ``skip`` also throw an
exception, so the message is never sent unencrypted.

.. deprecated:: 8.2

    The ``send_unencrypted`` value of the ``on_missing_certificate`` option was
    deprecated in Symfony 8.2.

To change this behavior for a single message, use it as the value of the
``X-SMime-Encrypt`` header::

    // the header accepts 'fail', 'encrypt' and 'skip'; any other value
    // (e.g. 'true' or 'send_unencrypted') applies the configured behavior
    $email->getHeaders()->addTextHeader('X-SMime-Encrypt', 'skip');

Set the ``encrypt_for_sender`` option to ``true`` to also encrypt the message
with the certificate of the envelope sender (when there's a certificate for that
address), so the sender can read the message too. This option is disabled by
default because it gives one more person access to the message contents.

.. versionadded:: 8.2

    The ``encrypt_for_sender`` option was introduced in Symfony 8.2.

Instead of listing the certificates in the ``certificates`` option, you can set
the ``repository`` option to the ID of a service (e.g.
``App\Security\LocalFileCertificateRepository``) that finds them (you can't use
both options at the same time). This service must implement
:class:`Symfony\\Component\\Mailer\\EventListener\\SmimeCertificateRepositoryInterface`.
This interface requires only one method: ``findCertificatePathFor()``, which must
return the file path to the certificate associated with the given email address::

    namespace App\Security;

    use Symfony\Component\DependencyInjection\Attribute\Autowire;
    use Symfony\Component\Mailer\EventListener\SmimeCertificateRepositoryInterface;

    class LocalFileCertificateRepository implements SmimeCertificateRepositoryInterface
    {
        public function __construct(
            #[Autowire(param: 'kernel.project_dir')]
            private readonly string $projectDir
        ){}

        public function findCertificatePathFor(string $email): ?string
        {
            $hash = hash('sha256', strtolower(trim($email)));
            $path = sprintf('%s/storage/%s.crt', $this->projectDir, $hash);

            return file_exists($path) ? $path : null;
        }
    }

PGP/MIME Signing and Encryption
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    PGP/MIME signing and encryption were introduced in Symfony 8.2.

.. warning::

    The PGP/MIME classes are marked as ``@experimental``, so they might change
    without prior notice in future Symfony versions.

Use `PGP/MIME`_ instead of S/MIME when your recipients use OpenPGP keys rather
than X.509 certificates. It doesn't need the OpenSSL PHP extension: it
runs the ``gpg`` binary through the :doc:`Process component </components/process>`,
so both must be available on the machine that sends the emails. All keys are
passed as paths to ASCII armored key files.

.. warning::

    Only the body of the message is protected. Headers such as ``Subject``,
    ``From`` and ``To`` are still sent in cleartext, as defined by PGP/MIME.
    Don't put private information in the subject of encrypted emails.

Use the :class:`Symfony\\Component\\Mime\\Crypto\\PgpSigner` and
:class:`Symfony\\Component\\Mime\\Crypto\\PgpEncrypter` classes to sign and
encrypt a message by yourself::

    use Symfony\Component\Mime\Crypto\PgpEncrypter;
    use Symfony\Component\Mime\Crypto\PgpSigner;
    use Symfony\Component\Mime\Email;

    $email = new Email()
        ->from('hello@example.com')
        ->to('alice@example.com')
        // ...
        ->html('...');

    // the public key is optional; when given, it's attached to the message and
    // included in the signed content (the secret key is always used to sign)
    $secretKeyPath = '/path/to/secret-key.asc';
    $publicKeyPath = '/path/to/public-key.asc';
    $signer = new PgpSigner($secretKeyPath, $publicKeyPath, 'the-passphrase');
    $signedEmail = $signer->sign($email);

    // recipient keys are passed to encrypt() instead of the constructor, so you
    // can reuse the same encrypter for messages sent to different recipients
    $encrypter = new PgpEncrypter();
    $encryptedEmail = $encrypter->encrypt($signedEmail, [
        // key = recipient email address; value = path to their public key file
        'alice@example.com' => '/path/to/alice.asc',
    ]);

    // now use the Mailer component to send this $encryptedEmail
    // instead of the original email

Both classes accept an array of options as their last argument. Use it to
change the ``binary`` path of ``gpg`` and the ``timeout`` of the process (in
seconds), the ``digest_algorithm`` used by the signer and the
``cipher_algorithm`` used by the encrypter. The encrypter also accepts the
``hide_recipients`` option explained below.

Signing and Encrypting Messages Globally with PGP/MIME
......................................................

Instead of signing and encrypting each message by yourself, you can configure a
global PGP/MIME signer and encrypter. Unlike the S/MIME signer, they don't apply
to every message: add the ``X-Pgp-Sign`` and/or ``X-Pgp-Encrypt`` headers to
the messages that you want to protect::

    $email->getHeaders()->addTextHeader('X-Pgp-Sign', 'true');
    $email->getHeaders()->addTextHeader('X-Pgp-Encrypt', 'true');

Then, enable the ``pgp_signer`` and ``pgp_encrypter`` options and define where
the public keys of the recipients come from:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        framework:
            mailer:
                pgp_signer:
                    enabled: true
                    secret_key: '%kernel.project_dir%/config/pgp/private.asc'
                    passphrase: '%env(PGP_PASSPHRASE)%'
                    # SHA224, SHA256, SHA384 or SHA512 (default)
                    digest_algorithm: 'SHA512'
                pgp_encrypter:
                    enabled: true
                    # define the public keys of the recipients explicitly...
                    keys:
                        'alice@example.com': '%kernel.project_dir%/config/pgp/alice.asc'
                    # ...or get them from a service (you can't use both options)
                    # repository: App\Pgp\PublicKeyRepository
                    on_missing_key: 'fail'
                    cipher_algorithm: 'AES256'

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        // use App\Pgp\PublicKeyRepository;

        return App::config([
            'framework' => [
                'mailer' => [
                    'pgp_signer' => [
                        'enabled' => true,
                        'secret_key' => '%kernel.project_dir%/config/pgp/private.asc',
                        'passphrase' => env('PGP_PASSPHRASE'),
                        // SHA224, SHA256, SHA384 or SHA512 (default)
                        'digest_algorithm' => 'SHA512',
                    ],
                    'pgp_encrypter' => [
                        'enabled' => true,
                        // define the public keys of the recipients explicitly...
                        'keys' => [
                            'alice@example.com' => '%kernel.project_dir%/config/pgp/alice.asc',
                        ],
                        // ...or get them from a service (you can't use both options)
                        // 'repository' => PublicKeyRepository::class,
                        'on_missing_key' => 'fail',
                        'cipher_algorithm' => 'AES256',
                    ],
                ],
            ],
        ]);

The ``repository`` option is the ID of a service that implements
:class:`Symfony\\Component\\Mailer\\EventListener\\PgpPublicKeyRepositoryInterface`.
Its only method, ``findPublicKeyPathFor()``, returns the path to the public key
of the given email address, or ``null`` when there's no key for it (it works like
the S/MIME certificate repository shown in the previous section).

Symfony removes both headers from the message before sending it. When you use
both, the message is signed first and encrypted afterwards. This happens after
rendering the contents of :ref:`templated emails <mailer-twig>` and before the
message logger collects the message, so the profiler and the mailer test
assertions only see the protected message.

The ``on_missing_key`` option defines what to do when some recipient has no
public key:

``fail`` (default)
    Throw an exception that lists all the recipients without a key.
``encrypt``
    Encrypt for the recipients that have a key. The others still receive the
    message, but they can't read it.
``skip``
    Encrypt for the recipients that have a key and remove the others from the
    envelope.

The message is never sent unencrypted: if no recipient has a key, an exception
is thrown in all modes. To override the configured mode for a single message,
set the value of the ``X-Pgp-Encrypt`` header to ``fail``, ``encrypt`` or
``skip``.

.. note::

    The ``skip`` mode removes recipients from the envelope, but the
    ``framework.mailer.envelope.recipients`` option is applied afterwards and
    overrides that list.

By default, the message is only encrypted for its recipients. Enable the
``encrypt_for_sender`` option to also encrypt it with the public key of the
sender address (if any), so the sender can read the messages they sent. This
option is disabled by default because it increases the number of people who can
decrypt the message.

The encrypted message also includes the key IDs of the recipients, except for
the recipients listed in the ``Bcc`` header, which are always hidden so the
message doesn't reveal the blind copy list. Enable the ``hide_recipients``
option to hide the key IDs of all the recipients.

.. note::

    The global listeners run in this order: S/MIME or PGP/MIME signing, S/MIME
    or PGP/MIME encryption (so the signature is encrypted too) and DKIM signing
    (so it signs the message that is actually sent). Use their ``PRIORITY``
    constants (e.g. ``SmimeEncryptedMessageListener::PRIORITY``) to run your own
    ``MessageEvent`` listeners before or after them.

    .. versionadded:: 8.2

        The ``PRIORITY`` constants of the signing and encryption listeners, and
        this execution order, were introduced in Symfony 8.2.

.. _multiple-email-transports:

Multiple Email Transports
-------------------------

You may want to use more than one mailer transport for delivery of your messages.
This can be configured by replacing the ``dsn`` configuration entry with a
``transports`` entry, like:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        framework:
            mailer:
                transports:
                    main: '%env(MAILER_DSN)%'
                    alternative: '%env(MAILER_DSN_IMPORTANT)%'

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'mailer' => [
                    'transports' => [
                        'main' => env('MAILER_DSN'),
                        'alternative' => env('MAILER_DSN_IMPORTANT'),
                    ],
                ],
            ],
        ]);

By default, the first transport is used. The other transports can be selected by
adding an ``X-Transport`` header (which Mailer will remove automatically from
the final email)::

    // Send using the first transport ("main"):
    $mailer->send($email);

    // ... or use the transport "alternative":
    $email->getHeaders()->addTextHeader('X-Transport', 'alternative');
    $mailer->send($email);

.. _mailer-rate-limiting:

Rate Limiting Email Transports
------------------------------

.. versionadded:: 8.2

    The ``rate_limiter`` option of mailer transports was introduced in
    Symfony 8.2.

Email providers often limit how many messages you can send in a given period
(e.g. 500 emails per hour on some shared hosting services). Instead of rate
limiting all your emails at once, you can throttle each transport on its own
by setting its ``rate_limiter`` option to the name of a
:doc:`rate limiter </rate_limiter>`:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        framework:
            mailer:
                transports:
                    main:
                        dsn: '%env(MAILER_DSN)%'
                        rate_limiter: main_mailer
                    # transports without a rate_limiter are not throttled
                    alternative: '%env(MAILER_DSN_IMPORTANT)%'

            rate_limiter:
                main_mailer:
                    policy: 'fixed_window'
                    limit: 500
                    interval: '60 minutes'

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'mailer' => [
                    'transports' => [
                        'main' => [
                            'dsn' => env('MAILER_DSN'),
                            'rate_limiter' => 'main_mailer',
                        ],
                        // transports without a rate_limiter are not throttled
                        'alternative' => env('MAILER_DSN_IMPORTANT'),
                    ],
                ],
                'rate_limiter' => [
                    'main_mailer' => [
                        'policy' => 'fixed_window',
                        'limit' => 500,
                        'interval' => '60 minutes',
                    ],
                ],
            ],
        ]);

This option is only available in the ``transports`` option (use it even if
your application has a single transport) and it's ignored by the
:ref:`failover and round-robin transports <mailer-high-availability>`.

When the limit is reached, the transport throws a
:class:`Symfony\\Component\\RateLimiter\\Exception\\RateLimitExceededException`
instead of sending the email, so your application must handle it. If you send
emails :ref:`asynchronously <mailer-sending-messages-async>`, Messenger catches
that exception and retries the message when the rate limiter accepts new emails
again.

.. _mailer-sending-messages-async:

Sending Messages Async
----------------------

When you call ``$mailer->send($email)``, the email is sent to the transport immediately.
To improve performance, you can use :doc:`Messenger </messenger>` to send
the messages later via a Messenger transport.

Start by following the :doc:`Messenger </messenger>` documentation and configuring
a transport. Once everything is set up, when you call ``$mailer->send()``, a
:class:`Symfony\\Component\\Mailer\\Messenger\\SendEmailMessage` message will
be dispatched through the default message bus (``messenger.default_bus``). Assuming
you have a transport called ``async``, you can route the message there:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/messenger.yaml
        framework:
            messenger:
                transports:
                    async: "%env(MESSENGER_TRANSPORT_DSN)%"

                routing:
                    'Symfony\Component\Mailer\Messenger\SendEmailMessage': async

    .. code-block:: php

        // config/packages/messenger.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Symfony\Component\Mailer\Messenger\SendEmailMessage;

        return App::config([
            'framework' => [
                'messenger' => [
                    'transports' => [
                        'async' => env('MESSENGER_TRANSPORT_DSN'),
                    ],
                    'routing' => [
                        SendEmailMessage::class => 'async',
                    ],
                ],
            ],
        ]);

Thanks to this, instead of being delivered immediately, messages will be sent
to the transport to be handled later (see :ref:`messenger-worker`). Note that
the "rendering" of the email (computed headers, body rendering, ...) is also
deferred and will only happen right before the email is sent by the Messenger
handler.

When sending an email asynchronously, its instance must be serializable.
This is always the case for :class:`Symfony\\Component\\Mailer\\Mailer`
instances, but when sending a
:class:`Symfony\\Bridge\\Twig\\Mime\\TemplatedEmail`, you must ensure that
the ``context`` is serializable. If you have non-serializable variables,
like Doctrine entities, either replace them with more specific variables or
render the email before calling ``$mailer->send($email)``::

    use Symfony\Component\Mailer\MailerInterface;
    use Symfony\Component\Mime\BodyRendererInterface;

    public function action(MailerInterface $mailer, BodyRendererInterface $bodyRenderer): void
    {
        $email = new TemplatedEmail()
            ->htmlTemplate($template)
            ->context($context)
        ;
        $bodyRenderer->render($email);

        $mailer->send($email);
    }

You can configure which bus is used to dispatch the message using the ``message_bus`` option.
You can also set this to ``false`` to call the Mailer transport directly and
disable asynchronous delivery.

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        framework:
            mailer:
                message_bus: app.another_bus

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'mailer' => [
                    'message_bus' => 'app.another_bus',
                ],
            ],
        ]);

.. note::

    In cases of long-running scripts, and when Mailer uses the
    :class:`Symfony\\Component\\Mailer\\Transport\\Smtp\\SmtpTransport`
    you may manually disconnect from the SMTP server to avoid keeping
    an open connection to the SMTP server in between sending emails.
    You can do so by using the ``stop()`` method.

You can also select the transport by adding an ``X-Bus-Transport`` header (which
will be removed automatically from the final message)::

    // Use the bus transport "app.another_bus":
    $email->getHeaders()->addTextHeader('X-Bus-Transport', 'app.another_bus');
    $mailer->send($email);

.. _mailer-serializing-messages:

Serializing Email Messages
--------------------------

Email messages created with either the ``Email`` or the low-level
:ref:`Message <mailer-raw-messages>` classes can be serialized because they
are simple data objects::

    $email = new Email()
        ->from('fabien@symfony.com')
        // ...
    ;

    $serializedEmail = serialize($email);

A common use case is to store serialized email messages, include them in a
message sent with the :doc:`Messenger component </messenger>` and recreate
them later when sending them. Use the
:class:`Symfony\\Component\\Mime\\RawMessage` class to recreate email messages
from their serialized contents::

    use Symfony\Component\Mime\RawMessage;

    // ...
    $serializedEmail = serialize($email);

    // later, recreate the original message to actually send it
    $message = new RawMessage(unserialize($serializedEmail));

.. _mailer-tags-metadata:

Adding Tags and Metadata to Emails
----------------------------------

Certain 3rd party transports support email *tags* and *metadata*, which can be used
for grouping, tracking and workflows. You can add those by using the
:class:`Symfony\\Component\\Mailer\\Header\\TagHeader` and
:class:`Symfony\\Component\\Mailer\\Header\\MetadataHeader` classes. If your transport
supports headers, it will convert them to their appropriate format::

    use Symfony\Component\Mailer\Header\MetadataHeader;
    use Symfony\Component\Mailer\Header\TagHeader;

    $email->getHeaders()->add(new TagHeader('password-reset'));
    $email->getHeaders()->add(new MetadataHeader('Color', 'blue'));
    $email->getHeaders()->add(new MetadataHeader('Client-ID', '12345'));

If your transport does not support tags and metadata, they will be added as custom headers:

.. code-block:: text

    X-Tag: password-reset
    X-Metadata-Color: blue
    X-Metadata-Client-ID: 12345

The following transports currently support tags and metadata:

* Brevo
* Mailgun
* Mailtrap
* Mandrill
* Postmark
* Sendgrid

The following transports only support tags:

* MailerSend
* MailPace
* Resend

.. versionadded:: 8.2

    Tag support for ``MailerSend`` was introduced in Symfony 8.2.

The following transports only support metadata:

* Amazon SES (note that Amazon refers to this feature as "tags", but Symfony
  calls it "metadata" because it contains a key and a value)

.. _mailer-tracking:

Controlling Open and Click Tracking
-----------------------------------

.. versionadded:: 8.2

    The ``TrackingHeader`` class and the ``framework.mailer.tracking`` option
    were introduced in Symfony 8.2.

Most third-party providers can track when an email is opened and when its links
are clicked. This is usually a global setting of your provider account, but
privacy laws may require you to let each user refuse it. Add a
:class:`Symfony\\Component\\Mailer\\Header\\TrackingHeader` to control both
kinds of tracking for a specific email, regardless of the provider. Its first
argument controls open tracking and the second one, click tracking::

    use Symfony\Component\Mailer\Header\TrackingHeader;

    // disable both open and click tracking for this email
    $email->getHeaders()->add(new TrackingHeader(false, false));

    // enable click tracking and keep the provider default for open tracking
    $email->getHeaders()->add(new TrackingHeader(null, true));

Passing ``null`` keeps the setting of your provider account for that kind of
tracking. The :ref:`supported transports <mailer-tracking-transports>` turn this
header into the native option of their provider. Other transports send it as a
regular ``X-Track: opens=false; clicks=false`` header, which has no effect.

.. note::

    A provider-specific header or setting defined explicitly in the email
    always takes precedence over ``TrackingHeader``.

Setting a Default for All Emails
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When tracking depends on user consent, the safest approach is to disable it for
all emails and enable it only in the emails that need it. In Symfony
applications, use the :ref:`framework.mailer.tracking <reference-mailer-tracking>`
option. In other applications, register a
:class:`Symfony\\Component\\Mailer\\EventListener\\MessageListener` that adds
an ``X-Track`` header to all emails:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        framework:
            mailer:
                tracking:
                    opens: false
                    clicks: false

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'mailer' => [
                    'tracking' => [
                        'opens' => false,
                        'clicks' => false,
                    ],
                ],
            ],
        ]);

    .. code-block:: php-standalone

        use Symfony\Component\EventDispatcher\EventDispatcher;
        use Symfony\Component\Mailer\EventListener\MessageListener;
        use Symfony\Component\Mailer\Mailer;
        use Symfony\Component\Mailer\Transport;
        use Symfony\Component\Mime\Header\Headers;

        $headers = new Headers()
            ->addTextHeader('X-Track', 'opens=false; clicks=false');

        $dispatcher = new EventDispatcher();
        $dispatcher->addSubscriber(new MessageListener($headers));

        // the transport dispatches the event, so it needs the dispatcher
        $transport = Transport::fromDsn('...', $dispatcher);
        $mailer = new Mailer($transport);

A ``TrackingHeader`` added to an email always overrides this default.

.. _mailer-tracking-transports:

Supported Transports
~~~~~~~~~~~~~~~~~~~~

=============  ===  ====
Transport      API  SMTP
=============  ===  ====
AhaSend        yes  yes
Azure          yes  n/a
Brevo          yes  no
Infobip        yes  yes
Mailchimp      yes  yes
MailerSend     yes  no
Mailgun        yes  yes
Mailjet        yes  yes
Postmark       yes  yes
Sendgrid       yes  yes
Zoho CPaaS     yes  yes
=============  ===  ====

Some providers behave differently:

* **Azure** has a single toggle for both kinds of tracking: setting either flag
  to ``false`` disables both;
* **Brevo** doesn't disable tracking, it anonymizes the tracked events instead;
* **Mailchimp** (Mandrill) over SMTP only accepts a list of tracking features
  to enable, so a ``null`` flag is disabled when the other one is set explicitly.

Resend and Mailtrap configure tracking per domain, Amazon SES via configuration
sets (the ``X-SES-CONFIGURATION-SET`` header) and MailPace doesn't track emails,
so the header has no effect on them.

Draft Emails
------------

:class:`Symfony\\Component\\Mime\\DraftEmail` is a special instance of
:class:`Symfony\\Component\\Mime\\Email`. Its purpose is to build an email
(with body, attachments, etc.) and make it available to download as an ``.eml``
file with the ``X-Unsent`` header. Many email clients can open these files and
interpret them as *draft emails*. You can use these to create advanced ``mailto:`` links.

Here's an example of making one available to download::

    // src/Controller/DownloadEmailController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\HttpFoundation\ResponseHeaderBag;
    use Symfony\Component\Mime\DraftEmail;
    use Symfony\Component\Routing\Attribute\Route;

    class DownloadEmailController extends AbstractController
    {
        #[Route('/download-email')]
        public function __invoke(): Response
        {
            $message = new DraftEmail()
                ->html($this->renderView(/* ... */))
                ->addPart(/* ... */)
            ;

            $response = new Response($message->toString());
            $contentDisposition = $response->headers->makeDisposition(
                ResponseHeaderBag::DISPOSITION_ATTACHMENT,
                'download.eml'
            );
            $response->headers->set('Content-Type', 'message/rfc822');
            $response->headers->set('Content-Disposition', $contentDisposition);

            return $response;
        }
    }

.. note::

    As :class:`Symfony\\Component\\Mime\\DraftEmail` objects can be created
    without a To/From, they cannot be sent with the mailer.

Mailer Events
-------------

MessageEvent
~~~~~~~~~~~~

**Event Class**: :class:`Symfony\\Component\\Mailer\\Event\\MessageEvent`

``MessageEvent`` allows changing the Mailer message and the envelope before
the email is sent::

    use Symfony\Component\EventDispatcher\EventSubscriberInterface;
    use Symfony\Component\Mailer\Event\MessageEvent;
    use Symfony\Component\Mime\Email;

    public function onMessage(MessageEvent $event): void
    {
        $message = $event->getMessage();
        if (!$message instanceof Email) {
            return;
        }
        // do something with the message (logging, ...)

        // and/or add some Messenger stamps
        $event->addStamp(new SomeMessengerStamp());
    }

If you want to stop the Message from being sent, call ``reject()`` (it will
also stop the event propagation)::

    use Symfony\Component\Mailer\Event\MessageEvent;

    public function onMessage(MessageEvent $event): void
    {
        $event->reject();
    }

Execute this command to find out which listeners are registered for this event
and their priorities:

.. code-block:: terminal

    $ php bin/console debug:event-dispatcher "Symfony\Component\Mailer\Event\MessageEvent"

.. _mailer-sent-message-event:

SentMessageEvent
~~~~~~~~~~~~~~~~

**Event Class**: :class:`Symfony\\Component\\Mailer\\Event\\SentMessageEvent`

``SentMessageEvent`` allows you to act on the :class:`Symfony\\Component\\Mailer\\SentMessage`
class to access the original message (``getOriginalMessage()``) and some
:ref:`debugging information <mailer-debugging-emails>` (``getDebug()``) such as
the HTTP calls made by the HTTP transports, which is useful for debugging errors::

    use Symfony\Component\EventDispatcher\EventSubscriberInterface;
    use Symfony\Component\Mailer\Event\SentMessageEvent;

    public function onMessage(SentMessageEvent $event): void
    {
        $message = $event->getMessage();

        // do something with the message (e.g. get its id)
    }

Execute this command to find out which listeners are registered for this event
and their priorities:

.. code-block:: terminal

    $ php bin/console debug:event-dispatcher "Symfony\Component\Mailer\Event\SentMessageEvent"

.. _mailer-failed-message-event:

FailedMessageEvent
~~~~~~~~~~~~~~~~~~

**Event Class**: :class:`Symfony\\Component\\Mailer\\Event\\FailedMessageEvent`

``FailedMessageEvent`` allows acting on the initial message in case of a failure
and some :ref:`debugging information <mailer-debugging-emails>` (``getDebug()``)
such as the HTTP calls made by the HTTP transports, which is useful for debugging errors::

    use Symfony\Component\EventDispatcher\EventSubscriberInterface;
    use Symfony\Component\Mailer\Event\FailedMessageEvent;
    use Symfony\Component\Mailer\Exception\TransportExceptionInterface;

    public function onMessage(FailedMessageEvent $event): void
    {
        // e.g you can get more information on this error when sending an email
        $error = $event->getError();
        if ($error instanceof TransportExceptionInterface) {
            $error->getDebug();
        }

        // do something with the message
    }

Execute this command to find out which listeners are registered for this event
and their priorities:

.. code-block:: terminal

    $ php bin/console debug:event-dispatcher "Symfony\Component\Mailer\Event\FailedMessageEvent"

Development & Debugging
-----------------------

.. _mail-catcher:

Enabling an Email Catcher
~~~~~~~~~~~~~~~~~~~~~~~~~

When developing locally, it is recommended to use an email catcher: a fake SMTP
server that stores the emails sent by your application and shows them in a web
interface, instead of delivering them to the real recipients.

If you have enabled Docker support via Symfony recipes, the ``symfony/mailer``
recipe adds a `Mailpit`_ service to your Docker Compose configuration. In
addition, if you are using the :doc:`Symfony CLI </setup/symfony_cli>` tool,
the mailer DSN is automatically exposed via the
:ref:`symfony binary Docker integration <symfony-server-docker>`, so you don't
need to configure anything else.

If you don't use Docker, install and run an email catcher yourself and point the
mailer DSN to its SMTP port. For example, `Mailpit`_ is a single binary that
listens for SMTP connections on port ``1025`` and serves its web interface on
port ``8025``:

.. code-block:: env

    # .env.local
    MAILER_DSN=smtp://localhost:1025

Open ``http://localhost:8025`` to see the emails sent by your application.
Other popular email catchers are `MailCatcher`_, `MailDev`_ and `Mailtrap Local`_.

Sending Test Emails
~~~~~~~~~~~~~~~~~~~

Symfony provides a command to send emails, which is useful during development
to test if sending emails works correctly:

.. code-block:: terminal

    # the only mandatory argument is the recipient address
    # (check the command help to learn about its options)
    $ php bin/console mailer:test someone@example.com

This command bypasses the :doc:`Messenger bus </messenger>`, if configured, so
you can test emails even when the Messenger consumer is not running.

Disabling Delivery
~~~~~~~~~~~~~~~~~~

While developing (or testing), you may want to disable delivery of messages
entirely. You can do this by using ``null://null`` as the mailer DSN, either in
your :ref:`.env configuration files <configuration-multiple-env-files>` or in
the mailer configuration file (e.g. in the ``dev`` or ``test`` environments):

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        when@dev:
            framework:
                mailer:
                    dsn: 'null://null'

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'when@dev' => [
                'framework' => [
                    'mailer' => [
                        'dsn' => 'null://null',
                    ],
                ],
            ],
        ]);

.. note::

    If you're using Messenger and routing to a transport, the message will *still*
    be sent to that transport.

Always Send to the Same Address
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Instead of disabling delivery entirely, you might want to *always* send emails to
a specific address, instead of the *real* address:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        when@dev:
            framework:
                mailer:
                    envelope:
                        recipients: ['youremail@example.com']

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'when@dev' => [
                'framework' => [
                    'mailer' => [
                        'envelope' => [
                            'recipients' => ['youremail@example.com'],
                        ],
                    ],
                ],
            ],
        ]);

Use the ``allowed_recipients`` option to define specific addresses that should
still receive their original emails. These messages will also be sent to the
address(es) defined in ``recipients``, as with all other emails:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        when@dev:
            framework:
                mailer:
                    envelope:
                        recipients: ['youremail@example.com']
                        allowed_recipients:
                            - 'internal@example.com'
                            # you can also use regular expressions to define allowed recipients
                            - 'internal-.*@example.(com|fr)'

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'when@dev' => [
                'framework' => [
                    'mailer' => [
                        'envelope' => [
                            'recipients' => ['youremail@example.com'],
                            'allowed_recipients' => [
                                'internal@example.com',
                                // you can also use regular expressions to define allowed recipients
                                'internal-.*@example.(com|fr)',
                            ],
                        ],
                    ],
                ],
            ],
        ]);

With this configuration, all emails will be sent to ``youremail@example.com``.
Additionally, emails sent to ``internal@example.com``, ``internal-monitoring@example.fr``,
etc., will also be delivered to those addresses.

If the addresses change depending on the environment or the developer, define
them in an environment variable and use the ``csv``
:ref:`env var processor <env-var-processors>` to turn its value into a list:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        when@dev:
            framework:
                mailer:
                    envelope:
                        # e.g. MAILER_RECIPIENTS=alice@example.com,bob@example.com
                        recipients: '%env(csv:MAILER_RECIPIENTS)%'
                        # you can also combine fixed addresses and env vars:
                        # recipients: ['youremail@example.com', '%env(csv:MAILER_RECIPIENTS)%']

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'when@dev' => [
                'framework' => [
                    'mailer' => [
                        'envelope' => [
                            // e.g. MAILER_RECIPIENTS=alice@example.com,bob@example.com
                            'recipients' => env('MAILER_RECIPIENTS')->csv(),
                            // you can also combine fixed addresses and env vars:
                            // 'recipients' => ['youremail@example.com', env('MAILER_RECIPIENTS')->csv()],
                        ],
                    ],
                ],
            ],
        ]);

.. warning::

    Empty strings and ``null`` values are ignored. If the resulting list is empty
    (e.g. because ``MAILER_RECIPIENTS`` is empty), Symfony sends the emails to
    their *real* recipients.

.. versionadded:: 8.3

    Support for env var processors in the ``recipients`` option was introduced
    in Symfony 8.3.

Write a Functional Test
~~~~~~~~~~~~~~~~~~~~~~~

Symfony provides many :ref:`built-in mailer assertions <mailer-assertions>`
to functionally test that an email was sent, its contents or headers, etc.
They are available in test classes extending
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\KernelTestCase` or when using
the :class:`Symfony\\Bundle\\FrameworkBundle\\Test\\MailerAssertionsTrait`::

    // tests/Controller/MailControllerTest.php
    namespace App\Tests\Controller;

    use Symfony\Bundle\FrameworkBundle\Test\WebTestCase;

    class MailControllerTest extends WebTestCase
    {
        public function testMailIsSentAndContentIsOk(): void
        {
            $client = static::createClient();
            $client->request('GET', '/mail/send');
            self::assertResponseIsSuccessful();

            self::assertEmailCount(1); // use assertQueuedEmailCount() when using Messenger

            $email = self::getMailerMessage();

            self::assertEmailHtmlBodyContains($email, 'Welcome');
            self::assertEmailTextBodyContains($email, 'Welcome');
        }
    }

The mailer assertions also see the emails sent during the previous requests of
the same test, so you can follow a redirect before checking the emails::

    // this request sends an email and returns a redirect response
    $client->request('POST', '/contact', ['message' => 'Hello']);
    $client->followRedirect();

    // the email sent during the first request is still counted
    self::assertEmailCount(1);

If you check that a later request sends no email, take into account the emails
sent by the previous requests of the test.

.. versionadded:: 8.2

    Seeing the emails sent during the previous requests was introduced in
    Symfony 8.2.

.. _`AhaSend`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/AhaSend/README.md
.. _`Amazon SES`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Amazon/README.md
.. _`Azure`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Azure/README.md
.. _`App Password`: https://support.google.com/accounts/answer/185833
.. _`Brevo`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Brevo/README.md
.. _`Cloudflare`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Cloudflare/README.md
.. _`default_socket_timeout`: https://www.php.net/manual/en/filesystem.configuration.php#ini.default-socket-timeout
.. _`DKIM`: https://en.wikipedia.org/wiki/DomainKeys_Identified_Mail
.. _`download the foundation-emails.css file`: https://github.com/foundation/foundation-emails/blob/develop/dist/foundation-emails.css
.. _`Google Gmail`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Google/README.md
.. _`high availability`: https://en.wikipedia.org/wiki/High_availability
.. _`Infobip`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Infobip/README.md
.. _`Inky`: https://get.foundation/emails/docs/inky.html
.. _`league/html-to-markdown`: https://github.com/thephpleague/html-to-markdown
.. _`load balancing`: https://en.wikipedia.org/wiki/Load_balancing_(computing)
.. _`MailerSend`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/MailerSend/README.md
.. _`Mandrill`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Mailchimp/README.md
.. _`Mailgun`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Mailgun/README.md
.. _`Mailjet`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Mailjet/README.md
.. _`MailKite`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/MailKite/README.md
.. _`Mailpit`: https://github.com/axllent/mailpit
.. _`MailCatcher`: https://mailcatcher.me/
.. _`MailDev`: https://github.com/maildev/maildev
.. _`Mailtrap Local`: https://github.com/mailtrap/mailtrap-local
.. _`Markdown syntax`: https://commonmark.org/
.. _`Mailomat`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Mailomat/README.md
.. _`MailPace`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/MailPace/README.md
.. _`Microsoft Graph`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/MicrosoftGraph/README.md
.. _`OpenSSL PHP extension`: https://www.php.net/manual/en/book.openssl.php
.. _`PEM encoded`: https://en.wikipedia.org/wiki/Privacy-Enhanced_Mail
.. _`Postal`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Postal/README.md
.. _`Postmark`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Postmark/README.md
.. _`Mailtrap`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Mailtrap/README.md
.. _`PufferPost`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/PufferPost/README.md
.. _`Resend`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Resend/README.md
.. _`RFC 3986`: https://www.ietf.org/rfc/rfc3986.txt
.. _`S/MIME`: https://en.wikipedia.org/wiki/S/MIME
.. _`PGP/MIME`: https://datatracker.ietf.org/doc/html/rfc3156
.. _`Scaleway`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Scaleway/README.md
.. _`SendGrid`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Sendgrid/README.md
.. _`SendPulse`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/SendPulse/README.md
.. _`MJML`: https://github.com/mjmlio/mjml
.. _`RFC 5546`: https://www.ietf.org/rfc/rfc5546.txt
.. _`RFC 6047`: https://www.ietf.org/rfc/rfc6047.txt
.. _`Sweego`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/Sweego/README.md
.. _`TurboSMTP`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/TurboSmtp/README.md
.. _`Zoho CPaaS`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Mailer/Bridge/ZohoCpaas/README.md
.. _`RFC 5322`: https://www.ietf.org/rfc/rfc5322.txt
.. _`RFC 6854`: https://www.ietf.org/rfc/rfc6854.txt
