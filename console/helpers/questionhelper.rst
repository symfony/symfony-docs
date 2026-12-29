Question Helper
===============

The :class:`Symfony\\Component\\Console\\Helper\\QuestionHelper` provides
functions to ask the user for more information::

    $helper = new QuestionHelper();

The Question Helper has a single method
:method:`Symfony\\Component\\Console\\Helper\\QuestionHelper::ask` that needs an
:class:`Symfony\\Component\\Console\\Input\\InputInterface` instance as the
first argument, an :class:`Symfony\\Component\\Console\\Output\\OutputInterface`
instance as the second argument and a
:class:`Symfony\\Component\\Console\\Question\\Question` as the last argument.

.. note::

    As an alternative, consider using the
    :ref:`SymfonyStyle <symfony-style-questions>` to ask questions or, in
    invokable commands, the :ref:`#[Ask] attribute <console-interactive-input>`.

Asking the User for Confirmation
--------------------------------

Suppose you want to confirm an action before actually executing it. Add
the following to your command::

    // ...
    use Symfony\Component\Console\Attribute\AsCommand;
    use Symfony\Component\Console\Command\Command;
    use Symfony\Component\Console\Input\InputInterface;
    use Symfony\Component\Console\Output\OutputInterface;
    use Symfony\Component\Console\Question\ConfirmationQuestion;

    #[AsCommand(name: 'app:my-command')]
    class MyCommand
    {
        public function __invoke(InputInterface $input, OutputInterface $output): int
        {
            $helper = new QuestionHelper();
            $question = new ConfirmationQuestion('Continue with this action?', false);

            if (!$helper->ask($input, $output, $question)) {
                return Command::SUCCESS;
            }

            // ... do something here

            return Command::SUCCESS;
        }
    }

In this case, the user will be asked "Continue with this action?". If the user
answers with ``y`` (or any word or expression starting with ``y`` due to the
default answer regex, e.g. ``yeti``), it returns ``true``. Otherwise (e.g.
``n``), it returns ``false``.

The second argument to
:method:`Symfony\\Component\\Console\\Question\\ConfirmationQuestion::__construct`
is the default value to return if the user doesn't enter any valid input. If
the second argument is not provided, ``true`` is assumed.

.. tip::

    You can customize the regex used to check if the answer means "yes" in the
    third argument of the constructor. For instance, to allow anything that
    starts with either ``y`` or ``j``, you would set it to::

        $question = new ConfirmationQuestion(
            'Continue with this action?',
            false,
            '/^(y|j)/i'
        );

    The regex defaults to ``/^y/i``.

When using :ref:`SymfonyStyle <symfony-style-questions>`, the prompt shows the
``yes`` and ``no`` labels. To display them in another language, pass the
affirmative and negative labels as the fourth and fifth arguments::

    use Symfony\Component\Console\Question\ConfirmationQuestion;
    use Symfony\Component\Console\Style\SymfonyStyle;

    // ...
    $io = new SymfonyStyle($input, $output);
    // the third argument is the answer regex (null means using the default one)
    $question = new ConfirmationQuestion('Continuer ?', false, null, 'oui', 'non');
    // displays: Continuer ? (oui/non) [non]
    $confirmed = $io->askQuestion($question);

When you define a custom affirmative label and don't pass a regex, the question
accepts the full label (``oui``), ``y`` and ``yes`` as affirmative answers,
ignoring case. To accept other answers (e.g. ``o``), pass your own regex as the
third argument (e.g. ``/^(o|oui|y|yes)$/i``).

.. versionadded:: 8.3

    The custom labels of ``ConfirmationQuestion`` were introduced in Symfony 8.3.

.. note::

    By default, the question helper uses the error output (``stderr``) as
    its default output. This behavior can be changed by passing an instance of
    :class:`Symfony\\Component\\Console\\Output\\StreamOutput` to the
    :method:`Symfony\\Component\\Console\\Helper\\QuestionHelper::ask`
    method.

Asking the User for Information
-------------------------------

You can also ask a question with more than a simple yes/no answer. For instance,
if you want to know a bundle name, you can add this to your command::

    use Symfony\Component\Console\Question\Question;

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        // ...
        $question = new Question('Please enter the name of the bundle', 'AcmeDemoBundle');

        $bundleName = $helper->ask($input, $output, $question);

        // ... do something with the bundleName

        return Command::SUCCESS;
    }

The user will be asked "Please enter the name of the bundle". They can type
some name which will be returned by the
:method:`Symfony\\Component\\Console\\Helper\\QuestionHelper::ask` method.
If they leave it empty, the default value (``AcmeDemoBundle`` here) is returned.

Let the User Choose from a List of Answers
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you have a predefined set of answers the user can choose from, you
could use a :class:`Symfony\\Component\\Console\\Question\\ChoiceQuestion`
which makes sure that the user can only enter a valid string or the index
of the choice from a predefined list. In the example below, typing ``blue``
or ``1`` is the same choice for the user. A default value is set with ``0``
but ``red`` could be set instead (could be more explicit)::

    use Symfony\Component\Console\Question\ChoiceQuestion;

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        // ...
        $helper = new QuestionHelper();
        $question = new ChoiceQuestion(
            'Please select your favorite color (defaults to red)',
            // choices can also be PHP objects that implement __toString() method
            ['red', 'blue', 'yellow'],
            0
        );
        $question->setErrorMessage('Color %s is invalid.');

        $color = $helper->ask($input, $output, $question);
        $output->writeln('You have just selected: '.$color);

        // ... do something with the color

        return Command::SUCCESS;
    }

The option which should be selected by default is provided with the third
argument of the constructor. The default is ``null``, which means that no
option is the default one.

Choice questions display both the choice value and a numeric index, which starts
from 0 by default. The user can type either the numeric index or the choice value
to make a selection:

.. code-block:: terminal

    Please select your favorite color (defaults to red):
      [0] red
      [1] blue
      [2] yellow
    >

To use custom indices, pass an array with custom keys as the choices. By default,
the question returns the selected value when all the keys are integers and the
selected key when at least one of them is a string. Use the
:method:`Symfony\\Component\\Console\\Question\\ChoiceQuestion::setReturnKeys`
method to always return the keys (``true``) or the values (``false``)::

    $question = new ChoiceQuestion('Select a room:', [
        102 => 'Meeting Room',
        213 => 'Conference Room',
    ]);
    // without this, the question returns 'Meeting Room' or 'Conference Room'
    $question->setReturnKeys(true);

    // typing "213" or "Conference Room" returns the string '213' (keys are returned as strings)
    $roomNumber = $helper->ask($input, $output, $question);

.. versionadded:: 8.3

    The ``setReturnKeys()`` method was introduced in Symfony 8.3.

If the user enters an invalid string, an error message is shown and the user
is asked to provide the answer another time, until they enter a valid string
or reach the maximum number of attempts. The default value for the maximum number
of attempts is ``null``, which means an infinite number of attempts. You can define
your own error message using
:method:`Symfony\\Component\\Console\\Question\\ChoiceQuestion::setErrorMessage`.

Multiple Choices
................

Sometimes, multiple answers can be given. The ``ChoiceQuestion`` provides this
feature using comma-separated values. This is disabled by default. To enable
it, use :method:`Symfony\\Component\\Console\\Question\\ChoiceQuestion::setMultiselect`::

    use Symfony\Component\Console\Question\ChoiceQuestion;

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        // ...
        $helper = new QuestionHelper();
        $question = new ChoiceQuestion(
            'Please select your favorite colors (defaults to red and blue)',
            ['red', 'blue', 'yellow'],
            '0,1'
        );
        $question->setMultiselect(true);

        $colors = $helper->ask($input, $output, $question);
        $output->writeln('You have just selected: ' . implode(', ', $colors));

        return Command::SUCCESS;
    }

Now, when the user enters ``1,2``, the result will be:
``You have just selected: blue, yellow``. The user can also enter strings
(e.g. ``blue,yellow``) and even mix strings and the index of the choices
(e.g. ``blue,2``).

If the user does not enter anything, the result will be:
``You have just selected: red, blue``.

Autocompletion
~~~~~~~~~~~~~~

You can also specify an array of potential answers for a given question. These
will be autocompleted as the user types::

    use Symfony\Component\Console\Question\Question;

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        // ...
        $helper = new QuestionHelper();

        $bundles = ['AcmeDemoBundle', 'AcmeBlogBundle', 'AcmeStoreBundle'];
        $question = new Question('Please enter the name of a bundle', 'FooBundle');
        $question->setAutocompleterValues($bundles);

        $bundleName = $helper->ask($input, $output, $question);

        // ... do something with the bundleName

        return Command::SUCCESS;
    }

In more complex use cases, it may be necessary to generate suggestions on the
fly, for instance if you wish to autocomplete a file path. In that case, you can
provide a callback function to dynamically generate suggestions::

    use Symfony\Component\Console\Question\Question;

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        $helper = new QuestionHelper();

        // This function is called whenever the input changes and new
        // suggestions are needed.
        $callback = function (string $userInput): array {
            // Strip any characters from the last slash to the end of the string
            // to keep only the last directory and generate suggestions for it
            $inputPath = preg_replace('%(/|^)[^/]*$%', '$1', $userInput);
            $inputPath = '' === $inputPath ? '.' : $inputPath;

            // CAUTION - this example code allows unrestricted access to the
            // entire filesystem. In real applications, restrict the directories
            // where files and dirs can be found
            $foundFilesAndDirs = @scandir($inputPath) ?: [];

            return array_map(function (string $dirOrFile) use ($inputPath): string {
                return $inputPath.$dirOrFile;
            }, $foundFilesAndDirs);
        };

        $question = new Question('Please provide the full path of a file to parse');
        $question->setAutocompleterCallback($callback);

        $filePath = $helper->ask($input, $output, $question);

        // ... do something with the filePath

        return Command::SUCCESS;
    }

Do Not Trim the Answer
~~~~~~~~~~~~~~~~~~~~~~

You can also specify if you want to not trim the answer by setting it directly with
:method:`Symfony\\Component\\Console\\Question\\Question::setTrimmable`::

    use Symfony\Component\Console\Question\Question;

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        // ...
        $helper = new QuestionHelper();

        $question = new Question('What is the name of the child?');
        $question->setTrimmable(false);
        // if the user inputs 'elsa ' it will not be trimmed and you will get 'elsa ' as value
        $name = $helper->ask($input, $output, $question);

        // ... do something with the name

        return Command::SUCCESS;
    }

Accept Multiline Answers
~~~~~~~~~~~~~~~~~~~~~~~~

By default, the question helper stops reading user input when it receives a newline
character (i.e., when the user hits ``ENTER`` once). However, you may specify that
the response to a question should allow multiline answers by passing ``true`` to
:method:`Symfony\\Component\\Console\\Question\\Question::setMultiline`::

    use Symfony\Component\Console\Question\Question;

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        // ...
        $helper = new QuestionHelper();

        $question = new Question('How do you solve world peace?');
        $question->setMultiline(true);

        $answer = $helper->ask($input, $output, $question);

        // ... do something with the answer

        return Command::SUCCESS;
    }

Multiline questions stop reading user input after receiving an end-of-transmission
control character (``Ctrl-D`` on Unix systems or ``Ctrl-Z`` on Windows).

Setting a Timeout for User Input
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Sometimes, commands can hang if a user takes too long to respond. For example,
if interactive questions are used inside an open database transaction, a delayed
response could leave the transaction open for too long.

You can prevent this by setting a maximum time limit for input using the
:method:`Symfony\\Component\\Console\\Question\\Question::setTimeout` method.
If the user doesn't respond within the specified timeout, a
:class:`Symfony\\Component\\Console\\Exception\\MissingInputException` will be thrown::

    use Symfony\Component\Console\Exception\MissingInputException;
    use Symfony\Component\Console\Question\Question;

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        // ...
        $helper = new QuestionHelper();

        $question = new Question('Please enter your answer');
        $question->setTimeout(30); // 30 seconds

        try {
            $answer = $helper->ask($input, $output, $question);
            // ... do something with the answer
        } catch (MissingInputException $exception) {
            $output->writeln('No input received within timeout period.');
            // ... handle timeout
        }

        return Command::SUCCESS;
    }

.. note::

    The timeout only applies to interactive input streams. For non-interactive
    streams (such as pipes or files), the timeout is ignored and the question
    behaves normally.

You can also use timeouts with other question types such as
:class:`Symfony\\Component\\Console\\Question\\ConfirmationQuestion` and
:class:`Symfony\\Component\\Console\\Question\\ChoiceQuestion`::

    use Symfony\Component\Console\Question\ConfirmationQuestion;

    // ...
    $question = new ConfirmationQuestion('Do you want to continue?', false);
    $question->setTimeout(10); // 10 seconds

    $continue = $helper->ask($input, $output, $question);

Hiding the User's Response
~~~~~~~~~~~~~~~~~~~~~~~~~~

You can also ask a question and hide the response. This is particularly
convenient for passwords::

    use Symfony\Component\Console\Question\Question;

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        // ...
        $helper = new QuestionHelper();

        $question = new Question('What is the database password?');
        $question->setHidden(true);
        $question->setHiddenFallback(false);

        $password = $helper->ask($input, $output, $question);

        // ... do something with the password

        return Command::SUCCESS;
    }

.. warning::

    When you ask for a hidden response, Symfony will use either a binary, change
    ``stty`` mode or use another trick to hide the response. If none is available,
    it will fall back and allow the response to be visible unless you set this
    behavior to ``false`` using
    :method:`Symfony\\Component\\Console\\Question\\Question::setHiddenFallback`
    like in the example above. In this case, a ``RuntimeException``
    would be thrown.

.. note::

    The ``stty`` command is used to get and set properties of the command line
    (such as getting the number of rows and columns or hiding the input text).
    On Windows systems, this ``stty`` command may generate gibberish output and
    mangle the input text. If that's your case, disable it with this command::

        use Symfony\Component\Console\Helper\QuestionHelper;
        use Symfony\Component\Console\Question\ChoiceQuestion;

        // ...
        public function __invoke(InputInterface $input, OutputInterface $output): int
        {
            // ...
            $helper = new QuestionHelper();
            QuestionHelper::disableStty();

            // ...

            return Command::SUCCESS;
        }

Normalizing the Answer
----------------------

Before validating the answer, you can "normalize" it to fix minor errors or
adjust it as needed. For instance, in a previous example you asked for the bundle
name. In case the user adds whitespace around the name by mistake, you can
trim the name before validating it. To do so, configure a normalizer using the
:method:`Symfony\\Component\\Console\\Question\\Question::setNormalizer`
method::

    use Symfony\Component\Console\Question\Question;

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        // ...
        $helper = new QuestionHelper();

        $question = new Question('Please enter the name of the bundle', 'AcmeDemoBundle');
        $question->setNormalizer(function (string $value): string {
            // $value can be null here
            return $value ? trim($value) : '';
        });

        $bundleName = $helper->ask($input, $output, $question);

        // ... do something with the bundleName

        return Command::SUCCESS;
    }

.. warning::

    The normalizer is called first and the returned value is used as the input
    of the validator. If the answer is invalid, don't throw exceptions in the
    normalizer and let the validator handle those errors.

.. _console-validate-question-answer:

Validating the Answer
---------------------

You can even validate the answer. For instance, in a previous example you asked
for the bundle name. Following the Symfony naming conventions, it should
be suffixed with ``Bundle``. You can validate that by using the
:method:`Symfony\\Component\\Console\\Question\\Question::setValidator`
method::

    use Symfony\Component\Console\Question\Question;

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        // ...
        $helper = new QuestionHelper();

        $question = new Question('Please enter the name of the bundle', 'AcmeDemoBundle');
        $question->setValidator(function (string $answer): string {
            if (!is_string($answer) || 'Bundle' !== substr($answer, -6)) {
                throw new \RuntimeException(
                    'The name of the bundle should be suffixed with \'Bundle\''
                );
            }

            return $answer;
        });
        $question->setMaxAttempts(2);

        $bundleName = $helper->ask($input, $output, $question);

        // ... do something with the bundleName

        return Command::SUCCESS;
    }

The ``$validator`` is a callback which handles the validation. It should
throw an exception if there is something wrong. The exception message is displayed
in the console, so it is a good practice to put some useful information in it. The
callback function should also return the value of the user's input if the validation
was successful.

You can set the max number of times to ask with the
:method:`Symfony\\Component\\Console\\Question\\Question::setMaxAttempts` method.
If you reach this max number it will use the default value. Using ``null`` means
the number of attempts is infinite. The user will be asked as long as they provide an
invalid answer and will only be able to proceed if their input is valid.

.. tip::

    You can even use the :doc:`Validator </validation>` component to
    validate the input by using the :method:`Symfony\\Component\\Validator\\Validation::createCallable`
    method::

        use Symfony\Component\Validator\Constraints as Assert;
        use Symfony\Component\Validator\Validation;

        $question = new Question('Please enter the name of the bundle', 'AcmeDemoBundle');
        $validation = Validation::createCallable(new Assert\Regex(
            pattern: '/^[a-zA-Z]+Bundle$/',
            message: 'The name of the bundle should be suffixed with \'Bundle\'',
        ));
        $question->setValidator($validation);

Using Validator Constraints
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Instead of writing custom validation logic, you can pass
:doc:`Validator constraints </reference/constraints>` directly to the question
using the :method:`Symfony\\Component\\Console\\Question\\Question::setConstraints`
method::

    // ...
    $question = new Question('Please enter your email');
    $question->setConstraints([
        new Assert\NotBlank(),
        new Assert\Email(),
    ]);

    $email = $helper->ask($input, $output, $question);

When the input fails validation, the error messages are displayed in the console
and the user is prompted again (the same behavior as ``setValidator()``). You can
also call ``setMaxAttempts()`` to limit the number of retries.

If both constraints and a custom validator are set on the same question, the
constraints are validated first and the custom validator is only called if all
constraints pass.

.. versionadded:: 8.1

    The :method:`Symfony\\Component\\Console\\Question\\Question::setConstraints`
    method was introduced in Symfony 8.1.

Validating a Hidden Response
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

You can also use a validator with a hidden question::

    use Symfony\Component\Console\Question\Question;

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        // ...
        $helper = new QuestionHelper();

        $question = new Question('Please enter your password');
        $question->setNormalizer(function (?string $value): string {
            return $value ?? '';
        });
        $question->setValidator(function (string $value): string {
            if ('' === trim($value)) {
                throw new \Exception('The password cannot be empty');
            }

            return $value;
        });
        $question->setHidden(true);
        $question->setMaxAttempts(20);

        $password = $helper->ask($input, $output, $question);

        // ... do something with the password

        return Command::SUCCESS;
    }

Asking for a File
-----------------

.. versionadded:: 8.1

    The ``FileQuestion`` class and ``InputFile`` class were introduced in Symfony 8.1.

The ``FileQuestion`` class lets you ask the user for a file. In terminals that
support image protocols (such as Kitty, Ghostty, iTerm2, WezTerm, etc.), users
can paste images directly from their clipboard. In other terminals, the question
falls back to asking for a file path::

    // ...
    public function __invoke(InputInterface $input, OutputInterface $output): int
    {
        $helper = new QuestionHelper();

        $question = new FileQuestion(
            'Provide an image:',
            allowedMimeTypes: ['image/png', 'image/jpeg'],
            maxFileSize: 5 * 1024 * 1024, // 5 MB (the default)
        );

        $file = $helper->ask($input, $output, $question);

        $output->writeln('MIME type: '.$file->getMimeType());
        $output->writeln('Size: '.$file->getHumanReadableSize());
        $output->writeln('Contents length: '.strlen($file->getContents()));

        // move the file to a permanent location (needed for temp files from paste)
        if ($file->isTempFile()) {
            $file->move('/path/to/target/directory', 'uploaded.png');
        }

        return Command::SUCCESS;
    }

The ``InputFile`` class extends ``\SplFileInfo`` and provides these additional
methods:

* ``getMimeType()``: returns the MIME type of the file
* ``getContents()``: returns the file contents as a string
* ``getHumanReadableSize()``: returns a human-readable file size (e.g. ``1.5 MB``)
* ``move()``: moves the file to a new location
* ``isTempFile()``: returns ``true`` if the file was created from pasted data
  (temporary files are cleaned up automatically at shutdown)

Asking for Multiple Files
~~~~~~~~~~~~~~~~~~~~~~~~~

A single ``FileQuestion`` can also collect several files. Pass ``true`` as its
fourth argument (``$multiple``) and the answer becomes an array of ``InputFile``
instances::

    // the second and third arguments allow pasting files and entering paths
    $question = new FileQuestion('Provide images:', true, true, true);

    $files = $helper->ask($input, $output, $question);

    foreach ($files as $file) {
        $output->writeln($file->getFilename().': '.$file->getHumanReadableSize());
    }

Each answer can provide several files at once (e.g. by dragging and dropping
them together or by pasting whitespace-separated paths). The question keeps
asking for more files until the user submits an empty answer, so the returned
array can be empty. Validation constraints are applied to each file, while a
custom validator receives the whole array.

.. versionadded:: 8.2

    The ``multiple`` argument of ``FileQuestion`` was introduced in Symfony 8.2.

Testing a Command that Expects Input
------------------------------------

If you want to write a :ref:`unit test for a command <console-testing-commands>`
which expects some kind of input from the command line, you need to set the
inputs that the command expects::

    use Symfony\Component\Console\Tester\CommandTester;

    // ...
    public function testExecute(): void
    {
        // ...
        $commandTester = new CommandTester($command);

        // Equivalent to a user inputting "Test" and hitting ENTER
        $commandTester->setInputs(['Test']);

        // Equivalent to a user inputting "This", "That" and hitting ENTER
        // This can be used for answering two separate questions for instance
        $commandTester->setInputs(['This', 'That']);

        // For simulating a positive answer to a confirmation question, adding an
        // additional input saying "yes" will work
        $commandTester->setInputs(['yes']);

        // \x04 is the End of Transmission (EOT) control character,
        // required to mark the end of input when the answer contains \n characters
        $commandTester->setInputs([<<<INPUT
            First line
            Second line
            \x04
            INPUT]);

        $commandTester->execute(['command' => $command->getName()]);

        // $this->assertRegExp('/.../', $commandTester->getDisplay());
    }

By calling :method:`Symfony\\Component\\Console\\Tester\\CommandTester::setInputs`,
you imitate what the console would do internally with all user input through the CLI.
This method takes an array as its only argument, with one string for each input
that the command expects, representing what the user would have typed.
This way you can test any user interaction (even complex ones) by passing the appropriate inputs.

.. note::

    The :class:`Symfony\\Component\\Console\\Tester\\CommandTester` automatically
    simulates a user hitting ``ENTER`` after each input, so you don't need to
    pass an additional input.

.. warning::

    On Windows systems, Symfony uses a special binary to implement hidden
    questions. This means that those questions don't use the default ``Input``
    console object and therefore you can't test them on Windows.
