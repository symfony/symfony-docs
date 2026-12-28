Creating and Sending Notifications
==================================

Installation
------------

Current web applications use many different channels to send messages to
the users (e.g. SMS, Slack messages, emails, push notifications, etc.). The
Notifier component in Symfony is an abstraction on top of all these
channels. It provides a dynamic way to manage how the messages are sent.
Get the Notifier installed using:

.. code-block:: terminal

    $ composer require symfony/notifier

.. _channels-chatters-texters-email-and-browser:
.. _channels-chatters-texters-email-browser-and-push:

Channels
--------

Channels refer to the different mediums through which notifications can be delivered.
These channels include email, SMS, chat services, push notifications, etc. Each
channel can integrate with different providers (e.g. Slack or Twilio SMS) by
using transports.

The notifier component supports the following channels:

* :ref:`SMS channel <notifier-sms-channel>` sends notifications to phones via
  SMS messages;
* :ref:`Chat channel <notifier-chat-channel>` sends notifications to chat
  services like Slack and Telegram;
* :ref:`Email channel <notifier-email-channel>` integrates the :doc:`Symfony Mailer </mailer>`;
* Browser channel uses :ref:`flash messages <flash-messages>`.
* :ref:`Push channel <notifier-push-channel>` sends notifications to phones and
  browsers via push notifications.
* :ref:`Desktop channel <notifier-desktop-channel>` displays desktop notifications
  on the same host machine.

.. _notifier-sms-channel:

SMS Channel
~~~~~~~~~~~

The SMS channel uses :class:`Symfony\\Component\\Notifier\\Texter` classes
to send SMS messages to mobile phones. This feature requires subscribing to
a third-party service that sends SMS messages. Symfony provides integration
with a couple of popular SMS services:

.. warning::

    If any of the DSN values contains any character considered special in a
    URI (such as ``: / ? # [ ] @ ! $ & ' ( ) * + , ; =``), you must
    encode them. See `RFC 3986`_ for the full list of reserved characters or use the
    :phpfunction:`urlencode` function to encode them.

==================  ====================================================================================================================================
Service
==================  ====================================================================================================================================
`46elks`_           **Install**: ``composer require symfony/forty-six-elks-notifier`` \
                    **DSN**: ``forty-six-elks://API_USERNAME:API_PASSWORD@default?from=FROM`` \
                    **Webhook support**: No
`AllMySms`_         **Install**: ``composer require symfony/all-my-sms-notifier`` \
                    **DSN**: ``allmysms://LOGIN:APIKEY@default?from=FROM`` \
                    **Webhook support**: No
                    **Extra properties in SentMessage**: ``nbSms``, ``balance``, ``cost``
`AmazonSns`_        **Install**: ``composer require symfony/amazon-sns-notifier`` \
                    **DSN**: ``sns://ACCESS_KEY:SECRET_KEY@default?region=REGION`` \
                    **Webhook support**: No
`Bandwidth`_        **Install**: ``composer require symfony/bandwidth-notifier`` \
                    **DSN**: ``bandwidth://USERNAME:PASSWORD@default?from=FROM&account_id=ACCOUNT_ID&application_id=APPLICATION_ID&priority=PRIORITY`` \
                    **Webhook support**: No
`Brevo`_            **Install**: ``composer require symfony/brevo-notifier`` \
                    **DSN**: ``brevo://API_KEY@default?sender=SENDER`` \
                    **Webhook support**: No
`Clickatell`_       **Install**: ``composer require symfony/clickatell-notifier`` \
                    **DSN**: ``clickatell://ACCESS_TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`ContactEveryone`_  **Install**: ``composer require symfony/contact-everyone-notifier`` \
                    **DSN**: ``contact-everyone://TOKEN@default?diffusionname=DIFFUSION_NAME&category=CATEGORY`` \
                    **Webhook support**: No
`Esendex`_          **Install**: ``composer require symfony/esendex-notifier`` \
                    **DSN**: ``esendex://USER_NAME:PASSWORD@default?accountreference=ACCOUNT_REFERENCE&from=FROM`` \
                    **Webhook support**: No
`FakeSms`_          **Install**: ``composer require symfony/fake-sms-notifier`` \
                    **DSN**: ``fakesms+email://MAILER_SERVICE_ID?to=TO&from=FROM`` or ``fakesms+logger://default`` \
                    **Webhook support**: No
`Faraz SMS`_        **Install**: ``composer require symfony/faraz-sms-notifier`` \
                    **DSN**: ``farazsms://API_KEY@default?from=LINE_NUMBER`` \
                    **Webhook support**: No
`FreeMobile`_       **Install**: ``composer require symfony/free-mobile-notifier`` \
                    **DSN**: ``freemobile://LOGIN:API_KEY@default?phone=PHONE`` \
                    **Webhook support**: No
`GatewayApi`_       **Install**: ``composer require symfony/gateway-api-notifier`` \
                    **DSN**: ``gatewayapi://TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`GoIP`_             **Install**: ``composer require symfony/go-ip-notifier`` \
                    **DSN**: ``goip://USERNAME:PASSWORD@HOST:80?sim_slot=SIM_SLOT`` \
                    **Webhook support**: No
`Infobip`_          **Install**: ``composer require symfony/infobip-notifier`` \
                    **DSN**: ``infobip://AUTH_TOKEN@HOST?from=FROM`` \
                    **Webhook support**: No
`Iqsms`_            **Install**: ``composer require symfony/iqsms-notifier`` \
                    **DSN**: ``iqsms://LOGIN:PASSWORD@default?from=FROM`` \
                    **Webhook support**: No
`iSendPro`_         **Install**: ``composer require symfony/isendpro-notifier`` \
                    **DSN**: ``isendpro://ACCOUNT_KEY_ID@default?from=FROM&no_stop=NO_STOP&sandbox=SANDBOX`` \
                    **Webhook support**: No
`KazInfoTeh`_       **Install**: ``composer require symfony/kaz-info-teh-notifier`` \
                    **DSN**: ``kaz-info-teh://USERNAME:PASSWORD@default?sender=FROM`` \
                    **Webhook support**: No
`LightSms`_         **Install**: ``composer require symfony/light-sms-notifier`` \
                    **DSN**: ``lightsms://LOGIN:TOKEN@default?from=PHONE`` \
                    **Webhook support**: No
`Logger`_           **Install**: ``composer require symfony/logger-notifier`` \
                    **DSN**: ``logger://default`` \
                    **Webhook support**: No
`LOX24`_            **Install**: ``composer require symfony/lox24-notifier`` \
                    **DSN**: ``lox24://USER:TOKEN@default?from=FROM`` \
                    **Webhook support**: Yes
`Mailer`_           **Install**: ``composer require symfony/mailer-notifier`` \
                    **DSN**: ``mailer://default?to=TO&from=FROM`` \
                    **Webhook support**: No
`Mailjet`_          **Install**: ``composer require symfony/mailjet-notifier`` \
                    **DSN**: ``mailjet://TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`MessageBird`_      **Install**: ``composer require symfony/message-bird-notifier`` \
                    **DSN**: ``messagebird://TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`MessageMedia`_     **Install**: ``composer require symfony/message-media-notifier`` \
                    **DSN**: ``messagemedia://API_KEY:API_SECRET@default?from=FROM`` \
                    **Webhook support**: No
`Mobyt`_            **Install**: ``composer require symfony/mobyt-notifier`` \
                    **DSN**: ``mobyt://USER_KEY:ACCESS_TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`Octopush`_         **Install**: ``composer require symfony/octopush-notifier`` \
                    **DSN**: ``octopush://USERLOGIN:APIKEY@default?from=FROM&type=TYPE`` \
                    **Webhook support**: No
`OrangeSms`_        **Install**: ``composer require symfony/orange-sms-notifier`` \
                    **DSN**: ``orange-sms://CLIENT_ID:CLIENT_SECRET@default?from=FROM&sender_name=SENDER_NAME`` \
                    **Webhook support**: No
`OvhCloud`_         **Install**: ``composer require symfony/ovh-cloud-notifier`` \
                    **DSN**: ``ovhcloud://APPLICATION_KEY:APPLICATION_SECRET@default?consumer_key=CONSUMER_KEY&service_name=SERVICE_NAME`` \
                    **Webhook support**: No
                    **Extra properties in SentMessage**: ``totalCreditsRemoved``
`Plivo`_            **Install**: ``composer require symfony/plivo-notifier`` \
                    **DSN**: ``plivo://AUTH_ID:AUTH_TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`Prelude`_          **Install**: ``composer require symfony/prelude-notifier`` \
                    **DSN**: ``prelude://API_KEY@default?sender=FROM`` \
                    **Webhook support**: No
`Primotexto`_       **Install**: ``composer require symfony/primotexto-notifier`` \
                    **DSN**: ``primotexto://API_KEY@default?from=FROM`` \
                    **Webhook support**: No
`Redlink`_          **Install**: ``composer require symfony/redlink-notifier`` \
                    **DSN**: ``redlink://API_KEY:APP_KEY@default?from=SENDER_NAME&version=API_VERSION`` \
                    **Webhook support**: No
`RingCentral`_      **Install**: ``composer require symfony/ring-central-notifier`` \
                    **DSN**: ``ringcentral://API_TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`Sendberry`_        **Install**: ``composer require symfony/sendberry-notifier`` \
                    **DSN**: ``sendberry://USERNAME:PASSWORD@default?auth_key=AUTH_KEY&from=FROM`` \
                    **Webhook support**: No
`Sendinblue`_       **Install**: ``composer require symfony/sendinblue-notifier`` \
                    **DSN**: ``sendinblue://API_KEY@default?sender=PHONE`` \
                    **Webhook support**: No
`SimpleTextin`_     **Install**: ``composer require symfony/simple-textin-notifier`` \
                    **DSN**: ``simpletextin://API_KEY@default?from=FROM`` \
                    **Webhook support**: No
`Sinch`_            **Install**: ``composer require symfony/sinch-notifier`` \
                    **DSN**: ``sinch://ACCOUNT_ID:AUTH_TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`Sipgate`_          **Install**: ``composer require symfony/sipgate-notifier`` \
                    **DSN**: ``sipgate://TOKEN_ID:TOKEN@default?senderId=SENDER_ID`` \
                    **Webhook support**: No
`SmsSluzba`_        **Install**: ``composer require symfony/sms-sluzba-notifier`` \
                    **DSN**: ``sms-sluzba://USERNAME:PASSWORD@default`` \
                    **Webhook support**: No
`Smsapi`_           **Install**: ``composer require symfony/smsapi-notifier`` \
                    **DSN**: ``smsapi://TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`Smsbox`_           **Install**: ``composer require symfony/smsbox-notifier`` \
                    **DSN**: ``smsbox://APIKEY@default?mode=MODE&strategy=STRATEGY&sender=SENDER`` \
                    **Webhook support**: Yes
`SmsBiuras`_        **Install**: ``composer require symfony/sms-biuras-notifier`` \
                    **DSN**: ``smsbiuras://UID:API_KEY@default?from=FROM&test_mode=0`` \
                    **Webhook support**: No
`Smsc`_             **Install**: ``composer require symfony/smsc-notifier`` \
                    **DSN**: ``smsc://LOGIN:PASSWORD@default?from=FROM`` \
                    **Webhook support**: No
`SMSense`_          **Install**: ``composer require symfony/smsense-notifier`` \
                    **DSN**: ``smsense://API_TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`SMSFactor`_        **Install**: ``composer require symfony/sms-factor-notifier`` \
                    **DSN**: ``sms-factor://TOKEN@default?sender=SENDER&push_type=PUSH_TYPE`` \
                    **Webhook support**: No
`SMS Proxima`_      **Install**: ``composer require symfony/sms-proxima-notifier`` \
                    **DSN**: ``sms-proxima://TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`SpotHit`_          **Install**: ``composer require symfony/spot-hit-notifier`` \
                    **DSN**: ``spothit://TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`Sweego`_           **Install**: ``composer require symfony/sweego-notifier`` \
                    **DSN**: ``sweego://API_KEY@default?region=REGION&campaign_type=CAMPAIGN_TYPE`` \
                    **Webhook support**: Yes
`Telnyx`_           **Install**: ``composer require symfony/telnyx-notifier`` \
                    **DSN**: ``telnyx://API_KEY@default?from=FROM&messaging_profile_id=MESSAGING_PROFILE_ID`` \
                    **Webhook support**: No
`TurboSms`_         **Install**: ``composer require symfony/turbo-sms-notifier`` \
                    **DSN**: ``turbosms://AUTH_TOKEN@default?from=FROM`` \
                    **Webhook support**: No
`Twilio`_           **Install**: ``composer require symfony/twilio-notifier`` \
                    **DSN**: ``twilio://SID:TOKEN@default?from=FROM`` \
                    **Webhook support**: Yes
`Unifonic`_         **Install**: ``composer require symfony/unifonic-notifier`` \
                    **DSN**: ``unifonic://APP_SID@default?from=FROM`` \
                    **Webhook support**: No
`Vonage`_           **Install**: ``composer require symfony/vonage-notifier`` \
                    **DSN**: ``vonage://KEY:SECRET@default?from=FROM`` \
                    **Webhook support**: Yes
`Yunpian`_          **Install**: ``composer require symfony/yunpian-notifier`` \
                    **DSN**: ``yunpian://APIKEY@default`` \
                    **Webhook support**: No
==================  ====================================================================================================================================

.. versionadded:: 8.1

    The ``Prelude`` integration was introduced in Symfony 8.1.

.. versionadded:: 8.2

    The ``SMS Proxima`` integration was introduced in Symfony 8.2.

.. versionadded:: 8.3

    The ``Faraz SMS``, ``Logger`` and ``Mailer`` integrations were introduced in Symfony 8.3.

.. deprecated:: 8.3

    The ``FakeSms`` integration was deprecated in Symfony 8.3.

Use ``logger://default`` to log messages or ``mailer://default?to=TO&from=FROM``
to send them by email.

.. tip::

    Use :doc:`Symfony configuration secrets </configuration/secrets>` to securely
    store your API tokens.

.. tip::

    Some third party transports, when using the API, support status callbacks
    via webhooks. See the :doc:`Webhook documentation </webhook>` for more
    details.

To enable a texter, add the correct DSN in your ``.env`` file and
configure the ``texter_transports``:

.. code-block:: bash

    # .env
    TWILIO_DSN=twilio://SID:TOKEN@default?from=FROM

.. configuration-block::

    .. code-block:: yaml

        # config/packages/notifier.yaml
        framework:
            notifier:
                texter_transports:
                    twilio: '%env(TWILIO_DSN)%'

    .. code-block:: php

        // config/packages/notifier.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'notifier' => [
                    'texter_transports' => [
                        'twilio' => env('TWILIO_DSN'),
                    ],
                ],
            ],
        ]);

.. _sending-sms:

The :class:`Symfony\\Component\\Notifier\\TexterInterface` class allows you to
send SMS messages::

    // src/Controller/SecurityController.php
    namespace App\Controller;

    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Notifier\Message\SmsMessage;
    use Symfony\Component\Notifier\TexterInterface;
    use Symfony\Component\Routing\Attribute\Route;

    class SecurityController
    {
        #[Route('/login/success')]
        public function loginSuccess(TexterInterface $texter): Response
        {
            $options = new ProviderOptions()
                ->setPriority('high')
            ;

            $sms = new SmsMessage(
                // the phone number to send the SMS message to
                '+1411111111',
                // the message
                'A new login was detected!',
                // optionally, you can override the default "from" defined in transports
                '+1422222222',
                // you can also add an options object implementing MessageOptionsInterface
                $options
            );

            $sentMessage = $texter->send($sms);

            // ...
        }
    }

The ``send()`` method returns a variable of type
:class:`Symfony\\Component\\Notifier\\Message\\SentMessage` which provides
information such as the message ID and the original message contents.

.. _notifier-chat-channel:

Chat Channel
~~~~~~~~~~~~

.. warning::

    If any of the DSN values contains any character considered special in a
    URI (such as ``: / ? # [ ] @ ! $ & ' ( ) * + , ; =``), you must
    encode them. See `RFC 3986`_ for the full list of reserved characters or use the
    :phpfunction:`urlencode` function to encode them.

The chat channel is used to send chat messages to users by using
:class:`Symfony\\Component\\Notifier\\Chatter` classes. Symfony provides
integration with these chat services:

======================================   =====================================================================================
Service
======================================   =====================================================================================
`AmazonSns`_                             **Install**: ``composer require symfony/amazon-sns-notifier`` \
                                         **DSN**: ``sns://ACCESS_KEY:SECRET_KEY@default?region=REGION``
`Bluesky`_                               **Install**: ``composer require symfony/bluesky-notifier`` \
                                         **DSN**: ``bluesky://USERNAME:PASSWORD@default``
                                         **Extra properties in SentMessage**: ``cid``
`Chatwork`_                              **Install**: ``composer require symfony/chatwork-notifier`` \
                                         **DSN**: ``chatwork://API_TOKEN@default?room_id=ID``
`Discord`_                               **Install**: ``composer require symfony/discord-notifier`` \
                                         **DSN**: ``discord://TOKEN@default?webhook_id=ID``
`Facebook Page`_                         **Install**: ``composer require symfony/facebook-page-notifier`` \
                                         **DSN**: ``facebook-page://PAGE_ACCESS_TOKEN@default?page_id=PAGE_ID&api_version=API_VERSION``
`FakeChat`_                              **Install**: ``composer require symfony/fake-chat-notifier`` \
                                         **DSN**: ``fakechat+email://default?to=TO&from=FROM`` or ``fakechat+logger://default``
`Firebase`_                              **Install**: ``composer require symfony/firebase-notifier`` \
                                         **DSN**: ``firebase://CLIENT_EMAIL@default?project_id=PROJECT_ID&private_key_id=PRIVATE_KEY_ID&private_key=PRIVATE_KEY``
`GitHub`_                                **Install**: ``composer require symfony/github-notifier`` \
                                         **DSN**: ``github://ACCESS_TOKEN@default?repository=OWNER/NAME`` or ``github+discussion://ACCESS_TOKEN@default?repository_id=REPOSITORY_ID&category_id=CATEGORY_ID``
`GitLab`_                                **Install**: ``composer require symfony/gitlab-notifier`` \
                                         **DSN**: ``gitlab://ACCESS_TOKEN@default?project_id=PROJECT_ID``
`GoogleChat`_                            **Install**: ``composer require symfony/google-chat-notifier`` \
                                         **DSN**: ``googlechat://ACCESS_KEY:ACCESS_TOKEN@default/SPACE?thread_key=THREAD_KEY``
`Instagram`_                             **Install**: ``composer require symfony/instagram-notifier`` \
                                         **DSN**: ``instagram://ACCESS_TOKEN@default?user_id=USER_ID&api_version=API_VERSION``
`Jira`_                                  **Install**: ``composer require symfony/jira-notifier`` \
                                         **DSN**: ``jira://EMAIL:TOKEN@default?cloud_id=CLOUD_ID``
`LINE Bot`_                              **Install**: ``composer require symfony/line-bot-notifier`` \
                                         **DSN**: ``linebot://TOKEN@default?receiver=RECEIVER``
`LINE Notify`_                           **Install**: ``composer require symfony/line-notify-notifier`` \
                                         **DSN**: ``linenotify://TOKEN@default``
`LinkedIn`_                              **Install**: ``composer require symfony/linked-in-notifier`` \
                                         **DSN**: ``linkedin://TOKEN:USER_ID@default?author=AUTHOR``
`Logger`_                                **Install**: ``composer require symfony/logger-notifier`` \
                                         **DSN**: ``logger://default``
`Mailer`_                                **Install**: ``composer require symfony/mailer-notifier`` \
                                         **DSN**: ``mailer://default?to=TO&from=FROM``
`Mastodon`_                              **Install**: ``composer require symfony/mastodon-notifier`` \
                                         **DSN**: ``mastodon://ACCESS_TOKEN@HOST``
`Matrix`_                                **Install**: ``composer require symfony/matrix-notifier`` \
                                         **DSN**: ``matrix://HOST:PORT/?accessToken=ACCESSTOKEN&ssl=SSL``
`Mattermost`_                            **Install**: ``composer require symfony/mattermost-notifier`` \
                                         **DSN**: ``mattermost://ACCESS_TOKEN@HOST/PATH?channel=CHANNEL``
`Mercure`_                               **Install**: ``composer require symfony/mercure-notifier`` \
                                         **DSN**: ``mercure://HUB_ID?topic=TOPIC``
`MicrosoftTeams`_                        **Install**: ``composer require symfony/microsoft-teams-notifier`` \
                                         **DSN**: ``microsoftteams://default/PATH``
`RocketChat`_                            **Install**: ``composer require symfony/rocket-chat-notifier`` \
                                         **DSN**: ``rocketchat://TOKEN@ENDPOINT?channel=CHANNEL``
`Slack`_                                 **Install**: ``composer require symfony/slack-notifier`` \
                                         **DSN**: ``slack://TOKEN@default?channel=CHANNEL``
`Telegram`_                              **Install**: ``composer require symfony/telegram-notifier`` \
                                         **DSN**: ``telegram://TOKEN@default?channel=CHAT_ID``
`Threads`_                               **Install**: ``composer require symfony/threads-notifier`` \
                                         **DSN**: ``threads://ACCESS_TOKEN@default?user_id=USER_ID&api_version=API_VERSION``
`Trello`_                                **Install**: ``composer require symfony/trello-notifier`` \
                                         **DSN**: ``trello://API_KEY:TOKEN@default?id_list=ID_LIST``
`Twitter`_                               **Install**: ``composer require symfony/twitter-notifier`` \
                                         **DSN**: ``twitter://API_KEY:API_SECRET:ACCESS_TOKEN:ACCESS_SECRET@default``
`WhatsApp`_                              **Install**: ``composer require symfony/whats-app-notifier`` \
                                         **DSN**: ``whatsapp://TOKEN@default?phone_number_id=PHONE_NUMBER_ID``
`Zendesk`_                               **Install**: ``composer require symfony/zendesk-notifier`` \
                                         **DSN**: ``zendesk://EMAIL:TOKEN@SUBDOMAIN.zendesk.com``
`Zulip`_                                 **Install**: ``composer require symfony/zulip-notifier`` \
                                         **DSN**: ``zulip://EMAIL:TOKEN@HOST?channel=CHANNEL``
======================================   =====================================================================================

.. versionadded:: 8.2

    The ``WhatsApp``, ``Facebook Page``, ``Instagram``, and ``Threads``
    integrations and the ``author`` DSN option for the LinkedIn bridge were
    introduced in Symfony 8.2.

    The Firebase bridge now sends messages through the Firebase Cloud Messaging
    v1 API, which requires a DSN built from the credentials of a service
    account.

    The ``LineBotOptions`` class of the LINE Bot bridge, which sets the
    recipient of each message instead of the ``receiver`` of the DSN, was
    introduced in Symfony 8.2.

.. versionadded:: 8.3

    The ``GitHub``, ``GitLab``, ``Jira``, ``Logger``, ``Mailer`` and ``Trello``
    integrations and the ``altText()`` method of the ``InstagramOptions`` and
    ``ThreadsOptions`` classes were introduced in Symfony 8.3.

.. deprecated:: 8.3

    The ``FakeChat`` integration was deprecated in Symfony 8.3.

Use ``logger://default`` to log messages or ``mailer://default?to=TO&from=FROM``
to send them by email.

.. deprecated:: 8.2

    The ``firebase://USERNAME:PASSWORD@default`` DSN was deprecated in Symfony
    8.2, as the legacy Firebase API it relies on has been shut down.

    The `LINE Notify`_ integration is deprecated since Symfony 8.2, as the
    LINE Notify service has been shut down. Use the `LINE Bot`_ integration
    instead.

.. warning::

    By default, if you have the :doc:`Messenger component </messenger>` installed,
    the notifications will be sent through the MessageBus. If you don't have a
    :ref:`message consumer <messenger-worker>` running, messages will never be
    sent.

    To change this behavior, add the following configuration to send messages
    directly via the transport:

    .. code-block:: yaml

        # config/packages/notifier.yaml
        framework:
            notifier:
                message_bus: false

.. tip::

    When Messenger is enabled, each channel (email, SMS, chat, etc.) dispatches
    its own message independently on the bus. If one channel fails and you have
    configured a :ref:`failure transport <messenger-failure-transport>`, only
    that specific channel will be retried; the other channels won't be sent
    again. This is the recommended setup for multi-channel notifications.

Chatters are configured using the ``chatter_transports`` setting:

.. code-block:: bash

    # .env
    SLACK_DSN=slack://TOKEN@default?channel=CHANNEL

.. configuration-block::

    .. code-block:: yaml

        # config/packages/notifier.yaml
        framework:
            notifier:
                chatter_transports:
                    slack: '%env(SLACK_DSN)%'

    .. code-block:: php

        // config/packages/notifier.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'notifier' => [
                    'chatter_transports' => [
                        'slack' => env('SLACK_DSN'),
                    ],
                ],
            ],
        ]);

