The UID Component
=================

    The UID component provides utilities to work with `unique identifiers`_ (UIDs)
    such as UUIDs and ULIDs.

Installation
------------

.. code-block:: terminal

    $ composer require symfony/uid

.. include:: /components/require_autoload.rst.inc

.. _uuid:

UUIDs
-----

`UUIDs`_ (*universally unique identifiers*) are one of the most popular UIDs in
the software industry. UUIDs are 128-bit numbers usually represented as five
groups of hexadecimal characters: ``xxxxxxxx-xxxx-Mxxx-Nxxx-xxxxxxxxxxxx``
(the ``M`` digit is the UUID version and the ``N`` digit is the UUID variant).

Generating UUIDs
~~~~~~~~~~~~~~~~

Use the named constructors of the ``Uuid`` class or any of the specific classes
to create each type of UUID:

**UUID v1** (time-based)

Generates the UUID using a timestamp and the MAC address of your device
(`read the UUIDv1 spec <https://datatracker.ietf.org/doc/html/draft-ietf-uuidrev-rfc4122bis#name-uuid-version-1>`__).
Both are obtained automatically, so you don't have to pass any constructor argument::

    use Symfony\Component\Uid\Uuid;

    $uuid = Uuid::v1();
    // $uuid is an instance of Symfony\Component\Uid\UuidV1

.. tip::

    It's recommended to use UUIDv7 instead of UUIDv1 because it provides
    better entropy.

**UUID v2** (DCE security)

Similar to UUIDv1 but with a very high likelihood of ID collision
(`read the UUIDv2 spec <https://datatracker.ietf.org/doc/html/draft-ietf-uuidrev-rfc4122bis#name-uuid-version-2>`__).
It's part of the authentication mechanism of DCE (Distributed Computing Environment)
and the UUID includes the POSIX UIDs (user/group ID) of the user who generated it.
This UUID variant is **not implemented** by the Uid component.

**UUID v3** (name-based, MD5)

Generates UUIDs from names that belong to, and are unique within, some given namespace
(`read the UUIDv3 spec <https://datatracker.ietf.org/doc/html/draft-ietf-uuidrev-rfc4122bis#name-uuid-version-3>`__).
This variant is useful to generate deterministic UUIDs from arbitrary strings.
It works by populating the UUID contents with the ``md5`` hash of concatenating
the namespace and the name::

    use Symfony\Component\Uid\Uuid;

    // you can use any of the predefined namespaces...
    $namespace = Uuid::fromString(Uuid::NAMESPACE_OID);
    // ...or use a random namespace:
    // $namespace = Uuid::v4();

    // $name can be any arbitrary string
    $uuid = Uuid::v3($namespace, $name);
    // $uuid is an instance of Symfony\Component\Uid\UuidV3

These are the default namespaces defined by the standard:

* ``Uuid::NAMESPACE_DNS`` if you are generating UUIDs for `DNS entries <https://en.wikipedia.org/wiki/Domain_Name_System>`__
* ``Uuid::NAMESPACE_URL`` if you are generating UUIDs for `URLs <https://en.wikipedia.org/wiki/URL>`__
* ``Uuid::NAMESPACE_OID`` if you are generating UUIDs for `OIDs (object identifiers) <https://en.wikipedia.org/wiki/Object_identifier>`__
* ``Uuid::NAMESPACE_X500`` if you are generating UUIDs for `X500 DNs (distinguished names) <https://en.wikipedia.org/wiki/X.500>`__

**UUID v4** (random)

Generates a random UUID (`read the UUIDv4 spec <https://datatracker.ietf.org/doc/html/draft-ietf-uuidrev-rfc4122bis#name-uuid-version-4>`__).
Because of its randomness, it ensures uniqueness across distributed systems
without the need for a central coordinating entity. It's privacy-friendly
because it doesn't contain any information about where and when it was generated::

    use Symfony\Component\Uid\Uuid;

    $uuid = Uuid::v4();
    // $uuid is an instance of Symfony\Component\Uid\UuidV4

**UUID v5** (name-based, SHA-1)

It's the same as UUIDv3 (explained above) but it uses ``sha1`` instead of
``md5`` to hash the given namespace and name (`read the UUIDv5 spec <https://datatracker.ietf.org/doc/html/draft-ietf-uuidrev-rfc4122bis#name-uuid-version-5>`__).
This makes it more secure and less prone to hash collisions.

.. _uid-uuid-v6:

**UUID v6** (reordered time-based)

It rearranges the time-based fields of the UUIDv1 to make it lexicographically
sortable (like :ref:`ULIDs <ulid>`). It's more efficient for database indexing
(`read the UUIDv6 spec <https://datatracker.ietf.org/doc/html/draft-ietf-uuidrev-rfc4122bis#name-uuid-version-6>`__)::

    use Symfony\Component\Uid\Uuid;

    $uuid = Uuid::v6();
    // $uuid is an instance of Symfony\Component\Uid\UuidV6

.. tip::

    It's recommended to use UUIDv7 instead of UUIDv6 because it provides
    better entropy.

.. _uid-uuid-v7:

**UUID v7** (UNIX timestamp)

Generates time-ordered UUIDs based on a high-resolution Unix Epoch timestamp
source (the number of microseconds since midnight 1 Jan 1970 UTC, leap seconds excluded)
(`read the UUIDv7 spec <https://datatracker.ietf.org/doc/html/draft-ietf-uuidrev-rfc4122bis#name-uuid-version-7>`__).
It's recommended to use this version over UUIDv1 and UUIDv6 because it provides
better entropy (and a stricter chronological order of UUID generation)::

    use Symfony\Component\Uid\Uuid;

    $uuid = Uuid::v7();
    // $uuid is an instance of Symfony\Component\Uid\UuidV7

**UUID v8** (custom)

Provides an RFC-compatible format intended for experimental or vendor-specific use cases
(`read the UUIDv8 spec <https://datatracker.ietf.org/doc/html/draft-ietf-uuidrev-rfc4122bis#name-uuid-version-8>`__).
You must generate the UUID value yourself. The only requirement is to set the
variant and version bits of the UUID correctly. The rest of the UUID content is
implementation-specific, and no particular format should be assumed::

    use Symfony\Component\Uid\Uuid;

    // pass your custom UUID value as the argument
    $uuid = Uuid::v8('d9e7a184-5d5b-11ea-a62a-3499710062d0');
    // $uuid is an instance of Symfony\Component\Uid\UuidV8

If your UUID value is already generated in another format, use any of the
following methods to create a ``Uuid`` object from it::

    // all the following examples would generate the same Uuid object
    $uuid = Uuid::fromString('d9e7a184-5d5b-11ea-a62a-3499710062d0');
    $uuid = Uuid::fromBinary("\xd9\xe7\xa1\x84\x5d\x5b\x11\xea\xa6\x2a\x34\x99\x71\x00\x62\xd0");
    $uuid = Uuid::fromBase32('6SWYGR8QAV27NACAHMK5RG0RPG');
    $uuid = Uuid::fromBase58('TuetYWNHhmuSQ3xPoVLv9M');
    $uuid = Uuid::fromRfc4122('d9e7a184-5d5b-11ea-a62a-3499710062d0');

You can also use the ``UuidFactory`` to generate UUIDs. Inject the factory in
your services and use it as follows::

    namespace App\Service;

    use Symfony\Component\Uid\Factory\UuidFactory;

    class FooService
    {
        public function __construct(
            private UuidFactory $uuidFactory,
        ) {
        }

        public function generate(): void
        {
            $uuid = $this->uuidFactory->create();

            $randomBasedUuid = $this->uuidFactory->randomBased()->create();
            // $namespace can be omitted if a default namespace is configured in the factory (see below)
            $nameBasedUuid = $this->uuidFactory->nameBased($namespace)->create($name);
            // $node can be omitted if a default node is configured in the factory (see below)
            $timestampBased = $this->uuidFactory->timeBased($node)->create();

            // ...
        }
    }

By default, this factory generates the following UUIDs:

* Default and time-based UUIDs: UUIDv7
* Name-based UUIDs: UUIDv5
* Random-based UUIDs: UUIDv4
* Time-based node and UUID namespace: ``null``

You can configure these default values:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/uid.yaml
        framework:
            uid:
                default_uuid_version: 6
                name_based_uuid_version: 3
                name_based_uuid_namespace: 6ba7b810-9dad-11d1-80b4-00c04fd430c8
                time_based_uuid_version: 6
                time_based_uuid_node: 121212121212

    .. code-block:: php

        // config/packages/uid.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'uid' => [
                    'default_uuid_version' => 6,
                    'name_based_uuid_version' => 3,
                    'name_based_uuid_namespace' => '6ba7b810-9dad-11d1-80b4-00c04fd430c8',
                    'time_based_uuid_version' => 6,
                    'time_based_uuid_node' => 121212121212,
                ],
            ],
        ]);

Converting UUIDs
~~~~~~~~~~~~~~~~

Use these methods to transform the UUID object into **different bases**::

    $uuid = Uuid::fromString('d9e7a184-5d5b-11ea-a62a-3499710062d0');

    $uuid->toBinary();  // string(16) "\xd9\xe7\xa1\x84\x5d\x5b\x11\xea\xa6\x2a\x34\x99\x71\x00\x62\xd0"
    $uuid->toBase32();  // string(26) "6SWYGR8QAV27NACAHMK5RG0RPG"
    $uuid->toBase58();  // string(22) "TuetYWNHhmuSQ3xPoVLv9M"
    $uuid->toRfc4122(); // string(36) "d9e7a184-5d5b-11ea-a62a-3499710062d0"
    $uuid->toHex();     // string(34) "0xd9e7a1845d5b11eaa62a3499710062d0"
    $uuid->toString();  // string(36) "d9e7a184-5d5b-11ea-a62a-3499710062d0"

You can also convert some **UUID versions** to others::

    // convert V1 to V6 or V7
    $uuid = Uuid::v1();

    $uuid->toV6(); // returns a Symfony\Component\Uid\UuidV6 instance
    $uuid->toV7(); // returns a Symfony\Component\Uid\UuidV7 instance

    // convert V6 to V7
    $uuid = Uuid::v6();

    $uuid->toV7(); // returns a Symfony\Component\Uid\UuidV7 instance

.. _uid-uuid47-transformer:

**Converting between UUIDv7 and UUIDv4** requires specific techniques.
The :class:`Symfony\\Component\\Uid\\Uuid47Transformer` allows converting
between UUIDv7 and UUIDv4 using `SipHash-2-4`_ timestamp masking.

This is useful when you want to store time ordered UUIDv7 values in the database
while exposing UUIDv4 looking identifiers at API boundaries, hiding timing
information from external consumers::

    use Symfony\Component\Uid\UuidV7;

    // the secret must be at least 16 bytes
    $transformer = new \Symfony\Component\Uid\Uuid47Transformer($secret);

    // encode a UUIDv7 into a UUIDv4-looking UUID
    $v7 = new UuidV7();
    $v4 = $transformer->encode($v7); // returns a UuidV4 instance

    // decode back to the original UUIDv7
    $original = $transformer->decode($v4); // returns a UuidV7 instance
    $original->equals($v7); // true

The transformation is reversible only with the same secret. Decoding with a
different secret produces a different UUIDv7 without throwing an error.

When using FrameworkBundle, the ``Uuid47Transformer`` is registered as a service
automatically. You can type-hint it in any service or controller to get it
injected. By default, it uses the
:ref:`kernel.secret <configuration-framework-secret>` parameter as the key, so
rotating the application secret changes the encoded value of every UUID and the
UUIDv4 values that you already exposed no longer decode to their original
UUIDv7. To avoid this, define a dedicated key with the
:ref:`uuid47_secret <reference-framework-uid-uuid47-secret>` option:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/uid.yaml
        framework:
            uid:
                uuid47_secret: '%env(UUID47_SECRET)%'

    .. code-block:: php

        // config/packages/uid.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        return App::config([
            'framework' => [
                'uid' => [
                    'uuid47_secret' => '%env(UUID47_SECRET)%',
                ],
            ],
        ]);

.. note::

    The ``Uuid47Transformer`` requires the ``sodium`` PHP extension.

.. tip::

    The ``Uuid47Transformer`` implements the same algorithm as the `uuidv47`_
    library, which provides implementations in C, Go, JavaScript, Python, Rust,
    Ruby and other languages. UUIDs encoded by Symfony can be decoded by any
    of these implementations and vice versa, as long as the same secret is used.

.. versionadded:: 8.1

    The ``Uuid47Transformer`` class was introduced in Symfony 8.1.

Working with UUIDs
~~~~~~~~~~~~~~~~~~

UUID objects created with the ``Uuid`` class can use the following methods
(which are equivalent to the ``uuid_*()`` methods of the PHP extension)::

    use Symfony\Component\Uid\NilUuid;
    use Symfony\Component\Uid\Uuid;

    // checking if the UUID is null (note that the class is called
    // NilUuid instead of NullUuid to follow the UUID standard notation)
    $uuid = Uuid::v4();
    $uuid instanceof NilUuid; // false

    // checking the type of UUID
    use Symfony\Component\Uid\UuidV4;
    $uuid = Uuid::v4();
    $uuid instanceof UuidV4; // true

    // getting the UUID datetime (it's only available in certain UUID types)
    $uuid = Uuid::v1();
    $uuid->getDateTime(); // returns a \DateTimeImmutable instance

    // checking if a given value is valid as a UUID
    $isValid = Uuid::isValid($uuid); // true or false

    // comparing UUIDs and checking for equality
    $uuid1 = Uuid::v1();
    $uuid4 = Uuid::v4();
    $uuid1->equals($uuid4); // false

    // this method returns:
    //   * int(0) if $uuid1 and $uuid4 are equal
    //   * int > 0 if $uuid1 is greater than $uuid4
    //   * int < 0 if $uuid1 is less than $uuid4
    $uuid1->compare($uuid4); // e.g. int(4)

If you're working with different UUID formats and want to validate them,
you can use the ``$format`` parameter of the :method:`Symfony\\Component\\Uid\\Uuid::isValid`
method to specify the UUID format you're expecting::

    use Symfony\Component\Uid\Uuid;

    $isValid = Uuid::isValid('90067ce4-f083-47d2-a0f4-c47359de0f97', Uuid::FORMAT_RFC_4122); // accept only RFC 4122 UUIDs
    $isValid = Uuid::isValid('3aJ7CNpDMfXPZrCsn4Cgey', Uuid::FORMAT_BASE_32 | Uuid::FORMAT_BASE_58); // accept multiple formats

The following constants are available:

* ``Uuid::FORMAT_BINARY``
* ``Uuid::FORMAT_BASE_32``
* ``Uuid::FORMAT_BASE_58``
* ``Uuid::FORMAT_RFC_4122``
* ``Uuid::FORMAT_RFC_9562`` (equivalent to ``Uuid::FORMAT_RFC_4122``)

You can also use the ``Uuid::FORMAT_ALL`` constant to accept any UUID format.
By default, only the RFC 4122 format is accepted.

To validate UUIDs submitted by users, use the
:doc:`Uuid constraint </reference/constraints/Uuid>`.

.. tip::

    When creating or parsing an invalid UID (UUID or ULID), the
    :class:`Symfony\\Component\\Uid\\Exception\\InvalidArgumentException`
    includes the invalid value in its ``$invalidValue`` property, which
    can help with debugging::

        use Symfony\Component\Uid\Uuid;

        try {
            Uuid::fromString('not-a-uuid');
        } catch (\Symfony\Component\Uid\Exception\InvalidArgumentException $e) {
            $e->invalidValue; // 'not-a-uuid'
        }

    .. versionadded:: 8.1

        The ``$invalidValue`` property on ``InvalidArgumentException``
        was introduced in Symfony 8.1.

UUIDv6 and UUIDv7 are *time-ordered*: sorting them (as bytes, as strings or in
a database column) gives the same order as sorting them by their timestamp.
That's why the ``UuidV6`` and ``UuidV7`` classes implement
:class:`Symfony\\Component\\Uid\\TimeOrderedUidInterface`, which defines a
``createBoundaries()`` method that returns the lowest and highest UUIDs that
share the given timestamp::

    use Symfony\Component\Uid\UuidV7;

    $time = new \DateTimeImmutable('2022-02-22 19:22:22 UTC');
    [$min, $max] = UuidV7::createBoundaries($time);
    // $min = '017f22e2-79b0-7000-8000-000000000000'
    // $max = '017f22e2-79b0-7fff-bfff-ffffffffffff'

    // if you don't pass a timestamp, the bounds are for the current time
    [$min, $max] = UuidV7::createBoundaries();

The bounds cover the full resolution of the UUID timestamp (one millisecond for
UUIDv7, one clock tick of 100 nanoseconds for UUIDv6), so every UUID generated
during that time sorts between them. This lets you make range queries, e.g.
``WHERE uuid BETWEEN :min AND :max`` in SQL. To select the UUIDs created in a
longer period, combine the lower bound of its start and the upper bound of its end::

    // select all the UUIDs created on April 13, 2026
    $dayStart = new \DateTimeImmutable('2026-04-13 00:00:00 UTC');
    $dayEnd = new \DateTimeImmutable('2026-04-13 23:59:59.999 UTC');

    $min = UuidV7::createBoundaries($dayStart)[0];
    $max = UuidV7::createBoundaries($dayEnd)[1];

.. versionadded:: 8.2

    The ``createBoundaries()`` method and the ``TimeOrderedUidInterface``
    were introduced in Symfony 8.2.

.. _uid-uuid-doctrine:

Storing UUIDs in Databases
~~~~~~~~~~~~~~~~~~~~~~~~~~

If you :doc:`use Doctrine </doctrine>`, consider using the ``uuid`` Doctrine
type, which converts to/from UUID objects automatically::

    // src/Entity/Product.php
    namespace App\Entity;

    use Doctrine\ORM\Mapping as ORM;
    use Symfony\Bridge\Doctrine\Types\UuidType;
    use Symfony\Component\Uid\Uuid;

    #[ORM\Entity(repositoryClass: ProductRepository::class)]
    class Product
    {
        #[ORM\Column(type: UuidType::NAME)]
        private Uuid $someProperty;

        // ...
    }

.. deprecated:: 8.3

    The ``UuidType::getName()`` and ``UuidType::requiresSQLCommentHint()``
    methods were deprecated in Symfony 8.3.

.. note::

    Use the ``UuidType::NAME`` constant instead of ``getName()``. There is
    no replacement for ``requiresSQLCommentHint()``; remove any calls to it
    and any overrides of it from your code.

There's also a Doctrine generator to help auto-generate UUID values for the
entity primary keys::

    namespace App\Entity;

    use Doctrine\ORM\Mapping as ORM;
    use Symfony\Bridge\Doctrine\IdGenerator\UuidGenerator;
    use Symfony\Bridge\Doctrine\Types\UuidType;
    use Symfony\Component\Uid\Uuid;

    class User implements UserInterface
    {
        #[ORM\Id]
        #[ORM\Column(type: UuidType::NAME, unique: true)]
        #[ORM\GeneratedValue(strategy: 'CUSTOM')]
        #[ORM\CustomIdGenerator(class: UuidGenerator::class)]
        private ?Uuid $id;

        public function getId(): ?Uuid
        {
            return $this->id;
        }

        // ...
    }

Using ``UuidGenerator::class`` to generate UUID values creates a new generator
instance and bypasses Symfony's ``doctrine.uuid_generator`` service. This means
the UUID version configured in FrameworkBundle (for example, UUIDv6 or UUIDv7)
is ignored.

Instead, configure the Doctrine entity to use Symfony's generator service::

    #[ORM\Id]
    #[ORM\Column(type: 'uuid', unique: true)]
    #[ORM\GeneratedValue(strategy: 'CUSTOM')]
    #[ORM\CustomIdGenerator('doctrine.uuid_generator')]

.. warning::

    Using UUIDs as primary keys is usually not recommended for performance reasons:
    indexes are slower and take more space (because UUIDs in binary format take
    128 bits instead of 32/64 bits for auto-incremental integers) and the non-sequential
    nature of UUIDs fragments indexes. :ref:`UUID v6 <uid-uuid-v6>` and :ref:`UUID v7 <uid-uuid-v7>`
    are the only variants that solve the fragmentation issue (but the index size issue remains).

When using built-in Doctrine repository methods (e.g. ``findOneBy()``), Doctrine
knows how to convert these UUID types to build the SQL query
(e.g. ``->findOneBy(['user' => $user->getUuid()])``). However, when using DQL
queries or building the query yourself, you'll need to set ``uuid`` as the type
of the UUID parameters::

    // src/Repository/ProductRepository.php

    // ...
    use Doctrine\DBAL\ParameterType;
    use Symfony\Bridge\Doctrine\Types\UuidType;

    class ProductRepository extends ServiceEntityRepository
    {
        // ...

        public function findUserProducts(User $user): array
        {
            $qb = $this->createQueryBuilder('p')
                // ...
                // add UuidType::NAME as the third argument to tell Doctrine that this is a UUID
                ->setParameter('user', $user->getUuid(), UuidType::NAME)

                // alternatively, you can convert it to a value compatible with
                // the type inferred by Doctrine
                ->setParameter('user', $user->getUuid()->toBinary(), ParameterType::BINARY)
            ;

            // ...
        }
    }

Testing UUIDs
~~~~~~~~~~~~~

Many UUID versions include random or time-dependent parts, which makes them
hard to use in tests. The :class:`Symfony\\Component\\Uid\\Factory\\MockUuidFactory`
class allows you to control the UUIDs generated during your tests, making them
predictable and reproducible.

First, make sure that your service generates UUID values using the
:class:`Symfony\\Component\\Uid\\Factory\\UuidFactory`::

    use Symfony\Component\Uid\Factory\UuidFactory;
    use Symfony\Component\Uid\Uuid;

    class UserService
    {
        public function __construct(
            private UuidFactory $uuidFactory
        ){
        }

        public function createUserId(): string
        {
            return $this->uuidFactory->create()->toRfc4122();
        }
    }

