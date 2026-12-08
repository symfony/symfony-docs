Profiler Configuration Reference (WebProfilerBundle)
====================================================

The WebProfilerBundle is a **development tool** that provides detailed technical
information about each request execution and displays it in both the web debug
toolbar and the :doc:`profiler </profiler>`. All these options are configured
under the ``web_profiler`` key in your application configuration.

.. code-block:: terminal

    # displays the default config values defined by Symfony
    $ php bin/console config:dump-reference web_profiler

    # displays the actual config values used by your application
    $ php bin/console debug:config web_profiler

.. warning::

    The web debug toolbar is not available for responses of type ``StreamedResponse``.

csp_unsafe_inline_fallback
~~~~~~~~~~~~~~~~~~~~~~~~~~

**type**: ``boolean`` **default**: ``true``

When a response has a `Content Security Policy`_, the web debug toolbar adds
its own nonces to the ``script-src``, ``script-src-elem``, ``style-src`` and
``style-src-elem`` directives, so that its scripts and styles can run. Next to
each nonce, it also adds ``'unsafe-inline'`` for the browsers that only support
CSP Level 1.

Browsers that support nonces ignore ``'unsafe-inline'`` when a nonce is present,
so this keyword has no effect on them. Set this option to ``false`` to only add
the nonces, so that the policy of your responses in the ``dev`` environment is
the one browsers apply:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/web_profiler.yaml
        when@dev:
            web_profiler:
                csp_unsafe_inline_fallback: false

    .. code-block:: php

        // config/packages/web_profiler.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'when@dev' => [
                'web_profiler' => [
                    'csp_unsafe_inline_fallback' => false,
                ],
            ],
        ]);

The ``'unsafe-inline'`` keyword of your own policy is never removed.

.. versionadded:: 8.3

    The ``csp_unsafe_inline_fallback`` option was introduced in Symfony 8.3.

excluded_ajax_paths
~~~~~~~~~~~~~~~~~~~

**type**: ``string`` **default**: ``^/((index|app(_[\w]+)?)\.php/)?_wdt``

When the toolbar logs AJAX requests, it matches their URLs against this regular
expression. If the URL matches, the request is not displayed in the toolbar. This
is useful when the application makes many AJAX requests, or if they are heavy
and you want to exclude some of them.

.. _intercept_redirects:

intercept_redirects
~~~~~~~~~~~~~~~~~~~

**type**: ``boolean`` **default**: ``false``

If a redirect occurs during an HTTP response, the browser follows it automatically
and you won't see the toolbar or the profiler of the original URL, only the
redirected URL.

When setting this option to ``true``, the browser *stops* before making any
redirection and shows you the URL it's going to redirect to, its toolbar,
and its profiler. Once you've inspected the toolbar/profiler data, you can click
on the given link to perform the redirect.

toolbar
~~~~~~~

enabled
.......
**type**: ``boolean`` **default**: ``false``

It enables and disables the toolbar entirely. Usually you set this to ``true``
in the ``dev`` and ``test`` environments and to ``false`` in the ``prod``
environment.

ajax_replace
............
**type**: ``boolean`` **default**: ``false``

If you set this option to ``true``, the toolbar is replaced on AJAX requests.
This only works in combination with an enabled toolbar.

.. _`Content Security Policy`: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP
