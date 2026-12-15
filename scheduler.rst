Scheduler
=========

.. admonition:: Screencast
    :class: screencast

    Like video tutorials? Check out this `Scheduler quick-start screencast`_.

The scheduler component manages task scheduling within your PHP application, like
running a task each night at 3 AM, every two weeks except for holidays or any
other custom schedule you might need.

This component is useful to schedule tasks like maintenance (database cleanup,
cache clearing, etc.), background processing (queue handling, data synchronization,
etc.), periodic data updates, scheduled notifications (emails, alerts), and more.

This document focuses on using the Scheduler component in the context of a
full-stack Symfony application.

Installation
------------

Run this command to install the scheduler component:

.. code-block:: terminal

    $ composer require symfony/scheduler

.. note::

    In applications using :ref:`Symfony Flex <symfony-flex>`, installing the component
    also creates an initial schedule that's ready to start adding your tasks.

Symfony Scheduler Basics
------------------------

The main benefit of using this component is that automation is managed by your
application, which gives you a lot of flexibility that is not possible with cron
jobs (e.g. dynamic schedules based on certain conditions).

At its core, the Scheduler component allows you to create a task (called a message)
that is executed by a service and repeated on some schedule. It has some similarities
with the :doc:`Symfony Messenger </messenger>` component (such as message,
handler, bus, transport, etc.), but the main difference is that Messenger can't
handle repetitive tasks at regular intervals.

Consider the following example of an application that sends some reports to
customers on a scheduled basis. First, create a Scheduler message that represents
the task of creating a report::

    // src/Scheduler/Message/SendDailySalesReports.php
    namespace App\Scheduler\Message;

    class SendDailySalesReports
    {
        public function __construct(private int $id) {}

        public function getId(): int
        {
            return $this->id;
        }
    }

Next, create the handler that processes that kind of message::

    // src/Scheduler/Handler/SendDailySalesReportsHandler.php
    namespace App\Scheduler\Handler;

    use App\Scheduler\Message\SendDailySalesReports;
    use Symfony\Component\Messenger\Attribute\AsMessageHandler;

    #[AsMessageHandler]
    class SendDailySalesReportsHandler
    {
        public function __invoke(SendDailySalesReports $message)
        {
            // ... do some work to send the report to the customers
        }
    }

Instead of sending these messages immediately (as in the Messenger component),
the goal is to create them based on a predefined frequency. This is possible
thanks to :class:`Symfony\\Component\\Scheduler\\Messenger\\SchedulerTransport`,
a special transport for Scheduler messages.

The transport generates various messages autonomously according to the assigned
frequencies. The following images illustrate the differences between the
processing of messages in Messenger and Scheduler components:

In Messenger:

.. image:: /_images/components/messenger/basic_cycle.png
    :alt: Symfony Messenger basic cycle

In Scheduler:

.. image:: /_images/components/scheduler/scheduler_cycle.png
    :alt: Symfony Scheduler basic cycle

Another important difference is that messages in the Scheduler component are
recurring. They are represented via the :class:`Symfony\\Component\\Scheduler\\RecurringMessage`
class.

.. _scheduler_attaching-recurring-messages:

Attaching Recurring Messages to a Schedule
------------------------------------------

The configuration of the message frequency is stored in a class that implements
:class:`Symfony\\Component\\Scheduler\\ScheduleProviderInterface`. This provider
uses the method :method:`Symfony\\Component\\Scheduler\\ScheduleProviderInterface::getSchedule`
to return a :class:`Symfony\\Component\\Scheduler\\Schedule`, which is a
group of recurring messages. Each recurring message pairs a message (such as
the ``SendDailySalesReports`` message created above) with a trigger that
defines how often the message is generated.

The :class:`Symfony\\Component\\Scheduler\\Attribute\\AsSchedule` attribute,
which by default references the schedule named ``default``, registers the
provider on a particular schedule. The following provider generates the
``SendDailySalesReports`` message every day at midnight::

    // src/Scheduler/SaleTaskProvider.php
    namespace App\Scheduler;

    use App\Scheduler\Message\SendDailySalesReports;
    use Symfony\Component\Scheduler\Attribute\AsSchedule;
    use Symfony\Component\Scheduler\RecurringMessage;
    use Symfony\Component\Scheduler\Schedule;
    use Symfony\Component\Scheduler\ScheduleProviderInterface;

    #[AsSchedule]
    class SaleTaskProvider implements ScheduleProviderInterface
    {
        public function getSchedule(): Schedule
        {
            return (new Schedule())
                ->add(
                    // '@daily' = every day at midnight (equivalent to '0 0 * * *' in cron)
                    RecurringMessage::cron('@daily', new SendDailySalesReports(123))

                    // you can pass more recurring messages to add them to this schedule...
                );
        }
    }

The next section explains all the triggers you can use to define the
frequency of the messages.

.. tip::

    The schedule name must be unique and by default, it is ``default``. The transport name follows
    the syntax: ``scheduler_nameofyourschedule`` (e.g. ``scheduler_default``).

.. tip::

    You can consume all your scheduler transports at once by using a regular
    expression with the ``messenger:consume`` command (e.g.
    ``php bin/console messenger:consume 'scheduler_.*'``). Quote the pattern
    so your shell doesn't expand it.

.. tip::

    `Memoizing`_ your schedule is a good practice to prevent unnecessary reconstruction
    if the ``getSchedule()`` method is checked by another service.

Scheduling Recurring Messages
-----------------------------

A ``RecurringMessage`` is a message associated with a trigger, which configures
the frequency of the message. Symfony provides different types of triggers:

:class:`Symfony\\Component\\Scheduler\\Trigger\\CronExpressionTrigger`
    A trigger that uses the same syntax as the `cron command-line utility`_.

:class:`Symfony\\Component\\Scheduler\\Trigger\\CallbackTrigger`
    A trigger that uses a callback to determine the next run date.

:class:`Symfony\\Component\\Scheduler\\Trigger\\ExcludeTimeTrigger`
    A trigger that excludes certain times from a given trigger.

:class:`Symfony\\Component\\Scheduler\\Trigger\\ExcludeTimeOfDayTrigger`
    A trigger that excludes the same time window every day from a given
    trigger.

:class:`Symfony\\Component\\Scheduler\\Trigger\\JitterTrigger`
    A trigger that adds a random jitter to a given trigger. The jitter is some
    time that is added to the original triggering date/time. This
    allows distributing the load of the scheduled tasks instead of running them
    all at the exact same time.