.. _sending-chat-messages:

The :class:`Symfony\\Component\\Notifier\\ChatterInterface` class allows
you to send messages to chat services::

    // src/Controller/CheckoutController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Notifier\ChatterInterface;
    use Symfony\Component\Notifier\Message\ChatMessage;
    use Symfony\Component\Routing\Attribute\Route;

    class CheckoutController extends AbstractController
    {
        #[Route('/checkout/thankyou')]
        public function thankyou(ChatterInterface $chatter): Response
        {
            $message = new ChatMessage('You got a new invoice for 15 EUR.')
                // if not set explicitly, the message is sent to the
                // default transport (the first one configured)
                ->transport('slack');

            $sentMessage = $chatter->send($message);

            // ...
        }
    }

The ``send()`` method returns a variable of type
:class:`Symfony\\Component\\Notifier\\Message\\SentMessage` which provides
information such as the message ID and the original message contents.

.. _notifier-email-channel:

Email Channel
~~~~~~~~~~~~~

The email channel uses the :doc:`Symfony Mailer </mailer>` to send
notifications using the special
:class:`Symfony\\Bridge\\Twig\\Mime\\NotificationEmail`. It is
required to install the Twig bridge along with the Inky and CSS Inliner
Twig extensions:

.. code-block:: terminal

    $ composer require symfony/twig-pack twig/cssinliner-extra twig/inky-extra

After this, :ref:`configure the mailer <mailer-transport-setup>`. You can
also set the default "from" email address that should be used to send the
notification emails:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/mailer.yaml
        framework:
            mailer:
                dsn: '%env(MAILER_DSN)%'
                envelope:
                    sender: 'notifications@example.com'

    .. code-block:: php

        // config/packages/mailer.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'mailer' => [
                    'dsn' => env('MAILER_DSN'),
                    'envelope' => [
                        'sender' => 'notifications@example.com',
                    ],
                ],
            ],
        ]);

If you don't set the envelope sender, the email channel uses as the sender the
``From`` header defined in the
:ref:`global configuration of the mailer <mailer-configure-email-globally>`.
A "from" address set explicitly in the email message of the notification
(see :ref:`notifier-customize-messages`) always takes precedence.

.. versionadded:: 8.2

    The fallback to the global ``From`` header of the mailer was introduced
    in Symfony 8.2.

.. _notifier-push-channel:

Push Channel
~~~~~~~~~~~~

.. warning::

    If any of the DSN values contains any character considered special in a
    URI (such as ``: / ? # [ ] @ ! $ & ' ( ) * + , ; =``), you must
    encode them. See `RFC 3986`_ for the full list of reserved characters or use the
    :phpfunction:`urlencode` function to encode them.

The push channel is used to send notifications to users by using
:class:`Symfony\\Component\\Notifier\\Texter` classes. Symfony provides
integration with these push services:

===============  =======================================================================================
Service
===============  =======================================================================================
`Engagespot`_    **Install**: ``composer require symfony/engagespot-notifier`` \
                 **DSN**: ``engagespot://API_KEY@default?campaign_name=CAMPAIGN_NAME``
`Expo`_          **Install**: ``composer require symfony/expo-notifier`` \
                 **DSN**: ``expo://TOKEN@default``
`Novu`_          **Install**: ``composer require symfony/novu-notifier`` \
                 **DSN**: ``novu://API_KEY@default``
`Ntfy`_          **Install**: ``composer require symfony/ntfy-notifier`` \
                 **DSN**: ``ntfy://default/TOPIC``
`OneSignal`_     **Install**: ``composer require symfony/one-signal-notifier`` \
                 **DSN**: ``onesignal://APP_ID:API_KEY@default?defaultRecipientId=DEFAULT_RECIPIENT_ID``
`PagerDuty`_     **Install**: ``composer require symfony/pager-duty-notifier`` \
                 **DSN**: ``pagerduty://TOKEN@SUBDOMAIN.pagerduty.com``
`Pushover`_      **Install**: ``composer require symfony/pushover-notifier`` \
                 **DSN**: ``pushover://USER_KEY:APP_TOKEN@default``
`Pushy`_         **Install**: ``composer require symfony/pushy-notifier`` \
                 **DSN**: ``pushy://API_KEY@default``
===============  =======================================================================================

To enable a texter, add the correct DSN in your ``.env`` file and
configure the ``texter_transports``:

.. code-block:: bash

    # .env
    EXPO_DSN=expo://TOKEN@default

.. configuration-block::

    .. code-block:: yaml

        # config/packages/notifier.yaml
        framework:
            notifier:
                texter_transports:
                    expo: '%env(EXPO_DSN)%'

    .. code-block:: php

        // config/packages/notifier.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'notifier' => [
                    'texter_transports' => [
                        'expo' => env('EXPO_DSN'),
                    ],
                ],
            ],
        ]);

.. _notifier-desktop-channel:

Desktop Channel
~~~~~~~~~~~~~~~

The desktop channel is used to display local desktop notifications on the same
host machine using :class:`Symfony\\Component\\Notifier\\Texter` classes. Currently,
Symfony is integrated with the following providers:

===============  ================================================  ==============================================================================
Provider         Install                                           DSN
===============  ================================================  ==============================================================================
`JoliNotif`_     ``composer require symfony/joli-notif-notifier``  ``jolinotif://default``
===============  ================================================  ==============================================================================

If you are using :ref:`Symfony Flex <symfony-flex>`, installing that package will
also create the necessary environment variable and configuration. Otherwise, you'll
need to add the following manually:

1) Add the correct DSN in your ``.env`` file:

.. code-block:: bash

    # .env
    JOLINOTIF=jolinotif://default

2) Update the Notifier configuration to add a new texter transport:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/notifier.yaml
        framework:
            notifier:
                texter_transports:
                    jolinotif: '%env(JOLINOTIF)%'

    .. code-block:: php

        // config/packages/notifier.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'notifier' => [
                    'texter_transports' => [
                        'jolinotif' => env('JOLINOTIF'),
                    ],
                ],
            ],
        ]);

Now you can send notifications to your desktop as follows::

    // src/Notifier/SomeService.php
    use Symfony\Component\Notifier\Message\DesktopMessage;
    use Symfony\Component\Notifier\TexterInterface;
    // ...

    class SomeService
    {
        public function __construct(
            private TexterInterface $texter,
        ) {
        }

        public function notifyNewSubscriber(User $user): void
        {
            $message = new DesktopMessage(
                'New subscription! 🎉',
                sprintf('%s is a new subscriber', $user->getFullName())
            );

            $this->texter->send($message);
        }
    }

These notifications can be customized further, and depending on your operating system,
they may support features like custom sounds, icons, and more::

    use Symfony\Component\Notifier\Bridge\JoliNotif\JoliNotifOptions;
    // ...

    $options = new JoliNotifOptions()
        ->setIconPath('/path/to/icons/error.png')
        ->setExtraOption('sound', 'sosumi')
        ->setExtraOption('url', 'https://example.com');

    $message = new DesktopMessage('Production is down', <<<CONTENT
        ❌ Server prod-1 down
        ❌ Server prod-2 down
        ✅ Network is up
        CONTENT, $options);

    $texter->send($message);

Configure to use Failover or Round-Robin Transports
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Besides configuring one or more separate transports, you can also use the
special ``||`` and ``&&`` characters to implement a failover or round-robin
transport:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/notifier.yaml
        framework:
            notifier:
                chatter_transports:
                    # Send notifications to Slack and use Telegram if
                    # Slack errored
                    main: '%env(SLACK_DSN)% || %env(TELEGRAM_DSN)%'

                    # Send notifications to the next scheduled transport calculated by round robin
                    roundrobin: '%env(SLACK_DSN)% && %env(TELEGRAM_DSN)%'

    .. code-block:: php

        // config/packages/notifier.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'notifier' => [
                    'chatter_transports' => [
                        // Send notifications to Slack and use Telegram if
                        // Slack errored
                        'main' => env('SLACK_DSN').' || '.env('TELEGRAM_DSN'),

                        // Send notifications to the next scheduled transport calculated by round robin
                        'roundrobin' => env('SLACK_DSN').' && '.env('TELEGRAM_DSN'),
                    ],
                ],
            ]
        ]);

.. _notifier-ssl-dsn-option:

Sending Requests over Plain HTTP
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Transports send their requests over HTTPS. When the DSN points to a server that
only accepts plain HTTP (e.g. a self-hosted Telegram Bot API server), set the
``ssl`` DSN option to ``false``:

.. code-block:: env

    # .env
    TELEGRAM_DSN=telegram://TOKEN@localhost:8081?channel=CHAT_ID&ssl=false

All transports that send HTTP requests support this option. Only use it with
servers you control, because the DSN credentials and the notification contents
are sent unencrypted. The KazInfoTeh transport is the only one that uses plain
HTTP by default, because its API isn't served over HTTPS.

The Ntfy, Telegram and Amazon SNS transports still accept their legacy options
(``secureHttp=false`` and ``sslmode=disable``), but ``ssl`` takes precedence
when both are set.

.. versionadded:: 8.2

    The ``ssl`` DSN option was introduced in Symfony 8.2.

Creating & Sending Notifications
--------------------------------

To send a notification, autowire the
:class:`Symfony\\Component\\Notifier\\NotifierInterface` (service ID
``notifier``). This class has a ``send()`` method that allows you to send a
:class:`Symfony\\Component\\Notifier\\Notification\\Notification` to a
:class:`Symfony\\Component\\Notifier\\Recipient\\Recipient`::

    // src/Controller/InvoiceController.php
    namespace App\Controller;

    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Notifier\Notification\Notification;
    use Symfony\Component\Notifier\NotifierInterface;
    use Symfony\Component\Notifier\Recipient\Recipient;

    class InvoiceController extends AbstractController
    {
        #[Route('/invoice/create')]
        public function create(NotifierInterface $notifier): Response
        {
            // ...

            // Create a Notification that has to be sent
            // using the "email" channel
            $notification = new Notification('New Invoice', ['email'])
                ->content('You got a new invoice for 15 EUR.');

            // The receiver of the Notification
            $recipient = new Recipient(
                $user->getEmail(),
                $user->getPhonenumber()
            );

            // Send the notification to the recipient
            $notifier->send($notification, $recipient);

            // ...
        }
    }

The ``Notification`` is created by using two arguments: the subject and
channels. The channels specify which channel (or transport) should be used
to send the notification. For instance, ``['email', 'sms']`` will send
both an email and an SMS notification to the user.

The default notification also has ``content()`` and ``emoji()`` methods to
set the notification content and icon.

Symfony provides the following recipients:

:class:`Symfony\\Component\\Notifier\\Recipient\\NoRecipient`
    This is the default and is useful when there is no need to have
    information about the receiver. For example, the browser channel uses
    the current request's :ref:`session flashbag <flash-messages>`;

:class:`Symfony\\Component\\Notifier\\Recipient\\Recipient`
    This can contain both the email address and the phone number of the user. This
    recipient can be used for all channels (depending on whether they are
    actually set).

Configuring Channel Policies
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Instead of specifying the target channels on creation, Symfony also allows
you to use notification importance levels. Update the configuration to
specify what channels should be used for specific levels (using
``channel_policy``):

.. configuration-block::

    .. code-block:: yaml

        # config/packages/notifier.yaml
        framework:
            notifier:
                # ...
                channel_policy:
                    # Use SMS, Slack and email for urgent notifications
                    urgent: ['sms', 'chat/slack', 'email']

                    # Use Slack for highly important notifications
                    high: ['chat/slack']

                    # Use browser for medium and low notifications
                    medium: ['browser']
                    low: ['browser']

    .. code-block:: php

        // config/packages/notifier.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'notifier' => [
                    // ...
                    'channel_policy' => [
                        // Use SMS, Slack and email for urgent notifications
                        'urgent' => ['sms', 'chat/slack', 'email'],

                        // Use Slack for highly important notifications
                        'high' => ['chat/slack'],

                        // Use browser for medium and low notifications
                        'medium' => ['browser'],
                        'low' => ['browser'],
                    ],
                ],
            ],
        ]);

Now, whenever the notification's importance is set to "high", it will be
sent using the Slack transport::

    // ...
    class InvoiceController extends AbstractController
    {
        #[Route('/invoice/create')]
        public function invoice(NotifierInterface $notifier): Response
        {
            // ...

            $notification = new Notification('New Invoice')
                ->content('You got a new invoice for 15 EUR.')
                ->importance(Notification::IMPORTANCE_HIGH);

            $notifier->send($notification, new Recipient('wouter@example.com'));

            // ...
        }
    }

.. _notifier-admin-recipients:

Sending Notifications to Administrators
---------------------------------------

Some notifications are meant for the administrators of your application, not
for its users. Symfony sends them through the ``notifier`` service in these
cases:

* when a log record of level ``error`` or higher reaches the
  ``notifier.monolog_handler`` service (if you add it as a Monolog handler);
* when a Messenger message fails and won't be retried (if you enable the
  ``notification_on_failed_messages`` option of the notifier).

Define the recipients of these notifications with the
:ref:`admin_recipients <reference-notifier-admin-recipients>` option:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/notifier.yaml
        framework:
            notifier:
                admin_recipients:
                    - { email: 'admin@example.com', phone: '+1555123456' }

    .. code-block:: php

        // config/packages/notifier.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'notifier' => [
                    'admin_recipients' => [
                        ['email' => 'admin@example.com', 'phone' => '+1555123456'],
                    ],
                ],
            ],
        ]);

Symfony gets these recipients from the ``notifier`` service, which must
implement :class:`Symfony\\Component\\Notifier\\AdminRecipientsProviderInterface`
(the default :class:`Symfony\\Component\\Notifier\\Notifier` class does). If
you decorate or replace the ``notifier`` service, implement this interface in
your class too. Otherwise, Symfony sends the notifications to administrators
without any recipient. This is also useful to compute the recipients at
runtime instead of using a static list::

    // src/Notifier/OnCallNotifier.php
    namespace App\Notifier;

    use Symfony\Component\DependencyInjection\Attribute\AsDecorator;
    use Symfony\Component\Notifier\AdminRecipientsProviderInterface;
    use Symfony\Component\Notifier\Notification\Notification;
    use Symfony\Component\Notifier\NotifierInterface;
    use Symfony\Component\Notifier\Recipient\Recipient;
    use Symfony\Component\Notifier\Recipient\RecipientInterface;

    #[AsDecorator('notifier')]
    class OnCallNotifier implements NotifierInterface,
        AdminRecipientsProviderInterface
    {
        public function __construct(
            private NotifierInterface $notifier,
            private OnCallSchedule $schedule,
        ) {
        }

        public function send(
            Notification $notification,
            RecipientInterface ...$recipients
        ): void {
            $this->notifier->send($notification, ...$recipients);
        }

        public function getAdminRecipients(): array
        {
            // the administrators who are on call right now, instead of the
            // ones defined in the 'admin_recipients' option
            return [new Recipient($this->schedule->getCurrentEmail())];
        }
    }

