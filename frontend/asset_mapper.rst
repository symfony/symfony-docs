AssetMapper: Simple, Modern CSS & JS Management
===============================================

The AssetMapper component lets you write modern JavaScript and CSS without the complexity
of using a bundler. Browsers *already* support many modern JavaScript features
like the ``import`` statement and ES6 classes. And the HTTP/2 protocol means that
combining your assets to reduce HTTP connections is no longer urgent. This component
is a light layer that helps serve your files directly to the browser.

The component has two main features:

* :ref:`Mapping & Versioning Assets <mapping-assets>`: All files inside of ``assets/``
  are made available publicly and **versioned**. You can reference the file
  ``assets/images/product.jpg`` in a Twig template with ``{{ asset('images/product.jpg') }}``.
  The final URL will include a version hash, like ``/assets/images/product-3c16d92m.jpg``.

* :ref:`Importmaps <importmaps-javascript>`: A native browser feature that makes it easier
  to use the JavaScript ``import`` statement (e.g. ``import { Modal } from 'bootstrap'``)
  without a build system. It's widely supported in all browsers (a polyfill covers the rare
  exceptions) as it's part of the `HTML standard <https://html.spec.whatwg.org/multipage/webappapis.html#import-maps>`_.

Installation
------------

To install the AssetMapper component, run:

.. code-block:: terminal

    $ composer require symfony/asset-mapper symfony/asset symfony/twig-pack

In addition to ``symfony/asset-mapper``, this also makes sure that you have the
:doc:`Asset Component </components/asset>` and Twig available.

If you're using :ref:`Symfony Flex <symfony-flex>`, you're done! The recipe
added a number of files:

* ``assets/app.js`` Your main JavaScript file;
* ``assets/styles/app.css`` Your main CSS file;
* ``config/packages/asset_mapper.yaml`` Where you define your asset "paths";
* ``importmap.php`` Your importmap config file.

It also *updated* the ``templates/base.html.twig`` file:

.. code-block:: diff

    {% block javascripts %}
    +    {% block importmap %}{{ importmap('app') }}{% endblock %}
    {% endblock %}

If you're not using Flex, you'll need to create & update these files manually. See
the `latest asset-mapper recipe`_ for the exact content of these files.

.. _mapping-assets:

Mapping and Referencing Assets
------------------------------

The AssetMapper component works by defining directories/paths of assets that you want to expose
publicly. These assets are then versioned and easy to reference. Thanks to the
``asset_mapper.yaml`` file, your app starts with one mapped path: the ``assets/``
directory.

If you create an ``assets/images/duck.png`` file, you can reference it in a template with:

.. code-block:: html+twig

    <img src="{{ asset('images/duck.png') }}">

The path - ``images/duck.png`` - is relative to your mapped directory (``assets/``).
This is known as the **logical path** to your asset.

If you look at the HTML in your page, the URL will be something
like: ``/assets/images/duck-3c16d92m.png``. If you change
the file, the version part of the URL will also change automatically.

Serving Assets in dev vs prod
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

In the ``dev`` environment, the URL ``/assets/images/duck-3c16d92m.png``
is handled and returned by your Symfony app. For the ``prod`` environment,
before deploy, you'll run a command to write the final versioned files into
``public/assets/`` so that they're served directly by your web server. See
:ref:`Compiling Assets <asset-mapper-compile-assets>` for more details.

Debugging: Seeing All Mapped Assets
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To see all of the mapped assets in your app, run:

.. code-block:: terminal

    $ php bin/console debug:asset-map

This will show you all the mapped paths and the assets inside of each:

.. code-block:: text

    AssetMapper Paths
    ------------------

    --------- ------------------
     Path      Namespace prefix
    --------- ------------------
    assets

    Mapped Assets
    -------------

    ------------------ ----------------------------------------------------
     Logical Path       Filesystem Path
    ------------------ ----------------------------------------------------
     app.js             assets/app.js
     styles/app.css     assets/styles/app.css
     images/duck.png    assets/images/duck.png

The "Logical Path" is the path to use when referencing the asset, like
from a template.

The ``debug:asset-map`` command provides several options to filter results:

.. code-block:: terminal

    # provide an asset name or dir to only show results that match it
    $ php bin/console debug:asset-map bootstrap.js
    $ php bin/console debug:asset-map style/

    # provide an extension to only show that file type
    $ php bin/console debug:asset-map --ext=css

    # you can also only show assets in vendor/ dir or exclude any results from it
    $ php bin/console debug:asset-map --vendor
    $ php bin/console debug:asset-map --no-vendor

    # you can also combine all filters (e.g. find bold web fonts in your own asset dirs)
    $ php bin/console debug:asset-map bold --no-vendor --ext=woff2

.. _importmaps-javascript:

Importmaps & Writing JavaScript
-------------------------------

All modern browsers support the JavaScript `import statement`_ and modern
`ES6`_ features like classes. So this code works as is:

.. code-block:: javascript

    // assets/app.js
    import Duck from './duck.js';

    const duck = new Duck('Waddles');
    duck.quack();

.. code-block:: javascript

    // assets/duck.js
    export default class {
        constructor(name) {
            this.name = name;
        }
        quack() {
            console.log(`${this.name} says: Quack!`);
        }
    }

Thanks to the ``{{ importmap('app') }}`` Twig function call, which you'll learn about in
this section, the ``assets/app.js`` file is loaded & executed by the browser.

.. tip::

    When importing relative files, be sure to include the ``.js`` filename extension.
    Unlike in Node.js, this extension is required in the browser environment.

How does the importmap Work?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

All of this works thanks to the ``{{ importmap() }}`` Twig function in
``base.html.twig``, which outputs an `importmap`_ (shown here with a
third-party ``bootstrap`` package, which you'll learn to
:ref:`add later in this article <importmaps-thirdparty>`):

.. code-block:: html

    <script type="importmap">{
        "imports": {
            "app": "/assets/app-4e986c1a.js",
            "/assets/duck.js": "/assets/duck-1b7a64b3.js",
            "bootstrap": "/assets/vendor/bootstrap/bootstrap.index-f093544d.js"
        }
    }</script>

Import maps are a native browser feature. When you import ``bootstrap`` from
JavaScript, the browser will look at the ``importmap`` and see that it should
fetch the package from the associated path.

.. _automatic-import-mapping:

But where did the ``/assets/duck.js`` import entry come from? That doesn't live
in ``importmap.php``.

The ``assets/app.js`` file above imports ``./duck.js``. When you import a file using a
relative path, your browser looks for that file relative to the one importing
it. So, it would look for ``/assets/duck.js``. That URL *would* be correct,
except that the ``duck.js`` file is versioned. Fortunately, the AssetMapper component
sees the import and adds a mapping from ``/assets/duck.js`` to the correct, versioned
filename. The result: importing ``./duck.js`` works!

The ``importmap()`` function also outputs an `ES module shim`_ so that
`older browsers <https://caniuse.com/import-maps>`_ understand importmaps
(see the :ref:`polyfill config <config-importmap-polyfill>`).

.. _importmap-integrity:

Adding Integrity Metadata to Importmaps
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``importmap_integrity_algorithms`` option was introduced in Symfony 8.2.

The ``importmap()`` function can add `Subresource Integrity`_ metadata to the
rendered importmap, so browsers can verify that the JavaScript and CSS files
they fetch have not been tampered with. Enable it by setting the
``importmap_integrity_algorithms`` option to one or more of the supported hash
algorithms (``sha256``, ``sha384`` and ``sha512``):

.. code-block:: yaml

    # config/packages/asset_mapper.yaml
    framework:
        asset_mapper:
            importmap_integrity_algorithms: ['sha384']

When enabled, the importmap includes an ``integrity`` entry for each asset, and
the preloaded module and stylesheet tags get an ``integrity`` attribute:

.. code-block:: html

    <script type="importmap">{
        "imports": {
            "app": "/assets/app-4e986c1a.js"
        },
        "integrity": {
            "/assets/app-4e986c1a.js": "sha384-n1V95umnU..."
        }
    }</script>

.. _app-entrypoint:

The "app" Entrypoint
~~~~~~~~~~~~~~~~~~~~

An "entrypoint" is the main JavaScript file that the browser loads. Most
projects only need the single ``app`` entrypoint that your app starts with by
default, but you can create additional ones - for example, to load JavaScript
or CSS only on a specific page, as shown in
:ref:`Page-Specific CSS & JavaScript <page-specific-assets>`::

    // importmap.php
    return [
        'app' => [
            'path' => './assets/app.js',
            'entrypoint' => true,
        ],
        // ...
    ];

.. _importmap-app-entry:

In addition to the importmap, the ``{{ importmap('app') }}`` in
``base.html.twig`` outputs a few other things, including:

.. code-block:: html

    <script type="module">import 'app';</script>

This line tells the browser to load the ``app`` importmap entry, which causes the
code in ``assets/app.js`` to be executed.

The ``importmap()`` function also outputs a set of "preloads":

.. code-block:: html

    <link rel="modulepreload" href="/assets/app-4e986c1a.js">
    <link rel="modulepreload" href="/assets/duck-1b7a64b3.js">

This is a performance optimization and you can learn more about it below
in :ref:`Performance: Add Preloading <performance-preloading>`.

Browser Support
~~~~~~~~~~~~~~~

Features like importmaps and the ``import`` statement are supported
in all modern browsers, and the AssetMapper component ships with an `ES module shim`_
to support ``importmap`` in old browsers. So, it works everywhere (see note
below).

Inside your own code, if you're relying on modern `ES6`_ JavaScript features
like the `class syntax`_, this is supported in all but the oldest browsers.
If you *do* need to support very old browsers, you should use a tool like
:ref:`Encore <frontend-webpack-encore>` instead of the AssetMapper component.

.. note::

    The `import statement`_ can't be polyfilled or shimmed to work on *every*
    browser. However, only the **oldest** browsers don't support it.

    The ``importmap`` feature **is** shimmed to work in **all** browsers by the
    AssetMapper component (using `es-module-shims`_). However, this shim only
    polyfills **import map** support; it does **not** polyfill the ``import()``
    syntax itself, which is a native JavaScript feature.

    AssetMapper correctly rewrites dynamic imports when the path is a string literal:

    .. code-block:: javascript

        // static import: works everywhere (shimmed)
        import { add } from './math.js';

        // dynamic import with a string literal: rewritten by AssetMapper,
        // but requires the browser to support import() natively
        import('./math.js').then(({ add }) => {
            // ...
        });

    Browsers without `native import support`_ will fail regardless of AssetMapper.
    For those browsers, you can use `the importShim() function`_ provided by the shim.

    If you use a transpiler (e.g. Babel, TypeScript) that transforms ``import()``
    calls, make sure to run it **before** AssetMapper compiles the assets.
    Otherwise the file hashes will change after transpilation and the versioned
    URLs will break.

.. _importmaps-thirdparty:

Importing 3rd Party JavaScript Packages
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Suppose you want to use an `npm package`_, like `bootstrap`_. Technically,
this can be done by importing its full URL, like from a CDN:

.. code-block:: javascript

    import { Alert } from 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/+esm';

But including that URL is not convenient. Instead, you can add this package
to your "importmap" via the ``importmap:require`` command. This command can be used
to add any `npm package`_:

.. code-block:: terminal

    $ php bin/console importmap:require bootstrap

.. tip::

    Add the ``--dry-run`` option to simulate package installation without actually
    making any changes (e.g. ``php bin/console importmap:require bootstrap --dry-run``)

This adds the ``bootstrap`` package to your ``importmap.php`` file::

    // importmap.php
    return [
        'app' => [
            'path' => './assets/app.js',
            'entrypoint' => true,
        ],
        'bootstrap' => [
            'version' => '5.3.0',
        ],
    ];

.. note::

    Sometimes, a package - like ``bootstrap`` - will have one or more dependencies,
    such as ``@popperjs/core``. The ``importmap:require`` command will add both the
    main package *and* its dependencies. If a package includes a main CSS file,
    that will also be added (see :ref:`Handling 3rd-Party CSS <asset-mapper-3rd-party-css>`).

Now you can import the ``bootstrap`` package like usual:

.. code-block:: javascript

    import { Alert } from 'bootstrap';
    // ...

All packages in ``importmap.php`` are downloaded into an ``assets/vendor/`` directory,
which should be ignored by git (the Flex recipe adds it to ``.gitignore`` for you).
You'll need to run the following command to download the files on other computers
if some are missing:

.. code-block:: terminal

    $ php bin/console importmap:install

The licenses of many packages require you to distribute the license text along
with their code. Enable the ``importmap_download_licenses`` option to also
download the license file found at the root of each npm package:

.. code-block:: yaml

    # config/packages/asset_mapper.yaml
    framework:
        asset_mapper:
            importmap_download_licenses: true

The ``importmap:install`` command skips the packages that are already
downloaded. To get the license files of those packages, remove the vendor
directory (``assets/vendor/`` by default) and run the command again. It
downloads the same versions pinned in ``importmap.php``:

.. code-block:: terminal

    $ rm -rf assets/vendor/
    $ php bin/console importmap:install

The ``asset-map:compile`` command copies these license files to
``public/assets/`` and adds a content hash to their filenames, like any other
asset.

.. versionadded:: 8.3

    The ``importmap_download_licenses`` option was introduced in Symfony 8.3.

.. _importmaps-specific-files:

Importing Specific Files From a 3rd Party Package
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Sometimes you'll need to import a specific file from a package. For example,
suppose you're integrating `highlight.js`_ and want to import only the core
and a specific language:

.. code-block:: javascript

    import hljs from 'highlight.js/lib/core';
    import javascript from 'highlight.js/lib/languages/javascript';

    hljs.registerLanguage('javascript', javascript);
    hljs.highlightAll();

In this case, adding the ``highlight.js`` package to your ``importmap.php`` file
won't work: whatever you import - e.g. ``highlight.js/lib/core`` - needs to
*exactly* match an entry in the ``importmap.php`` file.

Instead, use ``importmap:require`` and pass it the exact paths you need. This
also shows how you can require multiple packages at once:

.. code-block:: terminal

    $ php bin/console importmap:require highlight.js/lib/core highlight.js/lib/languages/javascript

Requiring Non-ESM Packages
~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``--no-esm`` option was introduced in Symfony 8.2.

By default, remote packages are downloaded as the ESM build that the ``jsDelivr``
CDN generates for them. If that build is broken for some package, use the ``--no-esm``
option to download the original file published by the package instead. When using
this option, you must pass the exact path of the file to download:

.. code-block:: terminal

    $ php bin/console importmap:require "fullcalendar/index.global.js=fullcalendar" --no-esm

This downloads the original ``index.global.js`` file and adds the following to
``importmap.php``::

    // importmap.php
    return [
        // ...
        'fullcalendar' => [
            'version' => '7.0.0',
            'package_specifier' => 'fullcalendar/index.global.js',
            'esm' => false,
        ],
    ];

The downloaded file is not modified in any way, and the ``esm`` flag is
preserved when running ``importmap:update``. Relative imports inside the
file (e.g. ``import "./chunk/calendar.js"``) are downloaded next to it and
added to the import map, so they keep working. However, bare imports (e.g.
``import { h } from "preact"``) are not resolved; you must require those
packages yourself.