:class:`Symfony\\Component\\Scheduler\\Trigger\\PeriodicalTrigger`
    A trigger that uses a ``DateInterval`` to determine the next run date.

The :class:`Symfony\\Component\\Scheduler\\Trigger\\JitterTrigger`,
:class:`Symfony\\Component\\Scheduler\\Trigger\\ExcludeTimeTrigger` and
:class:`Symfony\\Component\\Scheduler\\Trigger\\ExcludeTimeOfDayTrigger`
are decorators and modify the behavior of the trigger they wrap. You can get
the decorated trigger as well as the decorators by calling the
:method:`Symfony\\Component\\Scheduler\\Trigger\\AbstractDecoratedTrigger::inner`
and :method:`Symfony\\Component\\Scheduler\\Trigger\\AbstractDecoratedTrigger::decorators`
methods::

    $trigger = new ExcludeTimeTrigger(
        new JitterTrigger(CronExpressionTrigger::fromSpec('#midnight', 'my task')),
        new \DateTimeImmutable('2025-12-24'),
        new \DateTimeImmutable('2025-12-26'),
    );

    $trigger->inner(); // CronExpressionTrigger
    $trigger->decorators(); // [ExcludeTimeTrigger, JitterTrigger]

Most of them can be created via the :class:`Symfony\\Component\\Scheduler\\RecurringMessage`
class, as shown in the following examples.

Cron Expression Triggers
~~~~~~~~~~~~~~~~~~~~~~~~

Before using cron triggers, you have to install the following dependency:

.. code-block:: terminal

    $ composer require dragonmantank/cron-expression

Then, define the trigger date/time using the same syntax as the
`cron command-line utility`_::

    RecurringMessage::cron('* * * * *', new Message());

    // optionally you can define the timezone used by the cron expression
    RecurringMessage::cron('* * * * *', new Message(), new \DateTimeZone('Africa/Malabo'));

.. tip::

    Check out the `crontab.guru website`_ if you need help to construct/understand
    cron expressions.

You can also use some special values that represent common cron expressions:

* ``@yearly``, ``@annually`` - Run once a year, midnight, Jan. 1 - ``0 0 1 1 *``
* ``@monthly`` - Run once a month, midnight, first of month - ``0 0 1 * *``
* ``@weekly`` - Run once a week, midnight on Sun - ``0 0 * * 0``
* ``@daily``, ``@midnight`` - Run once a day, midnight - ``0 0 * * *``
* ``@hourly`` - Run once an hour, first minute - ``0 * * * *``

For example::

    RecurringMessage::cron('@daily', new Message());

.. tip::

    You can also define cron tasks using :ref:`the AsCronTask attribute <scheduler-attributes-cron-task>`.

.. _scheduler-hashed-cron-expressions:

Hashed Cron Expressions
.......................

If you have many triggers scheduled at the same time (for example, at midnight, ``0 0 * * *``),
this will create a very long list of schedules running at that exact time.
This may cause an issue if a task has a memory leak.