To get the administrator recipients in your own services, type-hint a
constructor argument with ``AdminRecipientsProviderInterface``. Symfony
autowires it to the ``notifier`` service, so you get the same recipients that
Symfony uses, including the ones returned by a decorator like the one above::

    // src/Service/MaintenanceReporter.php
    namespace App\Service;

    use Symfony\Component\Notifier\AdminRecipientsProviderInterface;
    use Symfony\Component\Notifier\Notification\Notification;
    use Symfony\Component\Notifier\NotifierInterface;

    class MaintenanceReporter
    {
        public function __construct(
            private NotifierInterface $notifier,
            private AdminRecipientsProviderInterface $adminRecipients,
        ) {
        }

        public function report(string $summary): void
        {
            // the recipients defined in the 'admin_recipients' option, or the
            // ones returned by the decorator of the 'notifier' service, if any
            $recipients = $this->adminRecipients->getAdminRecipients();

            $notification = new Notification($summary, ['email']);
            $this->notifier->send($notification, ...$recipients);
        }
    }

.. versionadded:: 8.2

    The ``AdminRecipientsProviderInterface`` and its autowiring alias were
    introduced in Symfony 8.2.

.. deprecated:: 8.2

    Defining a ``getAdminRecipients()`` method in a notifier that doesn't
    implement ``AdminRecipientsProviderInterface`` was deprecated in
    Symfony 8.2.

Customize Notifications
-----------------------

You can extend the ``Notification`` or ``Recipient`` base classes to
customize their behavior. For instance, you can override the
``getChannels()`` method to only return ``sms`` if the invoice price is
very high and the recipient has a phone number::

    namespace App\Notifier;

    use Symfony\Component\Notifier\Notification\Notification;
    use Symfony\Component\Notifier\Recipient\RecipientInterface;
    use Symfony\Component\Notifier\Recipient\SmsRecipientInterface;

    class InvoiceNotification extends Notification
    {
        public function __construct(
            private int $price,
        ) {
        }

        public function getChannels(RecipientInterface $recipient): array
        {
            if (
                $this->price > 10000
                && $recipient instanceof SmsRecipientInterface
            ) {
                return ['sms'];
            }

            return ['email'];
        }
    }

.. _notifier-customize-messages:

Customize Notification Messages
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Each channel has its own notification interface that you can implement to
customize the notification message. For instance, if you want to modify the
message based on the chat service, implement
:class:`Symfony\\Component\\Notifier\\Notification\\ChatNotificationInterface`
and its ``asChatMessage()`` method::

    // src/Notifier/InvoiceNotification.php
    namespace App\Notifier;

    use Symfony\Component\Notifier\Message\ChatMessage;
    use Symfony\Component\Notifier\Notification\ChatNotificationInterface;
    use Symfony\Component\Notifier\Notification\Notification;
    use Symfony\Component\Notifier\Recipient\RecipientInterface;

    class InvoiceNotification extends Notification implements ChatNotificationInterface
    {
        public function __construct(
            private int $price,
        ) {
        }

        public function asChatMessage(RecipientInterface $recipient, ?string $transport = null): ?ChatMessage
        {
            // Add a custom subject and emoji if the message is sent to Slack
            if ('slack' === $transport) {
                $this->subject('You\'re invoiced '.strval($this->price).' EUR.');
                $this->emoji('money');

                return ChatMessage::fromNotification($this);
            }

            // If you return null, the Notifier will create the ChatMessage
            // based on this notification as it would without this method.
            return null;
        }
    }

The
:class:`Symfony\\Component\\Notifier\\Notification\\SmsNotificationInterface`,
:class:`Symfony\\Component\\Notifier\\Notification\\EmailNotificationInterface`,
:class:`Symfony\\Component\\Notifier\\Notification\\PushNotificationInterface`
and :class:`Symfony\\Component\\Notifier\\Notification\\DesktopNotificationInterface`
also exist to modify messages sent to those channels.

Customize Browser Notifications (Flash Messages)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The default behavior for browser channel notifications is to add a
:ref:`flash message <flash-messages>` with ``notification`` as its key.

However, you might prefer to map the importance level of the notification to the
type of flash message, so you can adjust their style.

You can do that by overriding the default ``notifier.flash_message_importance_mapper``
service with your own implementation of
:class:`Symfony\\Component\\Notifier\\FlashMessage\\FlashMessageImportanceMapperInterface`
where you can provide your own "importance" to "alert level" mapping.

Symfony currently provides an implementation for the Bootstrap CSS framework's
typical alert levels, which you can implement immediately using:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            notifier.flash_message_importance_mapper:
                class: Symfony\Component\Notifier\FlashMessage\BootstrapFlashMessageImportanceMapper

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Symfony\Component\Notifier\FlashMessage\BootstrapFlashMessageImportanceMapper;

        return App::config([
            'services' => [
                'flash_message_importance_mapper' => [
                    'class' => BootstrapFlashMessageImportanceMapper::class,
                ],
            ],
        ]);

Testing Notifier
----------------

Symfony provides a :class:`Symfony\\Bundle\\FrameworkBundle\\Test\\NotificationAssertionsTrait`
which provides useful methods for testing your Notifier implementation.
You can benefit from this class by using it directly or extending the
:class:`Symfony\\Bundle\\FrameworkBundle\\Test\\KernelTestCase`.

See the :ref:`testing documentation <notifier-assertions>` for the list of available assertions.

The notifier assertions also see the notifications sent during the previous
requests of the same test, so you can follow a redirect before checking the
notifications::

    // this request sends a notification and returns a redirect response
    $client->request('POST', '/contact', ['message' => 'Hello']);
    $client->followRedirect();

    // the notification sent during the first request is still counted
    self::assertNotificationCount(1);

If you check that a later request sends no notification, take into account the
notifications sent by the previous requests of the test.

.. versionadded:: 8.2

    Seeing the notifications sent during the previous requests was introduced
    in Symfony 8.2.

Disabling Delivery
------------------

While developing (or testing), you may want to disable delivery of notifications
entirely. You can do this by forcing Notifier to use the ``NullTransport`` for
all configured texter and chatter transports only in the ``dev`` (and/or
``test``) environment:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/notifier.yaml
        when@dev:
            framework:
                notifier:
                    texter_transports:
                        twilio: 'null://null'
                    chatter_transports:
                        slack: 'null://null'

    .. code-block:: php

        // config/packages/notifier.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'when@dev' => [
                'framework' => [
                    'notifier' => [
                        'texter_transports' => [
                            'twilio' => 'null://null',
                        ],
                        'chatter_transports' => [
                            'slack' => 'null://null',
                        ],
                    ],
                ],
            ],
        ]);

.. _notifier-events:

Using Events
------------

The :class:`Symfony\\Component\\Notifier\\Transport` class of the Notifier component
allows you to optionally hook into the lifecycle via events.

The ``MessageEvent`` Event
~~~~~~~~~~~~~~~~~~~~~~~~~~

**Typical Purposes**: Doing something before the message is sent, like logging
which message is going to be sent, or displaying something about the event
to be executed.

Just before sending the message, the event class ``MessageEvent`` is
dispatched. Listeners receive a
:class:`Symfony\\Component\\Notifier\\Event\\MessageEvent` event::

    use Symfony\Component\Notifier\Event\MessageEvent;

    $dispatcher->addListener(MessageEvent::class, function (MessageEvent $event): void {
        // gets the message instance
        $message = $event->getMessage();

        // log something
        $this->logger(sprintf('Message with subject: %s will be sent to %s', $message->getSubject(), $message->getRecipientId()));
    });

