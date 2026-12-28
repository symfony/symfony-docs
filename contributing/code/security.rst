Security Issues
===============

This document explains how Symfony security issues are handled by the
Symfony core team (Symfony being the code hosted under the
`Symfony GitHub organization`_).

Reporting a Security Issue
--------------------------

If you think that you have found a security issue in Symfony, don't use the
bug tracker and don't publish it publicly. Instead, all security issues must
be sent to **security [at] symfony.com**. Emails sent to this address are
forwarded to the Symfony core team private mailing-list.

Symfony is a `CVE Numbering Authority`_ (CNA), so it assigns the CVE identifiers
of vulnerabilities found in its projects. To request a CVE identifier, send an
email to the same address, even if the vulnerability is already public.

The following issues are not considered security issues and should be handled
as regular bug fixes (if you have any doubts, don't hesitate to send us an
email for confirmation):

* Any security issues found in debug tools that must never be enabled in
  production (including the web profiler or anything enabled when ``APP_DEBUG``
  is set to ``true`` or ``APP_ENV`` set to anything but ``prod``);

* Any security issues found in classes provided to help for testing that should
  never be used in production (like for instance mock classes that contain
  ``Mock`` in their name or classes in the ``Test`` namespace);

* Any fix that can be classified as **security hardening** like route
  enumeration, login throttling bypasses, timing attacks, lack of
  ``SensitiveParameter`` attributes, or denial of service attacks that PHP stops
  by itself (see below).

A denial of service is a security issue when untrusted input can reach the code
in a default or documented configuration and, for example:

* the PHP process crashes, or its memory runs out outside of ``memory_limit``;
* a payload of a few kilobytes takes seconds to process, because the cost grows
  faster than quadratically with the size of the payload;
* the payload bypasses a limit that the code sets on purpose;
* a client can make a page fail for the other visitors;
* nothing stops the processing, like in a Messenger worker that sends emails.

It is a security hardening when the cost grows quadratically at most,
``max_execution_time`` stops the request and the memory stays within
``memory_limit``. A PHP error that ends a single request is not a denial of
service.

In any case, the core team has the final decision on which issues are
considered security vulnerabilities.

Security Bug Bounties
---------------------

Symfony is an Open-Source project where most of the work is done by volunteers.
We appreciate that developers are trying to find security issues in Symfony and
report them responsibly, but we are currently unable to pay bug bounties.

Resolving Process
-----------------

For each report, we first try to confirm the vulnerability. When it is
confirmed, the core team works on a solution following these steps:

#. Send an acknowledgment to the reporter;
#. Work on a patch;
#. Reserve a CVE identifier and send it to the reporter;
#. Write a security announcement for the official Symfony `blog`_ about the
   vulnerability. This post should contain the following information:

   * a title that always include the "Security release" string;
   * a description of the vulnerability;
   * the affected versions;
   * the possible exploits;
   * how to patch/upgrade/workaround affected applications;
   * the CVE identifier;
   * credits.
#. Send the patch and the announcement to the reporter for review;
#. Apply the patch to all maintained versions of Symfony;
#. Package new versions for all affected versions;
#. Publish the post on the official Symfony `blog`_ (it must also be added to
   the "`Security Advisories`_" category);
#. Publish the CVE record in the CVE List no later than one day after the blog
   post;
#. Update the public `security advisories database`_ maintained by the
   FriendsOfPHP organization and which is used by
   :ref:`the check:security command <security-checker>`.

.. note::

    Releases that include security issues should not be done on Saturday or
    Sunday, except if the vulnerability has been publicly posted.

.. note::

    While we are working on a patch, please do not reveal the issue publicly.

.. note::

    The resolution takes anywhere between a couple of days to a month depending
    on its complexity and the coordination with the downstream projects (see
    next paragraph).

Collaborating with Downstream Open-Source Projects
--------------------------------------------------

As Symfony is used by many large Open-Source projects, we standardized the way
the Symfony security team collaborates on security issues with downstream
projects. The process works as follows:

#. After the Symfony security team has acknowledged a security issue, it
   immediately sends an email to the downstream project security teams to
   inform them of the issue;

#. The Symfony security team creates a private Git repository to ease the
   collaboration on the issue and access to this repository is given to the
   Symfony security team, to the Symfony contributors that are impacted by
   the issue, and to one representative of each downstream projects;

#. All people with access to the private repository work on a solution to
   solve the issue via pull requests, code reviews, and comments;

#. Once the fix is found, all involved projects collaborate to find the best
   date for a joint release (there is no guarantee that all releases will
   be at the same time but we will try hard to make them at about the same
   time). When the issue is not known to be exploited in the wild, a period
   of two weeks is considered a reasonable amount of time.

The list of downstream projects participating in this process is kept as small
as possible in order to better manage the flow of confidential information
prior to disclosure. As such, projects are included at the sole discretion of
the Symfony security team.

As of today, the following projects have validated this process and are part
of the downstream projects included in this process:

* Drupal (releases typically happen on Wednesdays)
* eZPublish

Issue Severity
--------------

In order to determine the severity of a security issue we take into account
the complexity of any potential attack, the impact of the vulnerability and
also how many projects it is likely to affect. This score out of 15 is then
converted into a level of: Low, Medium, High, Critical, or Exceptional.

Attack Complexity
~~~~~~~~~~~~~~~~~

*Score of between 1 and 5 depending on how complex it is to exploit the
vulnerability*

* 4 - 5 Basic: attacker must follow a set of simple steps
* 2 - 3 Complex: attacker must follow non-intuitive steps with a high level
  of dependencies
* 1 - 2 High: A successful attack depends on conditions beyond the attacker's
  control. That is, a successful attack cannot be accomplished at will, but
  requires the attacker to invest in some measurable amount of effort in
  preparation or execution against the vulnerable component before a successful
  attack can be expected.

Impact
~~~~~~

*Scores from the following areas are added together to produce a score. The
score for Impact is capped at 6. Each area is scored between 0 and 4.*

* Integrity: Does this vulnerability cause non-public data to be accessible?
  If so, does the attacker have control over the data disclosed? (0-4)
* Disclosure: Can this exploit allow system data (or data handled by the
  system) to be compromised? If so, does the attacker have control over
  modification? (0-4)
* Code Execution: Does the vulnerability allow arbitrary code to be executed
  on an end-users system, or the server that it runs on? (0-4)
* Availability: Is the availability of a service or application affected? Is
  it reduced availability or total loss of availability of a service /
  application? Availability includes networked services (e.g. databases) or
  resources such as consumption of network bandwidth, processor cycles, or
  disk space. (0-4)

Affected Projects
~~~~~~~~~~~~~~~~~

*Scores from the following areas are added together to produce a score. The
score for Affected Projects is capped at 4.*

* Will it affect some or all using a component? (1-2)
* Is the usage of the component that would cause such a thing already
  considered bad practice? (0-1)
* How common/popular is the component (e.g. Console vs HttpFoundation vs
  Lock)? (0-2)
* Are a number of well-known open source projects using Symfony affected
  that requires coordinated releases? (0-1)

Score Totals
~~~~~~~~~~~~

* Attack Complexity: 1 - 5
* Impact: 1 - 6
* Affected Projects: 1 - 4

Severity levels
~~~~~~~~~~~~~~~

* Low: 1 - 5
* Medium: 6 - 10
* High: 11 - 12
* Critical: 13 - 14
* Exceptional: 15

Security Advisories
-------------------

.. tip::

    You can check your Symfony application for known security vulnerabilities
    using :ref:`the check:security command <security-checker>`.

Check the `Security Advisories`_ blog category for a list of all security
vulnerabilities that were fixed in Symfony releases, starting from Symfony
1.0.0.

.. _`Symfony GitHub organization`: https://github.com/symfony
.. _`blog`: https://symfony.com/blog/
.. _`security advisories database`: https://github.com/FriendsOfPHP/security-advisories
.. _`CVE Numbering Authority`: https://symfony.com/cna
.. _`Security Advisories`: https://symfony.com/blog/category/security-advisories