Then, in your tests, you can use ``MockUuidFactory`` to define a sequence of the
UUIDs that will be returned each time you generate one::

    use PHPUnit\Framework\TestCase;
    use Symfony\Component\Uid\Factory\MockUuidFactory;
    use Symfony\Component\Uid\UuidV4;

    class UserServiceTest extends TestCase
    {
        public function testCreateUserId(): void
        {
            $factory = new MockUuidFactory([
                UuidV4::fromString('11111111-1111-4111-8111-111111111111'),
                UuidV4::fromString('22222222-2222-4222-8222-222222222222'),
            ]);

            $service = new UserService($factory);

            $this->assertSame('11111111-1111-4111-8111-111111111111', $service->createUserId());
            $this->assertSame('22222222-2222-4222-8222-222222222222', $service->createUserId());
        }
    }

In addition to the ``create()`` method, the ``MockUuidFactory`` also works for
the ``randomBased()``, ``timeBased()``, and ``nameBased()`` methods. You can even
mix different UUID versions in the same sequence.

.. note::

    ``MockUuidFactory`` throws an exception if the sequence is exhausted or the
    available UUID types don't match the requested type.

.. _ulid:

ULIDs
-----

`ULIDs`_ (*Universally Unique Lexicographically Sortable Identifier*) are 128-bit
numbers usually represented as a 26-character string: ``TTTTTTTTTTRRRRRRRRRRRRRRRR``
(where ``T`` represents a timestamp and ``R`` represents the random bits).

ULIDs are an alternative to UUIDs when using those is impractical. They provide
128-bit compatibility with UUID, they are lexicographically sortable and they
are encoded as 26-character strings (vs 36-character UUIDs).

.. note::

    If you generate more than one ULID during the same millisecond in the
    same process, then the random portion is incremented by one bit in order
    to provide monotonicity for sorting. The random portion is not random
    compared to the previous ULID in this case.

Generating ULIDs
~~~~~~~~~~~~~~~~

Instantiate the ``Ulid`` class to generate a random ULID value::

    use Symfony\Component\Uid\Ulid;

    $ulid = new Ulid();  // e.g. 01AN4Z07BY79KA1307SR9X4MV3

If your ULID value is already generated in another format, use any of the
following methods to create a ``Ulid`` object from it::

    // all the following examples would generate the same Ulid object
    $ulid = Ulid::fromString('01E439TP9XJZ9RPFH3T1PYBCR8');
    $ulid = Ulid::fromBinary("\x01\x71\x06\x9d\x59\x3d\x97\xd3\x8b\x3e\x23\xd0\x6d\xe5\xb3\x08");
    $ulid = Ulid::fromBase32('01E439TP9XJZ9RPFH3T1PYBCR8');
    $ulid = Ulid::fromBase58('1BKocMc5BnrVcuq2ti4Eqm');
    $ulid = Ulid::fromRfc4122('0171069d-593d-97d3-8b3e-23d06de5b308');

Like UUIDs, ULIDs have their own factory, ``UlidFactory``, that can be used to generate them::

    namespace App\Service;

    use Symfony\Component\Uid\Factory\UlidFactory;

    class FooService
    {
        public function __construct(
            private UlidFactory $ulidFactory,
        ) {
        }

        public function generate(): void
        {
            $ulid = $this->ulidFactory->create();

            // ...
        }
    }

There's also a special ``NilUlid`` class to represent ULID ``null`` values::

    use Symfony\Component\Uid\NilUlid;

    $ulid = new NilUlid();
    // equivalent to $ulid = new Ulid('00000000000000000000000000');

Converting ULIDs
~~~~~~~~~~~~~~~~

Use these methods to transform the ULID object into different bases::

    $ulid = Ulid::fromString('01E439TP9XJZ9RPFH3T1PYBCR8');

    $ulid->toBinary();  // string(16) "\x01\x71\x06\x9d\x59\x3d\x97\xd3\x8b\x3e\x23\xd0\x6d\xe5\xb3\x08"
    $ulid->toBase32();  // string(26) "01E439TP9XJZ9RPFH3T1PYBCR8"
    $ulid->toBase58();  // string(22) "1BKocMc5BnrVcuq2ti4Eqm"
    $ulid->toRfc4122(); // string(36) "0171069d-593d-97d3-8b3e-23d06de5b308"
    $ulid->toHex();     // string(34) "0x0171069d593d97d38b3e23d06de5b308"

Working with ULIDs
~~~~~~~~~~~~~~~~~~

ULID objects created with the ``Ulid`` class can use the following methods::

    use Symfony\Component\Uid\Ulid;

    $ulid1 = new Ulid();
    $ulid2 = new Ulid();

    // checking if a given value is valid as a ULID
    $isValid = Ulid::isValid($ulidValue); // true or false

    // use the optional format argument to validate ULIDs in a
    // specific representation (default is Base32)
    $isValid = Ulid::isValid($ulidValue, Ulid::FORMAT_BASE_32);
    $isValid = Ulid::isValid($ulidValue, Ulid::FORMAT_BASE_58);
    $isValid = Ulid::isValid($ulidValue, Ulid::FORMAT_RFC_4122);

    // getting the ULID datetime
    $ulid1->getDateTime(); // returns a \DateTimeImmutable instance

    // comparing ULIDs and checking for equality
    $ulid1->equals($ulid2); // false
    // this method returns $ulid1 <=> $ulid2
    $ulid1->compare($ulid2); // e.g. int(-1)

.. versionadded:: 8.1

    Support for validating ULIDs in different formats was introduced in Symfony 8.1.

ULIDs are *time-ordered* too (sorting them gives the same order as sorting them
by their timestamp), so the ``Ulid`` class also implements
:class:`Symfony\\Component\\Uid\\TimeOrderedUidInterface`. Its
``createBoundaries()`` method returns the lowest and highest ULIDs that share
the given timestamp (or the current time, if you don't pass any). Every ULID
generated during that millisecond sorts between the two bounds, so you can use
them in range queries, e.g. ``WHERE ulid BETWEEN :min AND :max`` in SQL::

    use Symfony\Component\Uid\Ulid;

    $time = new \DateTimeImmutable('2026-04-13 09:30:00.123 UTC');
    [$min, $max] = Ulid::createBoundaries($time);
    // $min = '01KP32TAHV0000000000000000'
    // $max = '01KP32TAHVZZZZZZZZZZZZZZZZ'

.. versionadded:: 8.2

    The ``createBoundaries()`` method and the ``TimeOrderedUidInterface``
    were introduced in Symfony 8.2.

.. _uid-ulid-doctrine:

Storing ULIDs in Databases
~~~~~~~~~~~~~~~~~~~~~~~~~~

If you :doc:`use Doctrine </doctrine>`, consider using the ``ulid`` Doctrine
type, which converts to/from ULID objects automatically::

    // src/Entity/Product.php
    namespace App\Entity;

    use Doctrine\ORM\Mapping as ORM;
    use Symfony\Bridge\Doctrine\Types\UlidType;
    use Symfony\Component\Uid\Ulid;

    #[ORM\Entity(repositoryClass: ProductRepository::class)]
    class Product
    {
        #[ORM\Column(type: UlidType::NAME)]
        private Ulid $someProperty;

        // ...
    }

.. deprecated:: 8.3

    The ``UlidType::getName()`` and ``UlidType::requiresSQLCommentHint()``
    methods were deprecated in Symfony 8.3.

.. note::

    Use the ``UlidType::NAME`` constant instead of ``getName()``. There is
    no replacement for ``requiresSQLCommentHint()``; remove any calls to it
    and any overrides of it from your code.

There's also a Doctrine generator to help auto-generate ULID values for the
entity primary keys::

    namespace App\Entity;

    use Doctrine\ORM\Mapping as ORM;
    use Symfony\Bridge\Doctrine\IdGenerator\UlidGenerator;
    use Symfony\Bridge\Doctrine\Types\UlidType;
    use Symfony\Component\Uid\Ulid;

    class Product
    {
        #[ORM\Id]
        #[ORM\Column(type: UlidType::NAME, unique: true)]
        #[ORM\GeneratedValue(strategy: 'CUSTOM')]
        #[ORM\CustomIdGenerator(class: UlidGenerator::class)]
        private ?Ulid $id;

        public function getId(): ?Ulid
        {
            return $this->id;
        }

        // ...
    }

.. warning::

    Using ULIDs as primary keys is usually not recommended for performance reasons.
    Although ULIDs don't suffer from index fragmentation issues (because the values
    are sequential), their indexes are slower and take more space (because ULIDs
    in binary format take 128 bits instead of 32/64 bits for auto-incremental integers).