The ``FailedMessageEvent`` Event
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**Typical Purposes**: Doing something before the exception is thrown
(like retrying to send the message or logging additional information).

Whenever an exception is thrown while sending the message, the event class
``FailedMessageEvent`` is dispatched. A listener can do anything useful before
the exception is thrown.

Listeners receive a
:class:`Symfony\\Component\\Notifier\\Event\\FailedMessageEvent` event::

    use Symfony\Component\Notifier\Event\FailedMessageEvent;

    $dispatcher->addListener(FailedMessageEvent::class, function (FailedMessageEvent $event): void {
        // gets the message instance
        $message = $event->getMessage();

        // gets the error instance
        $error = $event->getError();

        // log something
        $this->logger(sprintf('The message with subject: %s has not been sent successfully. The error is: %s', $message->getSubject(), $error->getMessage()));
    });

The ``SentMessageEvent`` Event
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**Typical Purposes**: To perform some action when the message is successfully
sent (like retrieving the ID returned when the message is sent).

After the message has been successfully sent, the event class ``SentMessageEvent``
is dispatched. Listeners receive a
:class:`Symfony\\Component\\Notifier\\Event\\SentMessageEvent` event::

    use Symfony\Component\Notifier\Event\SentMessageEvent;

    $dispatcher->addListener(SentMessageEvent::class, function (SentMessageEvent $event): void {
        // gets the message instance
        $message = $event->getMessage();

        // log something
        $this->logger(sprintf('The message has been successfully sent and has id: %s', $message->getMessageId()));
    });

.. TODO
..    - Using the message bus for asynchronous notification
..    - Describe notifier monolog handler
..    - Describe notification_on_failed_messages integration

.. _`46elks`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/FortySixElks/README.md
.. _`AllMySms`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/AllMySms/README.md
.. _`AmazonSns`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/AmazonSns/README.md
.. _`Bandwidth`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Bandwidth/README.md
.. _`Bluesky`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Bluesky/README.md
.. _`Brevo`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Brevo/README.md
.. _`Chatwork`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Chatwork/README.md
.. _`Clickatell`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Clickatell/README.md
.. _`ContactEveryone`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/ContactEveryone/README.md
.. _`Discord`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Discord/README.md
.. _`Engagespot`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Engagespot/README.md
.. _`Esendex`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Esendex/README.md
.. _`Expo`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Expo/README.md
.. _`Facebook Page`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/FacebookPage/README.md
.. _`FakeChat`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/FakeChat/README.md
.. _`FakeSms`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/FakeSms/README.md
.. _`Faraz SMS`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/FarazSms/README.md
.. _`Firebase`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Firebase/README.md
.. _`FreeMobile`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/FreeMobile/README.md
.. _`GatewayApi`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/GatewayApi/README.md
.. _`GitHub`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Github/README.md
.. _`GitLab`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Gitlab/README.md
.. _`GoIP`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/GoIP/README.md
.. _`GoogleChat`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/GoogleChat/README.md
.. _`Infobip`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Infobip/README.md
.. _`Instagram`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Instagram/README.md
.. _`Iqsms`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Iqsms/README.md
.. _`iSendPro`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Isendpro/README.md
.. _`Jira`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Jira/README.md
.. _`JoliNotif`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/JoliNotif/README.md
.. _`KazInfoTeh`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/KazInfoTeh/README.md
.. _`LINE Bot`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/LineBot/README.md
.. _`LINE Notify`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/LineNotify/README.md
.. _`LightSms`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/LightSms/README.md
.. _`LinkedIn`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/LinkedIn/README.md
.. _`Logger`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Logger/README.md
.. _`LOX24`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Lox24/README.md
.. _`Mailer`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Mailer/README.md
.. _`Mailjet`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Mailjet/README.md
.. _`Mastodon`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Mastodon/README.md
.. _`Matrix`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Matrix/README.md
.. _`Mattermost`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Mattermost/README.md
.. _`Mercure`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Mercure/README.md
.. _`MessageBird`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/MessageBird/README.md
.. _`MessageMedia`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/MessageMedia/README.md
.. _`MicrosoftTeams`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/MicrosoftTeams/README.md
.. _`Mobyt`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Mobyt/README.md
.. _`Novu`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Novu/README.md
.. _`Ntfy`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Ntfy/README.md
.. _`Octopush`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Octopush/README.md
.. _`OneSignal`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/OneSignal/README.md
.. _`OrangeSms`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/OrangeSms/README.md
.. _`OvhCloud`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/OvhCloud/README.md
.. _`PagerDuty`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/PagerDuty/README.md
.. _`Plivo`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Plivo/README.md
.. _`Prelude`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Prelude/README.md
.. _`Primotexto`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Primotexto/README.md
.. _`Pushover`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Pushover/README.md
.. _`Pushy`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Pushy/README.md
.. _`Redlink`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Redlink/README.md
.. _`RFC 3986`: https://www.ietf.org/rfc/rfc3986.txt
.. _`RingCentral`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/RingCentral/README.md
.. _`RocketChat`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/RocketChat/README.md
.. _`SMSFactor`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/SmsFactor/README.md
.. _`SMS Proxima`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/SmsProxima/README.md
.. _`Sendberry`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Sendberry/README.md
.. _`Sendinblue`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Sendinblue/README.md
.. _`SimpleTextin`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/SimpleTextin/README.md
.. _`Sinch`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Sinch/README.md
.. _`Sipgate`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Sipgate/README.md
.. _`Slack`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Slack/README.md
.. _`SmsBiuras`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/SmsBiuras/README.md
.. _`Smsbox`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Smsbox/README.md
.. _`Smsapi`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Smsapi/README.md
.. _`Smsc`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Smsc/README.md
.. _`SMSense`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/SMSense/README.md
.. _`SmsSluzba`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/SmsSluzba/README.md
.. _`SpotHit`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/SpotHit/README.md
.. _`Sweego`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Sweego/README.md
.. _`Telegram`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Telegram/README.md
.. _`Telnyx`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Telnyx/README.md
.. _`Threads`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Threads/README.md
.. _`Trello`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Trello/README.md
.. _`TurboSms`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/TurboSms/README.md
.. _`Twilio`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Twilio/README.md
.. _`Twitter`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Twitter/README.md
.. _`Unifonic`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Unifonic/README.md
.. _`Vonage`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Vonage/README.md
.. _`WhatsApp`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/WhatsApp/README.md
.. _`Yunpian`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Yunpian/README.md
.. _`Zendesk`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Zendesk/README.md
.. _`Zulip`: https://github.com/symfony/symfony/blob/{version}/src/Symfony/Component/Notifier/Bridge/Zulip/README.md