You can add a hash symbol (``#``) in expressions to generate random values.
Although the values are random, they are predictable and consistent because they
are generated based on the message. A message with the string representation ``my task``
and a defined frequency of ``# # * * *`` will have an idempotent frequency
of ``30 0 * * *`` (every day at 12:30am).

You can also use hash ranges (``#(x-y)``) to define the list of possible values
for that random part. For example, ``# #(0-7) * * *`` means daily, some time
between midnight and 7am. Using the ``#`` without a range creates a range of any
valid value for the field. ``# # # # #`` is short for ``#(0-59) #(0-23) #(1-28)
#(1-12) #(0-6)``.

You can also use some special values that represent common hashed cron expressions:

======================  ========================================================================
Alias                   Converts to
======================  ========================================================================
``#hourly``             ``# * * * *`` (at some minute every hour)
``#daily``              ``# # * * *`` (at some time every day)
``#weekly``             ``# # * * #`` (at some time every week)
``#weekly@midnight``    ``# #(0-2) * * #`` (at ``#midnight`` one day every week)
``#monthly``            ``# # # * *`` (at some time on some day, once per month)
``#monthly@midnight``   ``# #(0-2) # * *`` (at ``#midnight`` on some day, once per month)
``#annually``           ``# # # # *`` (at some time on some day, once per year)
``#annually@midnight``  ``# #(0-2) # # *``  (at ``#midnight`` on some day, once per year)
``#yearly``             ``# # # # *`` alias for ``#annually``
``#yearly@midnight``    ``# #(0-2) # # *`` alias for ``#annually@midnight``
``#midnight``           ``# #(0-2) * * *`` (at some time between midnight and 2:59am, every day)
======================  ========================================================================

For example::

    RecurringMessage::cron('#midnight', new Message());

.. note::

    The day of month range is ``1-28`` to account for February, which has a
    minimum of 28 days.

Periodical Triggers
~~~~~~~~~~~~~~~~~~~

These triggers allow you to configure the frequency using different data types
(``string``, ``integer``, ``DateInterval``). They also support the `relative formats`_
defined by PHP datetime functions::

    RecurringMessage::every('10 seconds', new Message());
    RecurringMessage::every('3 weeks', new Message());
    RecurringMessage::every('first Monday of next month', new Message());

.. note::

    Comma-separated weekdays (e.g., ``'Monday, Thursday, Saturday'``) are not supported
    by the ``every()`` method. For multiple weekdays, use cron expressions instead:

    .. code-block:: diff

        - RecurringMessage::every('Monday, Thursday, Saturday', new Message());
        + RecurringMessage::cron('5 12 * * 1,4,6', new Message());

.. tip::

    You can also define periodic tasks using :ref:`the AsPeriodicTask attribute <scheduler-attributes-periodic-task>`.

You can also define ``from`` and ``until`` times for your schedule::

    // create a message every day at 13:00
    $from = new \DateTimeImmutable('13:00', new \DateTimeZone('Europe/Paris'));
    RecurringMessage::every('1 day', new Message(), $from);

    // create a message every day until a specific date
    $until = '2023-06-12';
    RecurringMessage::every('1 day', new Message(), null, $until);

    // combine from and until for more precise control
    $from = new \DateTimeImmutable('2023-01-01 13:47', new \DateTimeZone('Europe/Paris'));
    $until = '2023-06-12';
    RecurringMessage::every('first Monday of next month', new Message(), $from, $until);

When starting the scheduler, the message isn't sent to the messenger immediately.
If you don't set a ``from`` parameter, the first frequency period starts from the
moment the scheduler runs. For example, if you start it at 8:33 and the message
is scheduled hourly, it will run at 9:33, 10:33, 11:33, etc.

Excluding a Daily Time Window
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``ExcludeTimeOfDayTrigger`` class was introduced in Symfony 8.2.

Some messages must not run during a period that repeats every day, such as
a nightly maintenance or backup window. The ``ExcludeTimeTrigger`` can't
handle this case because it excludes a single period between two absolute
dates. Instead, wrap the trigger in an
:class:`Symfony\\Component\\Scheduler\\Trigger\\ExcludeTimeOfDayTrigger`
and pass the start and end times of the window (in ``H:i`` or ``H:i:s``
format)::

    use App\Message\ProcessPendingOrders;
    use Symfony\Component\Scheduler\RecurringMessage;
    use Symfony\Component\Scheduler\Trigger\CronExpressionTrigger;
    use Symfony\Component\Scheduler\Trigger\ExcludeTimeOfDayTrigger;

    // runs every 10 minutes, except between 23:00 and 04:00 (both included)
    RecurringMessage::trigger(
        new ExcludeTimeOfDayTrigger(
            CronExpressionTrigger::fromSpec('*/10 * * * *'),
            '23:00',
            '04:00'
        ),
        new ProcessPendingOrders()
    );

When the end time is earlier than the start time, as in the previous example,
the window spans midnight. The start and end times must be different.

By default, the window times use the timezone of the run dates calculated
by the decorated trigger. Pass a ``DateTimeZone`` object as the fourth
argument to use another timezone. This keeps the window at the same local
time even if the decorated trigger works in UTC::

    new ExcludeTimeOfDayTrigger(
        CronExpressionTrigger::fromSpec('*/10 * * * *'),
        '23:00',
        '04:00',
        new \DateTimeZone('Europe/Paris')
    );

The window uses local clock times, so it doesn't move on the days when
a daylight saving time change skips or repeats an hour.

If all the run dates of the decorated trigger fall inside the window, the
trigger stops searching after one year and returns no next run date.

Custom Triggers
~~~~~~~~~~~~~~~

Custom triggers allow you to configure any frequency dynamically. They are created
as services that implement :class:`Symfony\\Component\\Scheduler\\Trigger\\TriggerInterface`.

For example, if you want to send customer reports daily except for holiday periods::

    // src/Scheduler/Trigger/ExcludeHolidaysTrigger.php
    namespace App\Scheduler\Trigger;

    class ExcludeHolidaysTrigger implements TriggerInterface
    {
        public function __construct(private TriggerInterface $inner)
        {
        }

        // use this method to give a nice displayable name to
        // identify your trigger (it eases debugging)
        public function __toString(): string
        {
            return $this->inner.' (except holidays)';
        }

        public function getNextRunDate(\DateTimeImmutable $run): ?\DateTimeImmutable
        {
            if (!$nextRun = $this->inner->getNextRunDate($run)) {
                return null;
            }

            // loop until you get the next run date that is not a holiday
            while ($this->isHoliday($nextRun)) {
                $nextRun = $this->inner->getNextRunDate($nextRun);
            }

            return $nextRun;
        }

        private function isHoliday(\DateTimeImmutable $timestamp): bool
        {
            // add some logic to determine if the given $timestamp is a holiday
            // return true if holiday, false otherwise
        }
    }

Then, define your recurring message::

    RecurringMessage::trigger(
        new ExcludeHolidaysTrigger(
            CronExpressionTrigger::fromSpec('@daily'),
        ),
        new SendDailySalesReports('...'),
    );

Finally, the recurring message has to be attached to a schedule::

    // src/Scheduler/SaleTaskProvider.php
    namespace App\Scheduler;

    #[AsSchedule('uptoyou')]
    class SaleTaskProvider implements ScheduleProviderInterface
    {
        public function getSchedule(): Schedule
        {
            return $this->schedule ??= new Schedule()
                ->add(
                    RecurringMessage::trigger(
                        new ExcludeHolidaysTrigger(
                            CronExpressionTrigger::fromSpec('@daily'),
                        ),
                        new SendDailySalesReports()
                    ),
                    RecurringMessage::cron('3 8 * * 1', new CleanUpOldSalesReport())
                );
        }
    }

So, this ``RecurringMessage`` will contain both the trigger, defining the
generation frequency of the message, and the message itself, the one to be
processed by a specific handler.

But what is interesting to know is that it also provides you with the ability to
generate your message(s) dynamically.

A Dynamic Vision for the Messages Generated
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

This proves particularly useful when the message depends on data stored in
databases or third-party services.

Following the previous example of report generation: they depend on customer requests.
Depending on the specific demands, any number of reports may need to be generated
at a defined frequency. For these dynamic scenarios, it gives you the capability
to dynamically define your message(s) instead of statically. This is achieved by
defining a :class:`Symfony\\Component\\Scheduler\\Trigger\\CallbackMessageProvider`.

This means you can dynamically, at runtime, define your message(s)
through a callback that gets executed each time the scheduler transport
checks for messages to be generated::

    // src/Scheduler/SaleTaskProvider.php
    namespace App\Scheduler;

    #[AsSchedule('uptoyou')]
    class SaleTaskProvider implements ScheduleProviderInterface
    {
        public function getSchedule(): Schedule
        {
            return $this->schedule ??= new Schedule()
                ->add(
                    RecurringMessage::trigger(
                        new ExcludeHolidaysTrigger(
                            CronExpressionTrigger::fromSpec('@daily'),
                        ),
                        // instead of being static as in the previous example
                        new CallbackMessageProvider([$this, 'generateReports'], 'foo')
                    ),
                    RecurringMessage::cron('3 8 * * 1', new CleanUpOldSalesReport())
                );
        }

        public function generateReports(MessageContext $context)
        {
            // ...
            yield new SendDailySalesReports();
            yield new ReportSomethingReportSomethingElse();
        }
    }

Exploring Alternatives for Crafting Your Recurring Messages
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

There is also another way to build a ``RecurringMessage``, and this can be done
by adding one of these attributes to a service or a command:
:class:`Symfony\\Component\\Scheduler\\Attribute\\AsPeriodicTask` and
:class:`Symfony\\Component\\Scheduler\\Attribute\\AsCronTask`.

For both of these attributes, you have the ability to define the schedule to
use via the ``schedule`` option. By default, the ``default`` named schedule will
be used. Also, by default, the ``__invoke`` method of your service will be called,
but it's also possible to specify the method to call via the ``method`` option
and you can define arguments via the ``arguments`` option if necessary.

By default, tasks are scheduled in all
:ref:`configuration environments <configuration-environments>`. Use the ``env``
option to schedule them only in some environments (e.g. to not send reports
while developing the application).

.. versionadded:: 8.2

    The ``env`` option was introduced in Symfony 8.2.

Use the ``stamps`` option to add
:ref:`Messenger stamps <messenger-envelopes-stamps>` to the message dispatched
for the task (e.g. to delay it). Attributes can't hold objects, so list the
stamp classes instead of their instances. When a stamp needs constructor
arguments, map its class to them::

    // src/Scheduler/Task/SendDailySalesReports.php
    namespace App\Scheduler\Task;

    use Symfony\Component\Messenger\Stamp\DelayStamp;
    use Symfony\Component\Messenger\Stamp\DispatchAfterCurrentBusStamp;
    use Symfony\Component\Scheduler\Attribute\AsCronTask;

    #[AsCronTask('0 2 * * *', transports: 'async', stamps: [
        // a stamp without constructor arguments
        DispatchAfterCurrentBusStamp::class,
        // a stamp with its constructor arguments; a single argument can also be
        // passed without the array (e.g. DelayStamp::class => 7000). A DelayStamp
        // only delays the task when it's dispatched to a Messenger transport
        DelayStamp::class => [7000],
    ])]
    class SendDailySalesReports
    {
        public function __invoke()
        {
            // ...
        }
    }

.. versionadded:: 8.2

    The ``stamps`` option was introduced in Symfony 8.2.

.. _scheduler-attributes-cron-task:

``AsCronTask`` Example
......................

This is the most basic way to define a cron trigger with this attribute::

    // src/Scheduler/Task/SendDailySalesReports.php
    namespace App\Scheduler\Task;

    use Symfony\Component\Scheduler\Attribute\AsCronTask;

    #[AsCronTask('0 0 * * *')]
    class SendDailySalesReports
    {
        public function __invoke()
        {
            // ...
        }
    }

The attribute takes more parameters to customize the trigger::

    // randomly adds up to 6 seconds to the trigger time to avoid load spikes
    #[AsCronTask('0 0 * * *', jitter: 6)]

    // defines the method name to call instead as well as the arguments to pass to it
    #[AsCronTask('0 0 * * *', method: 'sendEmail', arguments: ['email' => 'admin@example.com'])]

    // defines the timezone to use
    #[AsCronTask('0 0 * * *', timezone: 'Africa/Malabo')]

    // dispatches the task to the given Messenger transport instead of running
    // it in the scheduler worker (see "Efficient Management With Symfony Scheduler")
    #[AsCronTask('0 0 * * *', transports: 'async')]

    // schedules the task only in the given environment(s); pass an array
    // of environment names to schedule it in several environments
    #[AsCronTask('0 0 * * *', env: 'prod')]

    // adds Messenger stamps to the message dispatched for the task
    #[AsCronTask('0 0 * * *', transports: 'async', stamps: [
        DelayStamp::class => [1000],
    ])]

    // when applying this attribute to a Symfony console command, you can pass
    // arguments and options to the command using the 'arguments' option:
    #[AsCronTask('0 0 * * *', arguments: 'some_argument --some-option --another-option=some_value')]
    #[AsCommand(name: 'app:my-command')]
    class MyCommand

.. _scheduler-attributes-periodic-task:

``AsPeriodicTask`` Example
..........................

This is the most basic way to define a periodic trigger with this attribute::

    // src/Scheduler/Task/SendDailySalesReports.php
    namespace App\Scheduler\Task;

    use Symfony\Component\Scheduler\Attribute\AsPeriodicTask;

    #[AsPeriodicTask(frequency: '1 day', from: '2022-01-01', until: '2023-06-12')]
    class SendDailySalesReports
    {
        public function __invoke()
        {
            // ...
        }
    }

.. note::

    The ``from`` and ``until`` options are optional. If not defined, the task
    will be executed indefinitely.

The ``#[AsPeriodicTask]`` attribute takes many parameters to customize the trigger::

    // the frequency can be defined as an integer representing the number of seconds
    #[AsPeriodicTask(frequency: 86400)]

    // randomly adds up to 6 seconds to the trigger time to avoid load spikes
    #[AsPeriodicTask(frequency: '1 day', jitter: 6)]

    // dispatches the task to the given Messenger transport instead of running
    // it in the scheduler worker (see "Efficient Management With Symfony Scheduler")
    #[AsPeriodicTask(frequency: '1 day', transports: 'async')]

    // schedules the task only in the given environment(s)
    #[AsPeriodicTask(frequency: '1 day', env: ['prod', 'staging'])]

    // adds Messenger stamps to the message dispatched for the task
    #[AsPeriodicTask(frequency: '1 day', transports: 'async', stamps: [
        DelayStamp::class => [1000],
    ])]

    // defines the method name to call instead as well as the arguments to pass to it
    #[AsPeriodicTask(frequency: '1 day', method: 'sendEmail', arguments: ['email' => 'admin@symfony.com'])]
    class SendDailySalesReports
    {
        public function sendEmail(string $email): void
        {
            // ...
        }
    }

    // when applying this attribute to a Symfony console command, you can pass
    // arguments and options to the command using the 'arguments' option:
    #[AsPeriodicTask(frequency: '1 day', arguments: 'some_argument --some-option --another-option=some_value')]
    #[AsCommand(name: 'app:my-command')]
    class MyCommand

Managing Scheduled Messages
---------------------------

Modifying Scheduled Messages in Real-Time
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

While planning a schedule in advance is beneficial, it is rare for a schedule to
remain static over time. After a certain period, some ``RecurringMessages`` may
become obsolete, while others may need to be integrated into the planning.

As a general practice, to reduce the workload, the recurring messages in
the schedules are stored in memory to avoid recalculation each time the scheduler
transport generates messages. However, this approach has a drawback.

Following the same report generation example as above, the company might do some
promotions during specific periods (and they need to be communicated repetitively
throughout a given timeframe) or the deletion of old reports needs to be stopped
under certain circumstances.

This is why the ``Scheduler`` incorporates a mechanism to dynamically modify the
schedule and consider all changes in real time.

.. _scheduler-modify-schedule:

Strategies for Adding, Removing, and Modifying Entries within the Schedule
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The schedule provides you with the ability to :method:`Symfony\\Component\\Scheduler\\Schedule::add`,
:method:`Symfony\\Component\\Scheduler\\Schedule::remove`, or :method:`Symfony\\Component\\Scheduler\\Schedule::clear`
all associated recurring messages, resulting in the reset and recalculation of
the in-memory stack of recurring messages.

For instance, for various reasons, if there's no need to generate a report, a
callback can be employed to conditionally skip generating some or all reports.

However, if the intention is to completely remove a recurring message and its recurrence,
the :class:`Symfony\\Component\\Scheduler\\Schedule` offers a :method:`Symfony\\Component\\Scheduler\\Schedule::remove`
or a :method:`Symfony\\Component\\Scheduler\\Schedule::removeById` method. This can
be particularly useful in your case, especially if you need to halt the generation
of the recurring message, which involves deleting old reports.

In your handler, you can check a condition and, if it's met, access the
:class:`Symfony\\Component\\Scheduler\\Schedule` and invoke this method::

    // src/Scheduler/SaleTaskProvider.php
    namespace App\Scheduler;

    #[AsSchedule('uptoyou')]
    class SaleTaskProvider implements ScheduleProviderInterface
    {
        public function getSchedule(): Schedule
        {
            $this->removeOldReports = RecurringMessage::cron('3 8 * * 1', new CleanUpOldSalesReport());

            return $this->schedule ??= new Schedule()
                ->add(
                    // ...
                    $this->removeOldReports,
                );
        }

        // ...

        public function removeCleanUpMessage()
        {
            $this->getSchedule()->getSchedule()->remove($this->removeOldReports);
        }
    }

    // src/Scheduler/Handler/CleanUpOldSalesReportHandler.php
    namespace App\Scheduler\Handler;

    #[AsMessageHandler]
    class CleanUpOldSalesReportHandler
    {
        public function __invoke(CleanUpOldSalesReport $cleanUpOldSalesReport): void
        {
            // do some work here...

            if ($isFinished) {
                $this->mySchedule->removeCleanUpMessage();
            }
        }
    }

These methods change the schedule kept in memory by the process that calls
them, so they only have an effect in the worker that consumes the schedule. The
handler above runs in that worker as long as its message isn't
:ref:`routed to another transport <scheduler-messenger-routing>`.

However, this system may not be the most suitable for all scenarios. Also,
the handler should ideally be designed to process the type of message it is
intended for, without making decisions about adding or removing a new recurring
message.

For instance, if, due to an external event, there is a need to add a recurrent
message aimed at deleting reports, it can be challenging to achieve within the
handler. This is because the handler will no longer be called or executed once
there are no more messages of that type.

When the recurring messages come from data that changes outside the worker (for
example, tasks edited by users in a form), read that data in the schedule
provider and restart the workers of the schedule after each change. The new
workers call the provider again and, if the schedule is
:ref:`stateful <scheduler-stateful-schedules>`, they resume from the last run
instead of starting over::

    // src/Controller/TaskController.php
    namespace App\Controller;

    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\Messenger\WorkerRestarter;

    class TaskController extends AbstractController
    {
        public function __construct(
            private WorkerRestarter $workerRestarter,
        ) {
        }

        public function save(): Response
        {
            // ... save the task in the database

            // the workers of the "default" schedule (transport "scheduler_default")
            // exit after handling their current message and the process
            // manager (e.g. Supervisor) starts new ones with the updated schedule
            ($this->workerRestarter)('scheduler_default');

            // ...
        }
    }

Run the ``messenger:stop-workers scheduler_default`` command to do the same
from the command line.

.. versionadded:: 8.2

    The ``WorkerRestarter`` class was introduced in Symfony 8.2.

The Scheduler also features an event system that is integrated into a
Symfony full-stack application by building on top of Symfony Messenger events.
These events are dispatched through a listener, providing a useful way to
respond.

Managing Scheduled Messages via Events
--------------------------------------

A Strategic Event Handling
~~~~~~~~~~~~~~~~~~~~~~~~~~

The goal is to provide flexibility in deciding when to take action while
preserving decoupling. Three primary event types have been introduced:

* ``PRE_RUN_EVENT``
* ``POST_RUN_EVENT``
* ``FAILURE_EVENT``

Access to the schedule is an important feature, allowing you to add or remove
message types. Additionally, it will be possible to access the
currently processed message and its message context.

In this scenario, you can listen to the ``PRE_RUN_EVENT`` and
check if a certain condition is met. For instance, you might decide to add a
recurring message for cleaning old reports again, with the same or different
configurations, or add any other recurring message(s).

If you had chosen to handle the deletion of the recurring message, you could
have done so in a listener for this event. Importantly, it provides a specific
feature :method:`Symfony\\Component\\Scheduler\\Event\\PreRunEvent::shouldCancel`
that allows you to prevent the message of the deleted recurring message from
being transferred and processed by its handler::

    // src/Scheduler/SaleTaskProvider.php
    namespace App\Scheduler;

    #[AsSchedule('uptoyou')]
    class SaleTaskProvider implements ScheduleProviderInterface
    {
        public function __construct(private EventDispatcherInterface $dispatcher)
        {
        }

        public function getSchedule(): Schedule
        {
            $this->removeOldReports = RecurringMessage::cron('3 8 * * 1', new CleanUpOldSalesReport());

            return $this->schedule ??= new Schedule($this->dispatcher)
                ->add(
                    // ...
                )
                ->before(function(PreRunEvent $event) {
                    $message = $event->getMessage();
                    $messageContext = $event->getMessageContext();

                    // can access the schedule
                    $schedule = $event->getSchedule()->getSchedule();

                    // can directly target the RecurringMessage being processed
                    $schedule->removeById($messageContext->id);

                    // allows calling ShouldCancel() to avoid handling the message
                    $event->shouldCancel(true);
                })
                ->after(function(PostRunEvent $event) {
                    // Do what you want
                })
                ->onFailure(function(FailureEvent $event) {
                    // Do what you want
                });
        }
    }

.. _scheduler-events:

Scheduler Events
~~~~~~~~~~~~~~~~

PreRunEvent
...........

**Event Class**: :class:`Symfony\\Component\\Scheduler\\Event\\PreRunEvent`

``PreRunEvent`` allows you to modify the :class:`Symfony\\Component\\Scheduler\\Schedule`
or cancel a message before it's consumed::

    use Symfony\Component\EventDispatcher\EventSubscriberInterface;
    use Symfony\Component\Scheduler\Event\PreRunEvent;

    public function onMessage(PreRunEvent $event): void
    {
        $schedule = $event->getSchedule();
        $context = $event->getMessageContext();
        $message = $event->getMessage();

        // do something with the schedule, context or message

        // and/or cancel the message
        $event->shouldCancel(true);
    }

Execute this command to find out which listeners are registered for this event
and their priorities:

.. code-block:: terminal

    $ php bin/console debug:event-dispatcher "Symfony\Component\Scheduler\Event\PreRunEvent"

PostRunEvent
............

**Event Class**: :class:`Symfony\\Component\\Scheduler\\Event\\PostRunEvent`

``PostRunEvent`` allows you to modify the :class:`Symfony\\Component\\Scheduler\\Schedule`
after a message is consumed::

    use Symfony\Component\EventDispatcher\EventSubscriberInterface;
    use Symfony\Component\Scheduler\Event\PostRunEvent;

    public function onMessage(PostRunEvent $event): void
    {
        $schedule = $event->getSchedule();
        $context = $event->getMessageContext();
        $message = $event->getMessage();
        $result = $event->getResult();

        // do something with the schedule, context, message or result
    }

Execute this command to find out which listeners are registered for this event
and their priorities:

.. code-block:: terminal

    $ php bin/console debug:event-dispatcher "Symfony\Component\Scheduler\Event\PostRunEvent"

FailureEvent
............

**Event Class**: :class:`Symfony\\Component\\Scheduler\\Event\\FailureEvent`

``FailureEvent`` allows you to modify the :class:`Symfony\\Component\\Scheduler\\Schedule`
when consuming a message throws an exception::

    use Symfony\Component\EventDispatcher\EventSubscriberInterface;
    use Symfony\Component\Scheduler\Event\FailureEvent;

    public function onMessage(FailureEvent $event): void
    {
        $schedule = $event->getSchedule();
        $context = $event->getMessageContext();
        $message = $event->getMessage();

        $error = $event->getError();

        // do something with the schedule, context, message or error (logging, ...)

        // and/or ignore the failure event
        $event->shouldIgnore(true);
    }

Execute this command to find out which listeners are registered for this event
and their priorities:

.. code-block:: terminal

    $ php bin/console debug:event-dispatcher "Symfony\Component\Scheduler\Event\FailureEvent"

.. _consuming-messages-running-the-worker:

Consuming Messages
------------------

The Scheduler component offers two ways to consume messages, depending on your
needs: using the ``messenger:consume`` command or creating a worker programmatically.
The first solution is the recommended one when using the Scheduler component in
the context of a full-stack Symfony application; the second one is more suitable
when using the Scheduler component as a standalone component.

Running a Worker
~~~~~~~~~~~~~~~~

After defining and attaching your recurring messages to a schedule, you'll need
a mechanism to generate and consume the messages according to their defined frequencies.
To do that, the Scheduler component uses the ``messenger:consume`` command from
the Messenger component:

.. code-block:: terminal

    $ php bin/console messenger:consume scheduler_nameofyourschedule

    # use -vv if you need details about what's happening
    $ php bin/console messenger:consume scheduler_nameofyourschedule -vv

.. image:: /_images/components/scheduler/generate_consume.png
    :alt: Symfony Scheduler - generate and consume

.. tip::

    Depending on your deployment scenario, you may prefer automating the execution of
    the Messenger worker process using tools like cron, Supervisor, or systemd.
    This ensures workers are running continuously. For more details, refer to the
    `Deploying to Production`_ section of the Messenger component documentation.
    In development, the Symfony CLI can also
    :ref:`run this worker along with the web server <symfony-server_configuring-workers>`.

Creating a Consumer Programmatically
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

An alternative to the previous solution is to create and call a worker that
will consume the messages. The component comes with a ready-to-use worker
named :class:`Symfony\\Component\\Scheduler\\Scheduler` that you can use in your
code::

    use Symfony\Component\Scheduler\Scheduler;

    $schedule = new Schedule()
        ->add(
            RecurringMessage::trigger(
                new ExcludeHolidaysTrigger(
                    CronExpressionTrigger::fromSpec('@daily'),
                ),
                new SendDailySalesReports()
            ),
        );

    $scheduler = new Scheduler(handlers: [
        SendDailySalesReports::class => new SendDailySalesReportsHandler(),
        // add more handlers if you have more message types
    ], schedules: [
        $schedule,
        // the scheduler can take as many schedules as you need
    ]);

    // finally, run the scheduler once it's ready
    $scheduler->run();

.. note::

    The :class:`Symfony\\Component\\Scheduler\\Scheduler` may be used
    when using the Scheduler component as a standalone component. If
    you are using it in the framework context, it is highly recommended to
    use the ``messenger:consume`` command as explained in the previous
    section.

Modifying the Schedule at Runtime
---------------------------------

When a recurring message is added to or removed from the schedule,
the scheduler automatically restarts and recalculates the internal trigger heap.
This enables dynamic control of scheduled tasks at runtime::

    // src/Scheduler/DynamicScheduleProvider.php
    namespace App\Scheduler;

    #[AsSchedule('uptoyou')]
    class DynamicScheduleProvider implements ScheduleProviderInterface
    {
        private ?Schedule $schedule = null;

        public function getSchedule(): Schedule
        {
            return $this->schedule ??= new Schedule()
                ->add(
                    // ...
                )
            ;
        }

        public function clearAndAddMessages(): void
        {
            // clear the current schedule and add new recurring messages
            $this->schedule?->clear();
            $this->schedule?->add(
                RecurringMessage::cron('@hourly', new DoActionMessage()),
                RecurringMessage::cron('@daily', new DoAnotherActionMessage()),
            );
        }
    }

Debugging the Schedule
----------------------

The ``debug:scheduler`` command provides a list of schedules along with their
recurring messages. You can narrow down the list to a specific schedule:

.. code-block:: terminal

    $ php bin/console debug:scheduler

      Scheduler
      =========

      default
      -------

        ------------------- ------------------------- ---------------------- -------------------
        Trigger             Provider                  Next Run On            Next Run In
        ------------------- ------------------------- ---------------------- -------------------
        every 2 days        App\Messenger\Foo(0:17..)  Sun, 03 Dec 2023 ...   1 day, 6 hours
        15 4 */3 * *        App\Messenger\Foo(0:17..)  Mon, 18 Dec 2023 ...   16 days, 4 hours
       -------------------- -------------------------- --------------------- -------------------

    # you can also specify a date to use for the next run date:
    $ php bin/console debug:scheduler --date=2025-10-18

    # you can also specify a date to use for the next run date for a schedule:
    $ php bin/console debug:scheduler name_of_schedule --date=2025-10-18

    # use the --all option to also display the terminated recurring messages
    $ php bin/console debug:scheduler --all

.. versionadded:: 8.2

    The ``Next Run In`` column showing the time remaining until the next run
    was introduced in Symfony 8.2.

.. _scheduler-stateful-schedules:

Efficient Management With Symfony Scheduler
-------------------------------------------

When a worker is restarted or stopped for a period, the Scheduler transport won't be able to generate the messages (because they are created at runtime by the scheduler transport).
This implies that any messages scheduled to be sent during the worker's inactive period are not sent, and the Scheduler will lose track of the last processed message.
After the restart, it will recalculate the messages to be generated from that point onward.

To illustrate, consider a recurring message set to be sent every 3 days.
If a worker is restarted on day 2, the message will be sent 3 days from the restart, on day 5.

The same happens to messages that a worker generated but didn't handle before
stopping (e.g. when it reaches the ``--limit`` or ``--time-limit`` option of the
``messenger:consume`` command): the next worker skips them.

While this behavior may not necessarily pose a problem, there is a possibility that it may not align with what you are seeking.

That's why the scheduler allows you to remember the last execution date of a message
via the ``stateful`` option (and the :doc:`Cache component </cache>`).
This allows the system to retain the state of the schedule, ensuring that when a
worker is restarted, it resumes from where it left off::

    // src/Scheduler/SaleTaskProvider.php
    namespace App\Scheduler;

    #[AsSchedule('uptoyou')]
    class SaleTaskProvider implements ScheduleProviderInterface
    {
        public function getSchedule(): Schedule
        {
            $this->removeOldReports = RecurringMessage::cron('3 8 * * 1', new CleanUpOldSalesReport());

            return $this->schedule ??= new Schedule()
                ->add(
                    // ...
                )
                ->stateful($this->cache)
        }
    }

With the ``stateful`` option, all missed messages will be handled. If you need to
handle a message only once, you can use the ``processOnlyLastMissedRun`` option::

    // src/Scheduler/SaleTaskProvider.php
    namespace App\Scheduler;

    #[AsSchedule('uptoyou')]
    class SaleTaskProvider implements ScheduleProviderInterface
    {
        public function getSchedule(): Schedule
        {
            $this->removeOldReports = RecurringMessage::cron('3 8 * * 1', new CleanUpOldSalesReport());

            return $this->schedule ??= new Schedule()
                ->add(
                    // ...
                )
                ->stateful($this->cache)
                ->processOnlyLastMissedRun(true)
        }
    }

A missed run that starts long after its scheduled time can be worse than no run
at all (e.g. a digest planned for 8:00 that is sent at 3:00 the next night, when
the worker came back). Use the ``maxRunDelay()`` method to skip the runs that are
due for longer than the given delay, instead of starting them::

    // src/Scheduler/SaleTaskProvider.php
    namespace App\Scheduler;

    #[AsSchedule('uptoyou')]
    class SaleTaskProvider implements ScheduleProviderInterface
    {
        public function getSchedule(): Schedule
        {
            $this->removeOldReports = RecurringMessage::cron('3 8 * * 1', new CleanUpOldSalesReport());

            return $this->schedule ??= new Schedule()
                ->add(
                    // ...
                )
                ->stateful($this->cache)
                // the delay can be a relative date string, a number of
                // seconds or a \DateInterval object
                ->maxRunDelay('30 minutes');
        }
    }

The delay applies to all the tasks of the schedule and can be combined with
``processOnlyLastMissedRun()``: the last missed run is then skipped too when it's
due for longer than the delay. A skipped run is not caught up later; the task
runs again at its next scheduled time.