When using built-in Doctrine repository methods (e.g. ``findOneBy()``), Doctrine
knows how to convert these ULID types to build the SQL query
(e.g. ``->findOneBy(['user' => $user->getUlid()])``). However, when using DQL
queries or building the query yourself, you'll need to set ``ulid`` as the type
of the ULID parameters::

    // src/Repository/ProductRepository.php

    // ...
    use Symfony\Bridge\Doctrine\Types\UlidType;

    class ProductRepository extends ServiceEntityRepository
    {
        // ...

        public function findUserProducts(User $user): array
        {
            $qb = $this->createQueryBuilder('p')
                // ...
                // add UlidType::NAME as the third argument to tell Doctrine that this is a ULID
                ->setParameter('user', $user->getUlid(), UlidType::NAME)

                // alternatively, you can convert it to a value compatible with
                // the type inferred by Doctrine
                ->setParameter('user', $user->getUlid()->toBinary())
            ;

            // ...
        }
    }

Generating and Inspecting UUIDs/ULIDs in the Console
----------------------------------------------------

This component provides several commands to generate and inspect UUIDs/ULIDs in
the console. They are not enabled by default, so you must add the following
configuration in your application before using these commands:

.. configuration-block::

    .. code-block:: yaml

        # config/services.yaml
        services:
            Symfony\Component\Uid\Command\GenerateUlidCommand: ~
            Symfony\Component\Uid\Command\GenerateUuidCommand: ~
            Symfony\Component\Uid\Command\InspectUlidCommand: ~
            Symfony\Component\Uid\Command\InspectUuidCommand: ~

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Symfony\Component\Uid\Command\GenerateUlidCommand;
        use Symfony\Component\Uid\Command\GenerateUuidCommand;
        use Symfony\Component\Uid\Command\InspectUlidCommand;
        use Symfony\Component\Uid\Command\InspectUuidCommand;

        return App::config([
            'services' => [
                // ...
                GenerateUlidCommand::class => null,
                GenerateUuidCommand::class => null,
                InspectUlidCommand::class => null,
                InspectUuidCommand::class => null,
            ],
        ]);

Now you can generate UUIDs/ULIDs as follows (add the ``--help`` option to the
commands to learn about all their options):

.. code-block:: terminal

    # generate 1 random-based UUID
    $ php bin/console uuid:generate --random-based

    # generate 1 time-based UUID with a specific node
    $ php bin/console uuid:generate --time-based=now --node=fb3502dc-137e-4849-8886-ac90d07f64a7

    # generate 2 UUIDs and output them in base58 format
    $ php bin/console uuid:generate --count=2 --format=base58

    # generate 1 ULID with the current time as the timestamp
    $ php bin/console ulid:generate

    # generate 1 ULID with a specific timestamp
    $ php bin/console ulid:generate --time="2021-02-02 14:00:00"

    # generate 2 ULIDs and output them in RFC4122 format
    $ php bin/console ulid:generate --count=2 --format=rfc4122

In addition to generating new UIDs, you can also inspect them with the following
commands to show all the information for a given UID:

.. code-block:: terminal

    $ php bin/console uuid:inspect d0a3a023-f515-4fe0-915c-575e63693998
     ---------------------- --------------------------------------
      Label                  Value
     ---------------------- --------------------------------------
      Version                4
      Canonical (RFC 4122)   d0a3a023-f515-4fe0-915c-575e63693998
      Base 58                SmHvuofV4GCF7QW543rDD9
      Base 32                6GMEG27X8N9ZG92Q2QBSHPJECR
     ---------------------- --------------------------------------

    $ php bin/console ulid:inspect 01F2TTCSYK1PDRH73Z41BN1C4X
     --------------------- --------------------------------------
      Label                 Value
     --------------------- --------------------------------------
      Canonical (Base 32)   01F2TTCSYK1PDRH73Z41BN1C4X
      Base 58               1BYGm16jS4kX3VYCysKKq6
      RFC 4122              0178b5a6-67d3-0d9b-889c-7f205750b09d
     --------------------- --------------------------------------
      Timestamp             2021-04-09 08:01:24.947
     --------------------- --------------------------------------

.. _`unique identifiers`: https://en.wikipedia.org/wiki/UID
.. _`UUIDs`: https://en.wikipedia.org/wiki/Universally_unique_identifier
.. _`ULIDs`: https://github.com/ulid/spec
.. _`SipHash-2-4`: https://en.wikipedia.org/wiki/SipHash
.. _`uuidv47`: https://github.com/stateless-me/uuidv47