Downloading WebAssembly Modules and Other Files
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.3

    The ``extra_files`` option and the automatic download of WebAssembly modules
    were introduced in Symfony 8.3.

Some packages need files that are neither JavaScript nor CSS, such as WebAssembly
modules. When a package loads a module with
``new URL('file.wasm', import.meta.url)``, AssetMapper downloads it and makes the
package use the local copy. If the module can't be downloaded, the command doesn't
fail and keeps the original URL, so the package may not find the module.

If the package doesn't reference the file that way, or if you required it with
the ``--no-esm`` option, list the file in the ``extra_files`` option. The paths
are relative to the root of the package::

    // importmap.php
    return [
        // ...
        'occt-wasm' => [
            'version' => '5.28.0',
            'extra_files' => ['dist/occt-wasm.wasm'],
        ],
    ];

Run ``importmap:install`` to download the files next to the package. Then, use
them like any other asset:

.. code-block:: twig

    {{ asset('vendor/occt-wasm/dist/occt-wasm.wasm') }}

The ``importmap:require`` and ``importmap:update`` commands preserve this option.
You can't use it in entries that define the ``path`` option.

Updating 3rd Party Packages
~~~~~~~~~~~~~~~~~~~~~~~~~~~

You can update your third-party packages to their current versions by running:

.. code-block:: terminal

    # lists outdated packages and shows their latest versions
    $ php bin/console importmap:outdated
    # updates all the outdated packages
    $ php bin/console importmap:update

    # you can also run the commands only for the given list of packages
    $ php bin/console importmap:update bootstrap lodash
    $ php bin/console importmap:outdated bootstrap lodash

.. _asset-mapper-minimum-release-age:

Delaying Updates to Recent Versions
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``minimum_release_age`` option was introduced in Symfony 8.2.

Supply chain attacks usually land in freshly published npm versions. To give
maintainers time to spot and unpublish a compromised release before your
project picks it up, set the ``minimum_release_age`` option:

.. code-block:: yaml

    # config/packages/asset_mapper.yaml
    framework:
        asset_mapper:
            # in seconds; 0 (the default) disables this check
            minimum_release_age: 604800

The ``importmap:update`` command then ignores the versions younger than that,
as well as prereleases and versions above the ``latest`` tag of the package. It
pins the newest remaining version, or keeps the installed one if there's none.

The ``importmap:outdated`` command shows the versions kept out of reach in a
``Withheld`` column (or a ``withheld`` key when using ``--format=json``):

.. code-block:: terminal

    $ php bin/console importmap:outdated

      ----------- --------- -------- ----------
      Package     Current   Latest   Withheld
      ----------- --------- -------- ----------
      bootstrap   5.3.1     5.3.2    5.3.3
      ----------- --------- -------- ----------

.. note::

    This option doesn't affect ``importmap:require``, so you can still run
    ``importmap:require package@latest`` to install a recent version (e.g. to
    apply an urgent security fix).

.. warning::

    When this option is enabled, update checks download the full npm metadata
    of each package instead of the abbreviated one, because only the full
    metadata includes the publication date of each version. This response is
    much larger for popular packages.

.. _asset-mapper-audit:

Run Security Audits on Your Dependencies
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Similar to ``npm``, the AssetMapper component comes bundled with a
command that checks security vulnerabilities in the dependencies of your application:

.. code-block:: terminal

    $ php bin/console importmap:audit

    --------  ---------------------------------------------  ---------  -------  ----------  -----------------------------------------------------
    Severity  Title                                          Package    Version  Patched in  More info
    --------  ---------------------------------------------  ---------  -------  ----------  -----------------------------------------------------
    Medium    jQuery Cross Site Scripting vulnerability      jquery     3.3.1    3.5.0       https://api.github.com/advisories/GHSA-257q-pV89-V3xv
    High      Prototype Pollution in JSON5 via Parse Method  json5      1.0.0    1.0.2       https://api.github.com/advisories/GHSA-9c47-m6qq-7p4h
    Medium    semver vulnerable to RegExp Denial of Service  semver     4.3.0    5.7.2       https://api.github.com/advisories/GHSA-c2qf-rxjj-qqgw
    Critical  Prototype Pollution in minimist                minimist   1.1.3    1.2.6       https://api.github.com/advisories/GHSA-xvch-5gv4-984h
    Medium    ESLint dependencies are vulnerable             minimist   1.1.3    1.2.2       https://api.github.com/advisories/GHSA-7fhm-mqm4-2wp7
    Medium    Bootstrap Vulnerable to Cross-Site Scripting   bootstrap  4.1.3    4.3.1       https://api.github.com/advisories/GHSA-9v3M-8fp8-mi99
    --------  ---------------------------------------------  ---------  -------  ----------  -----------------------------------------------------

    7 packages found: 7 audited / 0 skipped
    6 vulnerabilities found: 1 Critical / 1 High / 4 Medium

The command will return the ``0`` exit code if no vulnerability is found, or
the ``1`` exit code otherwise. This means that you can integrate this
command as part of your CI to be warned anytime a new vulnerability is found.

.. tip::

    The command takes a ``--format`` option to choose the output format between
    ``txt`` and ``json``.

.. versionadded:: 8.3

    The ``github_token`` option was introduced in Symfony 8.3.

The command gets the vulnerabilities from the GitHub advisory API, which limits
anonymous requests to 60 per hour per IP address. CI servers often share their
IP addresses, so the command may fail there when this limit is exceeded. Set
the ``github_token`` option to authenticate the requests and raise the limit
to 5,000 requests per hour:

.. code-block:: yaml

    # config/packages/asset_mapper.yaml
    framework:
        asset_mapper:
            # when the GITHUB_TOKEN env var is not defined (e.g. on your local
            # machine), the 'default::' prefix sets this option to null and
            # the requests remain anonymous
            github_token: '%env(default::GITHUB_TOKEN)%'

The token doesn't need any scope, so the token that GitHub Actions creates for
each job is enough (its limit is 1,000 requests per hour per repository):

.. code-block:: yaml

    # .github/workflows/ci.yaml
    - run: php bin/console importmap:audit
      env:
          GITHUB_TOKEN: ${{ github.token }}

Removing JavaScript Packages
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you need to remove a JavaScript package that was previously added to your
``importmap.php`` file, use the ``importmap:remove`` command. For example, to
remove the ``lodash`` package:

.. code-block:: terminal

    $ php bin/console importmap:remove lodash

This updates your ``importmap.php`` file and removes the specified package
(along with any dependencies that were added with it).

After running this command, it's recommended to also run the following to ensure
that your ``assets/vendor/`` directory is in sync with the updated import map:

.. code-block:: terminal

    $ php bin/console importmap:install

When you remove a UX package with Composer, Symfony Flex runs the
``importmap:remove`` command for the entries that this package added to your
``importmap.php`` file. Flex keeps the entries that other installed packages
still need.

.. tip::

    Removing a package from the import map does not automatically remove any
    references to it in your JavaScript files. Make sure to update your code and
    remove any ``import`` statements that reference the removed package.

.. _asset-mapper-export-remote:

Exporting Remote Packages as HTML
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.3

    The ``importmap:export-remote`` command was introduced in Symfony 8.3.

Sometimes you need a standalone HTML page that loads the same third-party
packages as your application, without running the application (e.g. to reproduce
a bug of some library in an online code editor or to share a page with a web
designer). The ``importmap:export-remote`` command prints an import map with the
CDN URLs of the remote packages listed in your ``importmap.php`` file and a
``<link>`` tag for each remote CSS file:

.. code-block:: terminal

    $ php bin/console importmap:export-remote

.. code-block:: html

    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css">
    <script type="importmap">
    {
        "imports": {
            "@hotwired/stimulus": "https://cdn.jsdelivr.net/npm/@hotwired/stimulus@3.2.2/+esm",
            "@popperjs/core": "https://cdn.jsdelivr.net/npm/@popperjs/core@2.11.8/+esm",
            "bootstrap": "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/+esm",
            "bootstrap/dist/css/bootstrap.min.css": "data:application/javascript,"
        }
    }
    </script>

Paste this output into the ``<head>`` of the standalone page, before the scripts
that import these packages. The page can then import them by their name:

.. code-block:: html

    <script type="module">
        import { Application } from '@hotwired/stimulus';
        // this import does nothing (the <link> tag loads the styles), but it's
        // mapped to an empty module so you can reuse your code without changes
        import 'bootstrap/dist/css/bootstrap.min.css';

        // ...
    </script>

The output doesn't include your local files (e.g. ``assets/app.js``). Copy their
code into the page or add them to the import map yourself, using URLs that the
page can load.

.. note::

    The page loads the packages from the CDN instead of ``assets/vendor/``.
    Their dependencies may be resolved differently, so the page might not run
    exactly the same code as your application.

Global Variables like jQuery
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

You might be accustomed to relying on global variables - like jQuery's ``$``
variable:

.. code-block:: javascript

    // assets/app.js
    import 'jquery';

    // app.js or any other file
    $('.something').hide(); // WILL NOT WORK!

But in a module environment (like with AssetMapper), when you import
a library like ``jquery``, it does *not* create a global variable. Instead, you
should import it and set it to a variable in *every* file you need it:

.. code-block:: javascript

    import $ from 'jquery';
    $('.something').hide();

You can even do this from an inline script tag:

.. code-block:: html

    <script type="module">
        import $ from 'jquery';
        $('.something').hide();
    </script>

If you *do* need something to become a global variable, you do it manually
from inside ``app.js``:

.. code-block:: javascript

    import $ from 'jquery';
    // things on "window" become global variables
    window.$ = $;

.. _asset-mapper-handling-css:

Handling CSS
------------

CSS can be added to your page by importing it from a JavaScript file. The default
``assets/app.js`` already imports ``assets/styles/app.css``:

.. code-block:: javascript

    // assets/app.js
    import '../styles/app.css';

    // ...

When you call ``importmap('app')`` in ``base.html.twig``, AssetMapper parses
``assets/app.js`` (and any JavaScript files that it imports) looking for ``import``
statements for CSS files. The final collection of CSS files is rendered onto
the page as ``link`` tags in the order they were imported.

.. note::

    Importing a CSS file is *not* something that is natively supported by
    JavaScript modules. AssetMapper makes this work by adding an empty importmap
    entry for each CSS file (e.g. ``"/assets/app.css": "data:application/javascript,"``).
    These special entries are valid, but do nothing: AssetMapper adds a ``<link>``
    tag for each CSS file, and when JavaScript executes the ``import`` statement,
    nothing additional happens.

    When using a **Content-Security-Policy** with ``script-src 'self'``, this
    triggers an error because of the ``data:`` URL. You can either ignore the
    error or relax the directive to ``script-src 'strict-dynamic'``.

.. _asset-mapper-3rd-party-css:

Handling 3rd-Party CSS
~~~~~~~~~~~~~~~~~~~~~~

Sometimes a JavaScript package will contain one or more CSS files. For example,
the ``bootstrap`` package has a `dist/css/bootstrap.min.css file`_.

You can require CSS files in the same way as JavaScript files:

.. code-block:: terminal

    $ php bin/console importmap:require bootstrap/dist/css/bootstrap.min.css

To include it on the page, import it from a JavaScript file:

.. code-block:: javascript

    // assets/app.js
    import 'bootstrap/dist/css/bootstrap.min.css';

    // ...

.. tip::

    Some packages - like ``bootstrap`` - advertise that they contain a CSS
    file. In those cases, when you ``importmap:require bootstrap``, the
    CSS file is also added to ``importmap.php`` for convenience. If some package
    doesn't advertise its CSS file in the ``style`` property of the
    `package.json configuration file`_, try to contact the package maintainer to
    ask them to add that.

Paths Inside of CSS Files
~~~~~~~~~~~~~~~~~~~~~~~~~

From inside CSS, you can reference other files using the normal CSS ``url()``
function and a relative path to the target file:

.. code-block:: css

    /* assets/styles/app.css */
    .quack {
        /* file lives at assets/images/duck.png */
        background-image: url('../images/duck.png');
    }

The path in the final ``app.css`` file will automatically include the versioned URL
for ``duck.png``:

.. code-block:: css

    /* public/assets/styles/app-3c16d92m.css */
    .quack {
        background-image: url('../images/duck-3c16d92m.png');
    }

Lazily Importing CSS from a JavaScript File
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you have some CSS that you want to load lazily, you can do that via
the normal, "dynamic" import syntax:

.. code-block:: javascript

    // assets/any-file.js
    import('./lazy.css');

    // ...

In this case, ``lazy.css`` will be downloaded asynchronously and then added to
the page. If you use a dynamic import to lazily-load a JavaScript file and that
file imports a CSS file (using the non-dynamic ``import`` syntax), that CSS file
will also be downloaded asynchronously.

Importing JSON files
--------------------

Modern browsers support importing JSON files using the
``import data from './foo.json' with { type: 'json' }`` syntax, but browser
support is still limited. AssetMapper provides a compatible alternative that
works in all modern browsers without requiring any bundler.

Instead of using the native syntax, import JSON files using a standard import:

.. code-block:: javascript

    // assets/app.js
    import dataPromise from './data.json';

    // The import returns a Promise that resolves to the JSON content
    const data = await dataPromise;
    console.log(data.name); // Access your JSON data

Consider a JSON file containing user data:

.. code-block:: json

    {
        "users": [
            {"id": 1, "name": "Alice", "email": "alice@example.com"},
            {"id": 2, "name": "Bob", "email": "bob@example.com"}
        ]
    }

You can import and use this data in your JavaScript:

.. code-block:: javascript

    // assets/controllers/user-list-controller.js
    import usersPromise from '../data/users.json';

    async function displayUsers() {
        const userData = await usersPromise;

        userData.users.forEach(user => {
            console.log(`${user.name}: ${user.email}`);
        });
    }

    displayUsers();

How does it work? When you import a JSON file, AssetMapper detects the import
during asset processing, creates a JavaScript module that exports a Promise
resolving to the JSON content, and adds it to the importmap. The imported JSON file is
versioned like any other asset, so changes to the JSON content will produce a
new filename and browsers will load the updated version.

.. _page-specific-assets:

Page-Specific CSS & JavaScript
------------------------------

Sometimes you may choose to include CSS or JavaScript files only on certain
pages. For JavaScript, one way is to load the file with a `dynamic import`_:

.. code-block:: javascript

    const someCondition = '...';
    if (someCondition) {
        import('./some-file.js');

        // or use async/await
        // const something = await import('./some-file.js');
    }

Another option is to create a separate :ref:`entrypoint <app-entrypoint>`. For
example, create a ``checkout.js`` file that imports the JavaScript and CSS
needed on that page:

.. code-block:: javascript

    // assets/checkout.js
    import './checkout.css';

    // ...

Next, add this to ``importmap.php`` and mark it as an entrypoint::

    // importmap.php
    return [
        // the 'app' entrypoint ...

        'checkout' => [
            'path' => './assets/checkout.js',
            'entrypoint' => true,
        ],
    ];

Finally, on the page that needs this JavaScript, call ``importmap()`` and pass
both ``app`` and ``checkout``:

.. code-block:: twig

    {# templates/products/checkout.html.twig #}
    {#
        Override an "importmap" block from base.html.twig.
        If you don't have that block, add it around the {{ importmap('app') }} call.
    #}
    {% block importmap %}
        {# do NOT call parent() #}

        {{ importmap(['app', 'checkout']) }}
    {% endblock %}

By default, the ``importmap()`` function includes the full import map to ensure
all module definitions are available on the page. It also adds a ``<script type="module">``
tag to load the specific JavaScript entry files you pass to it (in the example
above, the ``app.js`` file *and* the ``checkout.js`` file).

.. warning::

    Do not call ``parent()`` inside the ``{% block importmap %}`` Twig block. Each
    page can include only one import map, so ``importmap()`` must be called exactly once.

If you want to execute *only* ``checkout.js`` (and not ``app.js``), call
``{{ importmap('checkout') }}``. In this case, the full import map will still be
included in the page, but only the ``checkout.js`` file will actually be loaded.

.. note::

    To leave the entries of the other entrypoints out of the page, set the
    :ref:`importmap_entries <asset-mapper-importmap-entries>` option to
    ``reachable``.

Integrations
------------

The AssetMapper component focuses on mapping and serving your assets. For
tooling like CSS frameworks, compilers, minifiers or linters, it integrates
with a set of dedicated bundles:

.. _asset-mapper-tailwind:

Using Tailwind CSS
~~~~~~~~~~~~~~~~~~

To use the `Tailwind`_ CSS framework with the AssetMapper component, check out
`symfonycasts/tailwind-bundle`_.

.. _asset-mapper-sass:

Using Sass
~~~~~~~~~~

To use Sass with the AssetMapper component, check out
`symfonycasts/sass-bundle`_.

.. _asset-mapper-ts:

Using TypeScript
~~~~~~~~~~~~~~~~

To use TypeScript with the AssetMapper component, check out `sensiolabs/typescript-bundle`_.

Linting & Formatting
~~~~~~~~~~~~~~~~~~~~

To lint and format your front-end assets, install `kocal/biome-js-bundle`_ in
your project. It's much faster than alternatives like Prettier and requires no
configuration to handle your JavaScript, TypeScript and CSS files.

React, Vue & JSX
~~~~~~~~~~~~~~~~

If you're writing an application in React, Svelte or another frontend
framework, you'll probably be better off using *their* tools directly.

JSX *can* be compiled directly to a native JavaScript file but if you're using a lot of JSX,
you'll probably want to use a tool like :ref:`Encore <frontend-webpack-encore>`.
See the `UX React Documentation`_ for more details about using it with the AssetMapper
component.

Vue files *can* be written in native JavaScript, and those *will* work with
the AssetMapper component. But you cannot write single-file components (i.e. ``.vue``
files), as those must be used in a build system. See the
`UX Vue.js Documentation`_ for more details about using it with the AssetMapper
component.

Minification
~~~~~~~~~~~~

The AssetMapper component doesn't minify assets: in most cases, the compression
performed by web servers before sending them (see :ref:`Optimization <optimization>`)
is sufficient. If you think you could benefit from minifying assets (in addition
to later compressing them), use the `SensioLabs Minify Bundle`_.

This bundle integrates with AssetMapper and minifies all web assets
automatically when running the ``asset-map:compile`` command (as explained in
the :ref:`Compiling Assets <asset-mapper-compile-assets>` section).

Asset Paths in Depth
--------------------

The AssetMapper component works with "asset paths": directories whose files are
exposed publicly, optionally under a namespace prefix. Your app starts with a
single one (the ``assets/`` directory), but you can map more directories, from
your own project, from bundles or even from ``node_modules/``. This section
covers where those paths can come from; see the
:ref:`paths configuration reference <asset-mapper-paths-config>` for all the options.

Third-Party Bundles
~~~~~~~~~~~~~~~~~~~

All bundles that have a ``Resources/public/`` or ``public/`` directory will
automatically have that directory added as an "asset path", using the namespace:
``bundles/<BundleName>``. For example, if you're using `BabdevPagerfantaBundle`_
and you run the ``debug:asset-map`` command, you'll see an asset whose logical
path is ``bundles/babdevpagerfanta/css/pagerfanta.css``.

This means you can render these assets in your templates using the
``asset()`` function:

.. code-block:: html+twig

    <link rel="stylesheet" href="{{ asset('bundles/babdevpagerfanta/css/pagerfanta.css') }}">

Actually, this path - ``bundles/babdevpagerfanta/css/pagerfanta.css`` - already
works in applications *without* the AssetMapper component, because the ``assets:install``
command copies the assets from bundles into ``public/bundles/``. However, when
the AssetMapper component is enabled, the ``pagerfanta.css`` file will automatically
be versioned! It will output something like:

.. code-block:: html+twig

    <link rel="stylesheet" href="/assets/bundles/babdevpagerfanta/css/pagerfanta-ea64fc9c.css">

Overriding 3rd-Party Assets
~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you want to override a 3rd-party asset, you can do that by creating a
file in your ``assets/`` directory with the same name. For example, if you
want to override the ``pagerfanta.css`` file, create a file at
``assets/bundles/babdevpagerfanta/css/pagerfanta.css``. This file will be
used instead of the original file.

.. note::

    If a bundle renders their *own* assets, but they use a non-default
    :ref:`asset package <asset-packages>`, then the AssetMapper component will
    not be used. This happens, for example, with `EasyAdminBundle`_.

Importing Assets Outside of the ``assets/`` Directory
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

You *can* import assets that live outside of your asset path
(i.e. the ``assets/`` directory). For example:

.. code-block:: css

    /* assets/styles/app.css */

    /* you can reach above assets/ */
    @import url('../../vendor/babdev/pagerfanta-bundle/Resources/public/css/pagerfanta.css');

However, if you get an error like this:

    The "app" importmap entry contains the path "vendor/some/package/assets/foo.js"
    but it does not appear to be in any of your asset paths.

It means that you're pointing to a valid file, but that file isn't in any of
your asset paths. You can fix this by adding the path to your ``asset_mapper.yaml``
file:

.. code-block:: yaml

    # config/packages/asset_mapper.yaml
    framework:
        asset_mapper:
            paths:
                - assets/
                - vendor/some/package/assets

Then try the command again.

.. _asset-mapper-local-npm:

Using Local npm Packages
~~~~~~~~~~~~~~~~~~~~~~~~

By default, ``importmap:require`` downloads packages from a CDN. If you prefer
to install packages locally via npm (e.g. to use a specific build or a package
not available on the CDN), you can point AssetMapper to your ``node_modules/``
directory.

First, install the package with npm and register the directory containing its
browser-compatible files in your AssetMapper paths:

.. code-block:: yaml

    # config/packages/asset_mapper.yaml
    framework:
        asset_mapper:
            paths:
                assets/: ''
                node_modules/@hpcc-js/wasm-graphviz/dist/: 'hpcc'

Using a namespace (like ``hpcc``) for registered directories is highly
recommended to avoid collisions in logical paths. For example, if both
``assets/`` and ``node_modules/@hpcc-js/wasm-graphviz/dist/`` contained an ``index.js``
file, only one of them would be mapped without namespaces.

Then, require the package in the importmap using the ``--path`` option to point
to the local file using its logical path:

.. code-block:: terminal

    $ php bin/console importmap:require @hpcc-js/wasm-graphviz --path=hpcc/index.js

Now you can import the package as usual:

.. code-block:: javascript

    import { Graphviz } from '@hpcc-js/wasm-graphviz';

.. note::

    Only the registered directories are served by AssetMapper. All relative
    imports inside those directories are resolved automatically. Make sure
    the registered directory includes every file the package needs for its
    browser imports.

Going to Production
-------------------

The AssetMapper component is production ready. It relies on features that all
modern browsers support natively (importmaps and ``import`` statements) and on
HTTP/2 and HTTP/3, which let the browser download many small files in parallel.

That's also why the component doesn't combine assets into a single file. This
was common in the past to reduce the number of HTTP requests, but it no longer
improves performance. Keeping assets separate also improves caching: when you
update one file, the browser keeps using the cached versions of all the others.

.. _asset-mapper-deployment:
.. _asset-mapper-compile-assets:

Compiling Assets
~~~~~~~~~~~~~~~~

When you're ready to deploy, "compile" your assets by running this command:

.. code-block:: terminal

    $ php bin/console asset-map:compile

This will write all your versioned asset files into the ``public/assets/`` directory,
along with a few JSON files (``manifest.json``, ``importmap.json``, etc.) so that
the ``importmap`` can be rendered lightning fast. Only PHP reads those JSON
files, so you can use the :ref:`metadata_dir <asset-mapper-metadata-dir>`
option to write them outside the public assets directory.

.. warning::

    If you run the ``asset-map:compile`` command on your development machine,
    you won't see any changes made to your assets when reloading the page.
    To resolve this, delete the contents of the ``public/assets/`` directory.
    This will allow your Symfony application to serve those assets dynamically again.

.. tip::

    If you need to copy the compiled assets to a different location (e.g. upload
    them to S3), create a service that implements ``Symfony\Component\AssetMapper\Path\PublicAssetsFilesystemInterface``
    and set its service id (or an alias) to ``asset_mapper.local_public_assets_filesystem``
    (to replace the built-in service).

.. _optimization:

Optimizing Performance
~~~~~~~~~~~~~~~~~~~~~~

To make your AssetMapper-powered site fly, there are a few things you need to
do. If you want to take a shortcut, you can use a service like `Cloudflare`_,
which will automatically do most of these things for you:

- **Use HTTP/2**: Your web server should be running HTTP/2 or HTTP/3 so the
  browser can download assets in parallel. HTTP/2 is automatically enabled in Caddy
  and can be activated in Nginx and Apache. Or, proxy your site through a
  service like Cloudflare, which will automatically enable HTTP/2 for you.

- **Compress your assets**: Your web server should compress (e.g. using gzip)
  your assets (JavaScript, CSS, images) before sending them to the browser. This
  is automatically enabled in Caddy and can be activated in Nginx and Apache.
  In Cloudflare, assets are compressed by default. AssetMapper also supports
  :ref:`precompressing your web assets <performance-precompressing>` to further
  improve performance.

- **Set long-lived cache expiry**: Your web server should set a long-lived
  ``Cache-Control`` HTTP header on your assets. Because the AssetMapper component includes a version
  hash in the filename of each asset, you can safely set ``max-age``
  to a very long time (e.g. 1 year). This isn't automatic in
  any web server, but can be enabled.

- **Serve assets from a CDN**: Upload the compiled assets to a CDN and set its
  URL in the :ref:`base_urls <reference-assets-base-urls>` option. The
  ``asset()`` function and the importmap will use that URL for all assets.

Once you've done these things, you can use a tool like `Lighthouse`_ to
check the performance of your site.

.. _performance-preloading:

Performance: Understanding Preloading
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

One issue that Lighthouse may report is:

    Avoid Chaining Critical Requests

To understand the problem, imagine this theoretical setup:

- ``assets/app.js`` imports ``./duck.js``
- ``assets/duck.js`` imports ``bootstrap``

Without preloading, when the browser downloads the page, the following would happen:

1. The browser downloads ``assets/app.js``;
2. It *then* sees the ``./duck.js`` import and downloads ``assets/duck.js``;
3. It *then* sees the ``bootstrap`` import and downloads ``assets/bootstrap.js``.

Instead of downloading all 3 files in parallel, the browser would be forced to
download them one-by-one as it discovers them. That would hurt performance.

AssetMapper avoids this problem by outputting "preload" ``link`` tags.
The logic works like this:

**A) When you call ``importmap('app')`` in your template**, the AssetMapper component
looks at the ``assets/app.js`` file and finds all of the JavaScript files
that it imports or files that those files import, etc.

**B) It then outputs a ``link`` tag** for each of those files with a ``rel="preload"``
attribute. This tells the browser to start downloading those files immediately,
even though it hasn't yet seen the ``import`` statement for them.

Additionally, if the :doc:`WebLink Component </web_link>` is available in your application,
Symfony will add a ``Link`` header in the response to preload the CSS files.

.. _performance-precompressing:

Pre-Compressing Assets
~~~~~~~~~~~~~~~~~~~~~~

Although most web servers (Caddy, Nginx, Apache, FrankenPHP) and services like Cloudflare
provide asset compression features, AssetMapper also allows you to compress all
your assets before serving them.

This improves performance because you can compress assets using the highest (and
slowest) compression ratios beforehand and provide those compressed assets to the
server, which then returns them to the client without wasting CPU resources on
compression.

AssetMapper supports `Brotli`_, `Zstandard`_ and `gzip`_ compression formats.
Before using any of them, the machine that pre-compresses assets must have
installed the following PHP extensions or CLI commands:

* Brotli: ``brotli`` CLI command; `brotli PHP extension`_;
* Zstandard: ``zstd`` CLI command; `zstd PHP extension`_;
* gzip: ``zopfli`` (better) or ``gzip`` CLI command; `zlib PHP extension`_.

Then, update your AssetMapper configuration to define which compression to use
and which file extensions should be compressed:

.. code-block:: yaml

    # config/packages/asset_mapper.yaml
    framework:
        asset_mapper:
            # ...

            precompress:
                # possible values: 'brotli', 'zstandard', 'gzip'
                format: 'zstandard'

                # you can also pass multiple values to generate files in several formats
                # format: ['brotli', 'zstandard']

                # if you don't define the following option, AssetMapper will compress all
                # the extensions considered safe (css, js, json, svg, xml, ttf, otf, wasm, etc.)
                extensions: ['css', 'js', 'json', 'svg', 'xml']

Now, when running the ``asset-map:compile`` command, all matching files will be
compressed in the configured format and at the highest compression level. The
compressed files are created with the same name as the original but with the
``.br``, ``.zst``, or ``.gz`` extension appended.

Then, you need to configure your web server to serve the precompressed assets
instead of the original ones:

.. configuration-block::

    .. code-block:: caddy

        file_server {
            precompressed br zstd gzip
        }

    .. code-block:: nginx

        gzip_static on;

        # Requires https://github.com/google/ngx_brotli
        brotli_static on;

        # Requires https://github.com/tokers/zstd-nginx-module
        zstd_static on;

.. tip::

    AssetMapper provides an ``assets:compress`` CLI command and a service called
    ``asset_mapper.compressor`` that you can use anywhere in your application to
    compress any kind of files (e.g. files uploaded by users to your application).

Using a Content Security Policy (CSP)
-------------------------------------

If you're using a `Content Security Policy`_ (CSP) to prevent cross-site
scripting attacks, the inline ``<script>`` tags rendered by the ``importmap()``
function will likely violate that policy and will not be executed by the browser.

To allow these scripts to run without disabling the security provided by
the CSP, you can generate a secure random string for every request (called
a *nonce*) and include it in the CSP header and in a ``nonce`` attribute on
the ``<script>`` tags.
The ``importmap()`` function accepts an optional second argument that can be
used to pass attributes to the rendered ``<script>`` tags.
You can use the `NelmioSecurityBundle`_ to generate the nonce and include
it in the CSP header, and then pass the same nonce to the Twig function:

.. code-block:: twig

    {# the csp_nonce() function is defined by the NelmioSecurityBundle #}
    {{ importmap('app', {'nonce': csp_nonce('script')}) }}

Content Security Policy and CSS Files
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If your importmap includes CSS files, AssetMapper uses a trick to load those by
adding ``data:application/javascript`` to the rendered importmap (see
:ref:`Handling CSS <asset-mapper-handling-css>`).

This can cause browsers to report CSP violations and block the CSS files from
being loaded. To prevent this, you can add `strict-dynamic`_ to the ``script-src``
directive of your Content Security Policy, to tell the browser that the importmap
is allowed to load other resources.

.. note::

    When using ``strict-dynamic``, the browser will ignore any other sources in
    ``script-src`` such as ``'self'`` or ``'unsafe-inline'``, so any other
    ``<script>`` tags will also need to be trusted via a nonce.

Troubleshooting
---------------

There are a few common errors and problems you might find.

Missing importmap Entry
~~~~~~~~~~~~~~~~~~~~~~~

One of the most common errors will come from your browser's console, and
will look something like this:

    Failed to resolve module specifier "bootstrap". Relative references must start
    with either "/", "./", or "../".

or

    The specifier "bootstrap" was a bare specifier, but was not remapped to anything.
    Relative module specifiers must start with "./", "../" or "/".

This means that, somewhere in your JavaScript, you're importing a 3rd party
package - e.g. ``import 'bootstrap'``. The browser tries to find this
package in your ``importmap`` file, but it's not there.

The fix is almost always to add it to your ``importmap``:

.. code-block:: terminal

    $ php bin/console importmap:require bootstrap

.. note::

    Some browsers, like Firefox, show *where* this "import" code lives, while
    others like Chrome currently do not.

404 Not Found for a JavaScript, CSS or Image File
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Sometimes a JavaScript file you're importing (e.g. ``import './duck.js'``),
or a CSS/image file you're referencing won't be found, and you'll see a 404
error in your browser's console. You'll also notice that the 404 URL is missing
the version hash in the filename (e.g. a 404 to ``/assets/duck.js`` instead of
a path like ``/assets/duck-1b7a64b3.js``).

This is usually because the path is wrong. If you're referencing the file
directly in a Twig template:

.. code-block:: html+twig

        <img src="{{ asset('images/duck.png') }}">

Then the path that you pass to ``asset()`` should be the "logical path" to the
file. Use the ``debug:asset-map`` command to see all valid logical paths
in your app.

More likely, you're importing the failing asset from a CSS file (e.g.
``@import url('other.css')``) or a JavaScript file:

.. code-block:: javascript

    // assets/controllers/farm-controller.js
    import '../farm/chicken.js';

When doing this, the path should be *relative* to the file that's importing it
(and, in JavaScript files, should start with ``./`` or ``../``). In this case,
``../farm/chicken.js`` would point to ``assets/farm/chicken.js``. To
see a list of *all* invalid imports in your app, run:

.. code-block:: terminal

    $ php bin/console cache:clear
    $ php bin/console debug:asset-map

Any invalid imports will show up as warnings on top of the screen (make sure
you have ``symfony/monolog-bundle`` installed):

.. code-block:: text

    WARNING   [asset_mapper] Unable to find asset "../images/ducks.png" referenced in "assets/styles/app.css".
    WARNING   [asset_mapper] Unable to find asset "./ducks.js" imported from "assets/app.js".

Assets Not Updating in dev
~~~~~~~~~~~~~~~~~~~~~~~~~~

When developing your app in debug mode, the AssetMapper component calculates the
content of each asset file and caches it. Whenever that file changes, the component
automatically re-calculates the content.

The system also accounts for "dependencies": If ``app.css`` contains
``@import url('other.css')``, then the ``app.css`` file contents will also be
re-calculated whenever ``other.css`` changes. This is because the version hash of ``other.css``
will change... which will cause the final content of ``app.css`` to change, since
it includes the final ``other.css`` filename inside.

Usually, this system works as expected. But if you have a file that is not being
re-calculated when you expect it to, you can run:

.. code-block:: terminal

    $ php bin/console cache:clear

This will force the AssetMapper component to re-calculate the content of all files.

Also, remember that if you previously ran the ``asset-map:compile`` command on
your machine, the compiled files in ``public/assets/`` take precedence over your
source files. Delete the contents of that directory to let your app serve assets
dynamically again (see :ref:`Compiling Assets <asset-mapper-compile-assets>`).

CDN Connection Issues
~~~~~~~~~~~~~~~~~~~~~

If you see a network error like *Connection was reset for "https://cdn.jsdelivr.net/npm/..."*
when running the ``importmap:require`` command, it may be caused by a proxy or
firewall restriction. In that case, you can temporarily configure a proxy to
connect to the ``jsDelivr`` CDN:

.. code-block:: yaml

    # config/packages/framework.yaml
    framework:
        # ...
        http_client:
            default_options:
                proxy: 'proxy.example.com:8080'
                # if you use CURL, add extra options:
                extra:
                    curl:
                        # 61 is the value of the CURLOPT_HTTPPROXYTUNNEL constant
                        '61': true

When you install a UX package with Composer, Symfony Flex runs the
``importmap:require`` command for its JavaScript dependencies. If this command
fails, the installation continues and Flex lists the packages that it couldn't
add. After fixing the connection issue, run ``composer update --lock`` to add
them.

If some of your machines can't connect reliably to the CDN (e.g. because of
network restrictions in some countries), download the packages on a machine that
can. When deploying your application, also compile the assets on that machine:

.. code-block:: terminal

    $ php bin/console importmap:install
    # this creates the files in public/assets/
    $ php bin/console asset-map:compile --env=prod

Then, deploy both the ``public/assets/`` and ``assets/vendor/`` directories. The
server needs ``assets/vendor/`` because the Flex recipe configures Composer to
run ``importmap:install`` after installing dependencies. This command doesn't
connect to the CDN if all packages are already downloaded.

When developing your application, copy the entire ``assets/vendor/`` directory
from a machine that uses the same ``importmap.php`` file. Include its
``installed.php`` file, which stores the versions of the downloaded packages. If
you can connect to an npm registry, you can also
:ref:`use local npm packages <asset-mapper-local-npm>`.

By default, browsers without importmap support download the ES module shim from
a CDN. If your users can't connect to it reliably,
:ref:`load the shim locally <config-importmap-polyfill>`.

Package Not Servable by the CDN
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If the ``importmap:require`` command fails with a 404 error, there might be some
issue with the JavaScript package that prevents it from being served by the
``jsDelivr`` CDN. For example, the package might be missing properties like
``main`` or ``module`` in its `package.json configuration file`_. This can only
be fixed by the package maintainer. Until then, you can work around the issue by
requiring the exact file you need (see
:ref:`Importing Specific Files From a 3rd Party Package <importmaps-specific-files>`)
or by :ref:`using a local npm package <asset-mapper-local-npm>`.

Missing Asset Warnings on Commented-out Code
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The AssetMapper component looks in your JavaScript files for ``import`` lines so
that it can :ref:`automatically add them to your importmap <automatic-import-mapping>`.
This is done via regex and works very well, though it isn't perfect. If you
comment-out an import, it will still be found and added to your importmap. That
doesn't harm anything, but could be surprising.

If the imported path cannot be found, you'll see a warning log when that asset
is being built, which you can ignore.

Configuration Reference
-----------------------

You can see every available configuration option and some info by running:

.. code-block:: terminal

    $ php bin/console config:dump framework asset_mapper

Some of the more important options are described below.

.. _asset-mapper-paths-config:

``framework.asset_mapper.paths``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

This config holds all of the directories that will be scanned for assets. This
can be a simple list:

.. code-block:: yaml

    framework:
        asset_mapper:
            paths:
                - assets/
                - vendor/some/package/assets

Or you can give each path a "namespace" that will be used in the asset map:

.. code-block:: yaml

    framework:
        asset_mapper:
            paths:
                assets/: ''
                vendor/some/package/assets/: 'some-package'

In this case, the "logical path" to all of the files in the ``vendor/some/package/assets/``
directory will be prefixed with ``some-package`` - e.g. ``some-package/foo.js``.

.. _excluded_patterns:

``framework.asset_mapper.excluded_patterns``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

This is a list of glob patterns that will be excluded from the asset map:

.. code-block:: yaml

    framework:
        asset_mapper:
            excluded_patterns:
                - '*/*.scss'

You can use the ``debug:asset-map`` command to double-check that the files
you expect are being included in the asset map.

``framework.asset_mapper.exclude_dotfiles``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Whether to exclude any file starting with a ``.`` from the asset mapper. This
is useful if you want to avoid leaking sensitive files like ``.env`` or
``.gitignore`` in the files published by the asset mapper.

.. code-block:: yaml

    framework:
        asset_mapper:
            exclude_dotfiles: true

This option is enabled by default.

.. _config-importmap-polyfill:

.. _asset-mapper-importmap-entries:

``framework.asset_mapper.importmap_entries``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``importmap_entries`` option was introduced in Symfony 8.2.

By default (``all``), the ``importmap()`` Twig function renders every entry of
the import map (the entries of ``importmap.php`` and the files they import).
This means that all the entrypoints of the project and their dependencies are
listed on every page, even the pages that don't use them.

Set this option to ``reachable`` to render only the entries that are reachable
from the entrypoints passed to ``importmap()``. Both regular and lazy (dynamic)
imports are followed and the configured polyfill is always kept:

.. code-block:: yaml

    framework:
        asset_mapper:
            importmap_entries: 'reachable'

This option doesn't change which files are preloaded: only the entrypoints and
their non-lazy imports are preloaded. Lazily-imported files (e.g. lazy Stimulus
controllers) stay in the map but are not preloaded.

In production, run the ``asset-map:compile`` command again after changing this
option. When the option is set to ``reachable``, the command stores the
reachable entries of each entrypoint in an ``entrypoint.reachable.<name>.json``
file. Without those files, the entries are computed on each request. When the
option is set back to ``all``, the next compilation removes those files.

.. warning::

    The reachable entries are found by tracing the ``import`` statements of your
    JavaScript files. A fully dynamic specifier such as ``import(someVariable)``
    cannot be traced. If you rely on one, keep the default ``all`` value; otherwise,
    that import fails at runtime because its entry is missing from the map.

.. note::

    This option only filters what the rendered page lists, not what the server
    exposes: the compiled ``importmap.json`` and ``manifest.json`` files keep
    listing every entry of the asset map.

``framework.asset_mapper.importmap_polyfill``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Configure the polyfill for older browsers. By default, the `ES module shim`_ is loaded
via a CDN (i.e. the default value for this setting is ``es-module-shims``):

.. code-block:: yaml

    framework:
        asset_mapper:
            # set this option to false to disable the shim entirely
            # (your website/web app won't work in old browsers)
            importmap_polyfill: false

            # you can also use a custom polyfill by adding it to your importmap.php file
            # and setting this option to the key of that file in the importmap.php file
            # importmap_polyfill: 'custom_polyfill'

.. tip::

    You can tell the AssetMapper to load the `ES module shim`_ locally by
    using the following command, without changing your configuration:

    .. code-block:: terminal

        $ php bin/console importmap:require es-module-shims

``framework.asset_mapper.importmap_script_attributes``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

This is a list of attributes that will be added to the ``<script>`` tags
rendered by the ``{{ importmap() }}`` Twig function:

.. code-block:: yaml

    framework:
        asset_mapper:
            importmap_script_attributes:
                crossorigin: 'anonymous'

.. _asset-mapper-metadata-dir:

``framework.asset_mapper.metadata_dir``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``metadata_dir`` option was introduced in Symfony 8.2.

The ``asset-map:compile`` command writes the ``manifest.json``,
``importmap.json`` and ``entrypoint.*.json`` files to the public assets
directory (``public/assets/`` by default), where anyone can download them.
Only PHP reads those files, so you can store them in a directory that isn't
public:

.. code-block:: yaml

    framework:
        asset_mapper:
            metadata_dir: '%kernel.project_dir%/var/assets'

The command still writes the versioned asset files to the public assets
directory. If you compiled your assets before setting this option, delete the
old JSON files from the public assets directory, because anyone can still
download them.

.. warning::

    Don't use a directory that the ``cache:clear`` command removes, such as
    ``%kernel.cache_dir%`` or ``%kernel.build_dir%``. If those metadata files
    are removed, AssetMapper computes the asset paths and the import map at
    runtime. This doesn't show any error, but it slows down every page that
    renders assets.

.. _latest asset-mapper recipe: https://github.com/symfony/recipes/tree/main/symfony/asset-mapper
.. _import statement: https://caniuse.com/es6-module-dynamic-import
.. _ES6: https://caniuse.com/es6
.. _npm package: https://www.npmjs.com
.. _importmap: https://developer.mozilla.org/en-US/docs/Web/HTML/Element/script/type/importmap
.. _bootstrap: https://www.npmjs.com/package/bootstrap
.. _ES module shim: https://www.npmjs.com/package/es-module-shims
.. _highlight.js: https://www.npmjs.com/package/highlight.js
.. _class syntax: https://caniuse.com/es6-class
.. _UX React Documentation: https://symfony.com/bundles/ux-react/current/index.html
.. _UX Vue.js Documentation: https://symfony.com/bundles/ux-vue/current/index.html
.. _Lighthouse: https://developers.google.com/web/tools/lighthouse
.. _Tailwind: https://tailwindcss.com/
.. _BabdevPagerfantaBundle: https://github.com/BabDev/PagerfantaBundle
.. _Cloudflare: https://www.cloudflare.com/
.. _EasyAdminBundle: https://github.com/EasyCorp/EasyAdminBundle
.. _symfonycasts/tailwind-bundle: https://symfony.com/bundles/TailwindBundle/current/index.html
.. _symfonycasts/sass-bundle: https://symfony.com/bundles/SassBundle/current/index.html
.. _sensiolabs/typescript-bundle: https://github.com/sensiolabs/AssetMapperTypeScriptBundle
.. _`dist/css/bootstrap.min.css file`: https://www.jsdelivr.com/package/npm/bootstrap?tab=files&path=dist%2Fcss#tabRouteFiles
.. _`dynamic import`: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/import
.. _`package.json configuration file`: https://docs.npmjs.com/creating-a-package-json-file
.. _Content Security Policy: https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP
.. _NelmioSecurityBundle: https://symfony.com/bundles/NelmioSecurityBundle/current/index.html#nonce-for-inline-script-handling
.. _strict-dynamic: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Security-Policy/script-src#strict-dynamic
.. _kocal/biome-js-bundle: https://github.com/Kocal/BiomeJsBundle
.. _`SensioLabs Minify Bundle`: https://github.com/sensiolabs/minify-bundle
.. _`es-module-shims`: https://www.npmjs.com/package/es-module-shims
.. _`native import support`: https://caniuse.com/es6-module-dynamic-import)
.. _`the importShim() function`: https://www.npmjs.com/package/es-module-shims#polyfill-edge-case-dynamic-import
.. _`Brotli`: https://en.wikipedia.org/wiki/Brotli
.. _`Zstandard`: https://en.wikipedia.org/wiki/Zstd
.. _`gzip`: https://en.wikipedia.org/wiki/Gzip
.. _`brotli PHP extension`: https://pecl.php.net/package/brotli
.. _`zstd PHP extension`: https://pecl.php.net/package/zstd
.. _`zlib PHP extension`: https://www.php.net/manual/en/book.zlib.php
.. _`Subresource Integrity`: https://developer.mozilla.org/en-US/docs/Web/Security/Subresource_Integrity