.. note::

    The delay is checked when the scheduler worker generates the message. It
    doesn't cover the time that a :ref:`redispatched message
    <scheduler-redispatch-messages>` waits in its transport afterwards.

.. versionadded:: 8.3

    The ``maxRunDelay()`` method and the ``max_run_delay`` option were
    introduced in Symfony 8.3.

When running multiple workers for the same schedule, add a
:doc:`lock </lock>` to prevent the same task from running more than
once::

    // src/Scheduler/SaleTaskProvider.php
    namespace App\Scheduler;

    #[AsSchedule('uptoyou')]
    class SaleTaskProvider implements ScheduleProviderInterface
    {
        public function getSchedule(): Schedule
        {
            $this->removeOldReports = RecurringMessage::cron('3 8 * * 1', new CleanUpOldSalesReport());

            return $this->schedule ??= new Schedule()
                ->add(
                    // ...
                )
                ->lock($this->lockFactory->createLock('my-lock'));
        }
    }

.. note::

    The lock applies to the whole schedule, not to each task: only one worker
    generates messages at a time and the others wait as backups, replacing it
    if the active one stops. Running more workers gives you high availability,
    not more throughput. To scale the processing of your tasks, dispatch them
    to a Messenger transport as explained below.

.. warning::

    The lock expires after 300 seconds unless you pass a different TTL (in
    seconds) as the second argument of ``createLock()``. This TTL must be
    longer than the time needed to process all the messages that are due at
    the same time. Otherwise, another worker can acquire the expired lock and
    run some of those messages again. To keep that time short, redispatch long
    tasks to a Messenger transport as explained below, so the scheduler worker
    only dispatches them.

Schedules built from the ``#[AsCronTask]`` and ``#[AsPeriodicTask]``
attributes have no provider where you can call these methods. Configure them
with the ``schedules`` option instead, using the schedule name as the key:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/scheduler.yaml
        framework:
            scheduler:
                schedules:
                    default:
                        # stores the state in the "cache.scheduler" pool and,
                        # when the lock is enabled, locks the schedule with
                        # the "lock.factory" service
                        stateful: true

                        # use these options to store the state and lock the
                        # schedule with other services
                        # cache_pool: cache.app
                        # lock_factory: app.lock.factory

                        # runs each missed task only once, instead of
                        # once per missed run
                        process_only_last_missed_run: true

                        # skips the runs that are due for longer than this
                        # delay (a number of seconds or a relative date string)
                        max_run_delay: '30 minutes'

    .. code-block:: php

        // config/packages/scheduler.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'scheduler' => [
                    'schedules' => [
                        'default' => [
                            // stores the state in the "cache.scheduler" pool and,
                            // when the lock is enabled, locks the schedule with
                            // the "lock.factory" service
                            'stateful' => true,

                            // use these options to store the state and lock the
                            // schedule with other services
                            // 'cache_pool' => 'cache.app',
                            // 'lock_factory' => 'app.lock.factory',

                            // runs each missed task only once, instead of
                            // once per missed run
                            'process_only_last_missed_run' => true,

                            // skips the runs that are due for longer than this
                            // delay (a number of seconds or a relative date string)
                            'max_run_delay' => '30 minutes',
                        ],
                    ],
                ],
            ],
        ]);

These options also apply to the schedules created by providers.

.. versionadded:: 8.2

    The ``schedules`` option was introduced in Symfony 8.2.

.. tip::

    The processing time of a message matters. If it takes a long time, all subsequent
    message processing may be delayed. So, it's a good practice to anticipate this
    and plan for frequencies greater than the processing time of a message.

.. _scheduler-redispatch-messages:

To scale the processing of your tasks, don't run them inside the scheduler
worker. Instead, redispatch them to a :doc:`Messenger transport </messenger>` so
regular ``messenger:consume`` workers process them in parallel. When using
attributes, pass the ``transports`` argument::

    #[AsCronTask('0 0 * * *', transports: 'async')]
    class SendDailySalesReports
    {
        // ...
    }

When building the schedule manually, wrap the message in a
:class:`Symfony\\Component\\Messenger\\Message\\RedispatchMessage` and pass the
name of the transport as its second argument::

    // src/Scheduler/SaleTaskProvider.php
    namespace App\Scheduler;

    #[AsSchedule('uptoyou')]
    class SaleTaskProvider implements ScheduleProviderInterface
    {
        public function getSchedule(): Schedule
        {
            return $this->schedule ??= new Schedule()
                ->add(
                    RecurringMessage::every('5 seconds', new RedispatchMessage(new Message(), 'async'))
                );
        }
    }

The transport name is optional: leave it out and the message is redispatched to
the senders configured for its class, in the ``framework.messenger.routing``
option or in its ``#[AsMessage]`` attribute::

    RecurringMessage::every('5 seconds', new RedispatchMessage(new Message()));

.. versionadded:: 8.2

    Redispatching to the senders configured for the message was introduced in
    Symfony 8.2.

When using the ``RedispatchMessage``, Symfony will attach a
:class:`Symfony\\Component\\Scheduler\\Messenger\\ScheduledStamp` to the message,
helping you identify those messages when needed.

The scheduler transport doesn't yield the ``RedispatchMessage`` itself but the
message it wraps, with a
:class:`Symfony\\Component\\Messenger\\Stamp\\RedispatchStamp` that makes the
worker send it to its transports instead of handling it. This means that the
middleware of your bus receives your own message, not a ``RedispatchMessage``.

.. versionadded:: 8.2

    The ``RedispatchStamp`` was introduced in Symfony 8.2.

.. _scheduler-messenger-routing:

Routing Scheduled Messages with Messenger
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``use_messenger_routing`` option was introduced in Symfony 8.2.

By default, the scheduler worker handles scheduled messages itself, even
when their class is routed to a transport in the ``framework.messenger.routing``
option or in its ``#[AsMessage]`` attribute. Instead of wrapping each message
in a ``RedispatchMessage``, enable the ``use_messenger_routing`` option to send
all scheduled messages to the senders configured for their class, like any
other dispatched message:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/scheduler.yaml
        framework:
            scheduler:
                use_messenger_routing: true

    .. code-block:: php

        // config/packages/scheduler.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'scheduler' => [
                    'use_messenger_routing' => true,
                ],
            ],
        ]);

.. deprecated:: 8.2

    Not setting the ``use_messenger_routing`` option was deprecated in Symfony
    8.2 because its default value will change to ``true`` in Symfony 9.0.

Messages whose class has no sender configured are still handled in the
scheduler worker. Messages that you wrap in a ``RedispatchMessage`` with some
transport names are still sent to those transports.

Tasks defined with the ``#[AsCronTask]`` and ``#[AsPeriodicTask]`` attributes
are dispatched as a
:class:`Symfony\\Component\\Scheduler\\Messenger\\ServiceCallMessage` (or as a
:class:`Symfony\\Component\\Console\\Messenger\\RunCommandMessage` for
commands), not as an instance of the class holding the attribute, so the
routing of that class doesn't apply to them. Route ``ServiceCallMessage`` or
``RunCommandMessage`` instead, or use the ``transports`` argument of the
attributes, which takes precedence over the routing. Because the handlers of
these messages :ref:`require a signature <messenger-message-signing>`, send
them to a transport that :ref:`signs all its messages <messenger-transport-signing>`.

A routed message behaves like any other asynchronous message:

* a ``messenger:consume`` worker must consume its transport; otherwise, the
  task never runs;
* :ref:`retries and the failure transport <messenger-retries-failures>` apply
  to it;
* the message and all its properties must be serializable.

The ``PreRunEvent``, ``PostRunEvent`` and ``FailureEvent``
:ref:`scheduler events <scheduler-events>` are dispatched twice: first in the
scheduler worker when the message is sent (``PostRunEvent::getResult()``
returns ``null`` there) and then in the worker that handles the message. In
both cases, ``getMessage()`` returns the scheduled message, not the
``RedispatchMessage`` wrapping it.

In the worker that handles the message, the trigger of the message context is
a :class:`Symfony\\Component\\Scheduler\\Trigger\\SerializedTrigger`. It only
holds the description of the original trigger and can't calculate the next run
date; use the ``nextTriggerAt`` property of the message context instead.

To keep handling a task in the scheduler worker, send it to a transport that
uses the ``sync://`` DSN. When building the schedule manually, wrap the message
in a ``RedispatchMessage`` with the name of that transport. When using
attributes, pass that name in the ``transports`` argument::

    #[AsCronTask('0 0 * * *', transports: 'sync')]
    class SendDailySalesReports
    {
        // ...
    }

.. _`Deploying to Production`: https://symfony.com/doc/current/messenger.html#deploying-to-production
.. _`Memoizing`: https://en.wikipedia.org/wiki/Memoization
.. _`cron command-line utility`: https://en.wikipedia.org/wiki/Cron
.. _`crontab.guru website`: https://crontab.guru/
.. _`relative formats`: https://www.php.net/manual/en/datetime.formats.php#datetime.formats.relative
.. _`Scheduler quick-start screencast`: https://symfonycasts.com/screencast/mailtrap/bonus-symfony-scheduler
