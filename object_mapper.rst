Object Mapper
=============

This component transforms one object into another, simplifying tasks such as
converting DTOs (Data Transfer Objects) into entities or vice versa. It can also
be helpful when decoupling API input/output from internal models, particularly
when working with legacy code or implementing hexagonal architectures.

Installation
------------

Run this command to install the component before using it:

.. code-block:: terminal

    $ composer require symfony/object-mapper

Usage
-----

The object mapper service will be :doc:`autowired </service_container/autowiring>`
automatically in controllers or services when type-hinting for
:class:`Symfony\\Component\\ObjectMapper\\ObjectMapperInterface`::

    // src/Controller/UserController.php
    namespace App\Controller;

    use App\Dto\UserInput;
    use App\Entity\User;
    use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
    use Symfony\Component\HttpFoundation\Response;
    use Symfony\Component\ObjectMapper\ObjectMapperInterface;

    class UserController extends AbstractController
    {
        public function updateUser(UserInput $userInput, ObjectMapperInterface $objectMapper): Response
        {
            $user = new User();
            // Map properties from UserInput to User
            $objectMapper->map($userInput, $user);

            // ... persist $user and return response
            return new Response('User updated!');
        }
    }

The ``UserInput`` DTO usually comes from the request contents, as explained in
:ref:`mapping the request payload <controller-mapping-request-payload>`.

Basic Mapping
-------------

The core functionality is provided by the ``map()`` method. It accepts a
source object and maps its properties to a target. The target can either be
a class name (to create a new instance) or an existing object (to update it).

Mapping to a New Object
~~~~~~~~~~~~~~~~~~~~~~~

Provide the target class name as the second argument::

    use App\Dto\ProductInput;
    use App\Entity\Product;
    use Symfony\Component\ObjectMapper\ObjectMapper;

    $productInput = new ProductInput();
    $productInput->name = 'Wireless Mouse';
    $productInput->sku = 'WM-1024';

    $mapper = new ObjectMapper();
    // creates a new Product instance and maps properties from $productInput
    $product = $mapper->map($productInput, Product::class);

    // $product is now an instance of Product
    // with $product->name = 'Wireless Mouse' and $product->sku = 'WM-1024'

Mapping to an Existing Object
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provide an existing object instance as the second argument to update it::

    use App\Dto\ProductUpdateInput;
    use App\Entity\Product;
    use Symfony\Component\ObjectMapper\ObjectMapper;

    $product = $productRepository->find(1);

    $updateInput = new ProductUpdateInput();
    $updateInput->price = 99.99;

    $mapper = new ObjectMapper();
    // updates the existing $product instance
    $mapper->map($updateInput, $product);

    // $product->price is now 99.99

Mapping from ``stdClass``
~~~~~~~~~~~~~~~~~~~~~~~~~

The source object can also be an instance of ``stdClass``. This can be
useful when working with decoded JSON data or loosely typed input::

    use App\Entity\Product;
    use Symfony\Component\ObjectMapper\ObjectMapper;

    $productData = new \stdClass();
    $productData->name = 'Keyboard';
    $productData->sku = 'KB-001';

    $mapper = new ObjectMapper();
    $product = $mapper->map($productData, Product::class);

    // $product is an instance of Product with properties mapped from $productData

.. _object_mapper-with-attributes:

Configuring Mapping with Attributes
-----------------------------------

ObjectMapper uses PHP attributes to configure how properties are mapped.
The primary attribute is :class:`Symfony\\Component\\ObjectMapper\\Attribute\\Map`.
You can use this attribute in the source class (that should be mapped to a target) or in the target class (that should be mapped from a source).

Defining the Default Target Class
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Apply ``#[Map]`` to the source class to define its default mapping target::

    // src/Dto/ProductInput.php
    namespace App\Dto;

    use App\Entity\Product;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: Product::class)]
    class ProductInput
    {
        public string $name = '';
        public string $sku = '';
    }

    // now you can call map() without the second argument if ProductInput is the source:
    $mapper = new ObjectMapper();
    $product = $mapper->map($productInput); // Maps to Product automatically

.. _object_mapper-reverse-class-map:

Defining the Default Source Class
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Apply ``#[Map]`` to the target class to define its default mapping source::

    // src/Dto/ProductOutput.php
    namespace App\Dto;

    use App\Entity\Product;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(source: Product::class)]
    class ProductOutput
    {
        public string $name = '';
        public string $sku = '';
    }

    // provide a reverse class map array
    $classMap = [
        Product::class => ProductOutput::class,
    ];

    // now you can call map() without the second argument if ProductOutput is the target
    $mapper = new ObjectMapper(
        new ReverseClassObjectMapperMetadataFactory(
            new ReflectionObjectMapperMetadataFactory(),
            $classMap,
        )
    );
    $productOutput = $mapper->map($product); // maps to ProductOutput automatically

.. tip::

    When using ObjectMapper with Symfony framework, you only need to use the
    :class:`Symfony\\Component\\ObjectMapper\\ObjectMapperInterface`.
    Symfony will handle everything for you.

    .. versionadded:: 8.1

        The automatic class-map array when using ObjectMapper with Symfony framework
        was introduced in Symfony 8.1.

Configuring Property Mapping
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

You can apply the ``#[Map]`` attribute to properties to customize their mapping behavior:

* ``target``: Specifies the name of the property in the target object;
* ``source``: Specifies the name of the property in the source object (useful
  when mapping is defined on the target, see below);
* ``if``: Defines a condition for mapping the property;
* ``transform``: Applies a transformation to the value before mapping.

This is how it looks in practice::

    // src/Dto/OrderInput.php
    namespace App\Dto;

    use App\Entity\Order;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: Order::class)]
    class OrderInput
    {
        // map 'customerEmail' from source to 'email' in target
        #[Map(target: 'email')]
        public string $customerEmail = '';

        // do not map this property at all
        #[Map(if: false)]
        public string $internalNotes = '';

        // only map 'discountCode' if it's a non-empty string
        // (uses PHP's strlen() function as a condition)
        #[Map(if: 'strlen')]
        public ?string $discountCode = null;
    }

By default, if a property exists in the source but not in the target, it is
ignored. If a property exists in both and no ``#[Map]`` is defined, the mapper
assumes a direct mapping when names match.

.. _object_mapper-condition-services:

Conditional Mapping with Services
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

For complex conditions, you can use a dedicated service implementing
:class:`Symfony\\Component\\ObjectMapper\\ConditionCallableInterface`::

    // src/ObjectMapper/IsShippableCondition.php
    namespace App\ObjectMapper;

    use App\Dto\OrderInput;
    use App\Entity\Order; // Target type hint
    use Symfony\Component\ObjectMapper\ConditionCallableInterface;

    /**
     * @implements ConditionCallableInterface<OrderInput, Order>
     */
    final class IsShippableCondition implements ConditionCallableInterface
    {
        public function __invoke(mixed $value, object $source, ?object $target): bool
        {
            // example: Only map shipping address if order total is above 50
            return $source->total > 50;
        }
    }

Then, pass the service name (its class name by default) to the ``if`` parameter::

    // src/Dto/OrderInput.php
    namespace App\Dto;

    use App\Entity\Order;
    use App\ObjectMapper\IsShippableCondition;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: Order::class)]
    class OrderInput
    {
        public float $total = 0.0;

        #[Map(if: IsShippableCondition::class)]
        public ?string $shippingAddress = null;
    }

For this to work, ``IsShippableCondition`` must be registered as a service.

.. _object_mapper-conditional-property-target:

Conditional Property Mapping based on Target
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When a source class maps to multiple targets, you may want to include or exclude
certain properties depending on which target is being used. Use the
:class:`Symfony\\Component\\ObjectMapper\\Condition\\TargetClass` condition within
the ``if`` parameter of a property's ``#[Map]`` attribute to achieve this.

This pattern is useful for building multiple representations (e.g., public vs. admin)
from a given source object, and can be used as an alternative to
:ref:`serialization groups <serializer-groups-attribute>`::

    // src/Entity/User.php
    namespace App\Entity;

    use App\Dto\AdminUserProfile;
    use App\Dto\PublicUserProfile;
    use Symfony\Component\ObjectMapper\Attribute\Map;
    use Symfony\Component\ObjectMapper\Condition\TargetClass;

    // this User entity can be mapped to two different DTOs
    // note: conditions are not required here because the target is explicitly
    // specified when calling map() (see usage below)
    #[Map(target: PublicUserProfile::class)]
    #[Map(target: AdminUserProfile::class)]
    class User
    {
        // map 'lastLoginIp' to 'ipAddress' ONLY when the target is AdminUserProfile
        #[Map(target: 'ipAddress', if: new TargetClass(AdminUserProfile::class))]
        public ?string $lastLoginIp = '192.168.1.100';

        // map 'registrationDate' to 'memberSince' for both targets
        #[Map(target: 'memberSince')]
        public \DateTimeImmutable $registrationDate;

        public function __construct() {
            $this->registrationDate = new \DateTimeImmutable();
        }
    }

    // src/Dto/PublicUserProfile.php
    namespace App\Dto;
    class PublicUserProfile
    {
        public \DateTimeImmutable $memberSince;
        // no $ipAddress property here
    }

    // src/Dto/AdminUserProfile.php
    namespace App\Dto;
    class AdminUserProfile
    {
        public \DateTimeImmutable $memberSince;
        public ?string $ipAddress = null; // mapped from lastLoginIp
    }

    // usage:
    $user = new User();
    $mapper = new ObjectMapper();

    // explicitly specify target, so no class-level conditions needed
    $publicProfile = $mapper->map($user, PublicUserProfile::class);
    // no IP address available

    $adminProfile = $mapper->map($user, AdminUserProfile::class);
    // $adminProfile->ipAddress = '192.168.1.100'

When using conditions like ``if: new TargetClass()``, ensure that the source
property exists. If it does not, the PropertyAccess component may throw an
exception. To avoid this, configure Symfony's PropertyAccess component in
``config/packages/framework.yaml``:

.. configuration-block::

    .. code-block:: yaml

        # config/packages/framework.yaml
        framework:
            property_access:
                throw_exception_on_invalid_property_path: false

    .. code-block:: php

        // config/services.php
        namespace Symfony\Component\DependencyInjection\Loader\Configurator;

        use Symfony\Config\FrameworkConfig;

        return function(ContainerConfigurator $container): void {
            $container->extension('framework', [
                'property_access' => [
                    'throw_exception_on_invalid_property_path' => false,
                ],
            ]);
        };

This setting ensures that the mapper skips invalid properties gracefully
instead of throwing an exception.

Conditional Property Mapping based on Source
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.1

    The ``SourceClass`` condition was introduced in Symfony 8.1.

Similar to ``TargetClass``, you can use
:class:`Symfony\\Component\\ObjectMapper\\Condition\\SourceClass` to condition
a property mapping based on the source object's class. This is useful when a
target class can be mapped from multiple source classes::

    // src/Entity/Product.php
    namespace App\Entity;

    use App\Api\ExternalProduct;
    use App\Dto\InternalProduct;
    use Symfony\Component\ObjectMapper\Attribute\Map;
    use Symfony\Component\ObjectMapper\Condition\SourceClass;

    #[Map(source: ExternalProduct::class)]
    #[Map(source: InternalProduct::class)]
    class Product
    {
        // map from 'externalName' only when the source is ExternalProduct
        #[Map(source: 'externalName', if: new SourceClass(ExternalProduct::class))]
        // map from 'name' only when the source is InternalProduct
        #[Map(source: 'name', if: new SourceClass(InternalProduct::class))]
        public string $name = '';
    }

Matching Multiple Classes
~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.1

    Array support for ``TargetClass`` and ``SourceClass`` was introduced in Symfony 8.1.

Both ``TargetClass`` and ``SourceClass`` accept an array of class names, matching
when the object is an instance of any of them. This reduces the number of
``#[Map]`` attributes needed for multi-class mappings::

    use Symfony\Component\ObjectMapper\Attribute\Map;
    use Symfony\Component\ObjectMapper\Condition\SourceClass;

    #[Map(source: B::class)]
    #[Map(source: C::class)]
    class A
    {
        // applies when the source is either B or C
        #[Map(source: 'foo', if: new SourceClass([B::class, C::class]))]
        public string $something = '';
    }

Combining Source and Target Conditions
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.1

    ``ClassRule`` and ``ClassRuleList`` were introduced in Symfony 8.1.

For bidirectional mappings involving multiple source and target classes, use
:class:`Symfony\\Component\\ObjectMapper\\Condition\\ClassRule` to combine both
checks in a single condition, and
:class:`Symfony\\Component\\ObjectMapper\\Condition\\ClassRuleList` to match
when any of its rules matches::

    use Symfony\Component\ObjectMapper\Attribute\Map;
    use Symfony\Component\ObjectMapper\Condition\ClassRule;
    use Symfony\Component\ObjectMapper\Condition\ClassRuleList;
    use Symfony\Component\ObjectMapper\Condition\SourceClass;
    use Symfony\Component\ObjectMapper\Condition\TargetClass;

    #[Map(source: B::class)]
    #[Map(source: C::class)]
    #[Map(target: B::class)]
    #[Map(target: C::class)]
    class A
    {
        // when reading from a source: apply only when source is B
        #[Map(source: 'foo', transform: 'strtolower', if: new ClassRuleList([new SourceClass(B::class)]))]
        // when reading from a source: apply only when source is C
        #[Map(source: 'bar', if: new ClassRuleList([new ClassRule(sources: [C::class])]))]
        public string $somethingSourced = '';

        // when writing to a target: apply only when target is B
        #[Map(target: 'foo', transform: 'strtoupper', if: new ClassRuleList([new TargetClass(B::class)]))]
        // when writing to a target: apply only when target is C
        #[Map(target: 'bar', if: new ClassRuleList([new ClassRule(targets: [C::class])]))]
        public string $somethingTargeted = '';
    }

``ClassRule`` requires at least one of ``sources`` or ``targets``. When both are
provided, the condition matches only if the source **and** the target both match.
``ClassRuleList`` matches when **any** of its rules matches.

Skipping ``null`` Values
~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.1

    The ``IsNotNull`` condition was introduced in Symfony 8.1.

Use the built-in :class:`Symfony\\Component\\ObjectMapper\\Condition\\IsNotNull`
condition to skip a property when its source value is ``null``. This is useful for
partial updates, where only the provided values should overwrite the target::

    // src/Dto/UserInput.php
    namespace App\Dto;

    use App\Entity\User;
    use Symfony\Component\ObjectMapper\Attribute\Map;
    use Symfony\Component\ObjectMapper\Condition\IsNotNull;

    #[Map(target: User::class)]
    class UserInput
    {
        // only map 'name' when its value is not null
        #[Map(if: new IsNotNull())]
        public ?string $name = null;
    }

.. _object_mapper-transforming-values:

Transforming Values
-------------------

Use the ``transform`` option within ``#[Map]`` to change a value before it is
assigned to the target. This can be a callable (e.g., a built-in PHP function,
static method, or anonymous function) or a service implementing
:class:`Symfony\\Component\\ObjectMapper\\TransformCallableInterface`.

Using Callables
~~~~~~~~~~~~~~~

Consider the following static utility method::

    // src/Util/PriceFormatter.php
    namespace App\Util;

    class PriceFormatter
    {
        public static function format(float $value, object $source): string
        {
            return number_format($value, 2, '.', '');
        }
    }

You can use that method to format a property when mapping it::

    // src/Dto/ProductInput.php
    namespace App\Dto;

    use App\Entity\Product;
    use App\Util\PriceFormatter;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: Product::class)]
    class ProductInput
    {
        // use a static method from another class for formatting
        #[Map(target: 'displayPrice', transform: [PriceFormatter::class, 'format'])]
        public float $price = 0.0;

        // can also use built-in PHP functions
        #[Map(transform: 'intval')]
        public string $stockLevel = '100';
    }

.. note::

    A ``#[Map]`` attribute that omits ``source`` describes the mapping to apply
    when its own class is used as the source. To transform a value while mapping
    *into* a class, declare the mapping on the target property and name the source
    property explicitly, as shown in `Transforming Values on the Target Class`_.

.. note::

    ObjectMapper throws a ``NoSuchCallableException`` if the configured ``transform``
    (or ``if``) callable cannot be resolved (for example, due to a typo in a method name).

    .. versionadded:: 8.1

        The ``NoSuchCallableException`` was introduced in Symfony 8.1.

.. _object_mapper-transformer-services:

Using Transformer Services
~~~~~~~~~~~~~~~~~~~~~~~~~~

Similar to conditions, complex transformations can be encapsulated in services
implementing :class:`Symfony\\Component\\ObjectMapper\\TransformCallableInterface`::

    // src/ObjectMapper/FullNameTransformer.php
    namespace App\ObjectMapper;

    use App\Dto\UserInput;
    use App\Entity\User;
    use Symfony\Component\ObjectMapper\TransformCallableInterface;

    /**
     * @implements TransformCallableInterface<UserInput, User>
     */
    final class FullNameTransformer implements TransformCallableInterface
    {
        public function __invoke(mixed $value, object $source, ?object $target): mixed
        {
            return trim($source->firstName . ' ' . $source->lastName);
        }
    }

Then, use this service to format the mapped property::

    // src/Dto/UserInput.php
    namespace App\Dto;

    use App\Entity\User;
    use App\ObjectMapper\FullNameTransformer;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: User::class)]
    class UserInput
    {
        // this property's value will be generated by the transformer
        #[Map(target: 'fullName', transform: FullNameTransformer::class)]
        public string $firstName = '';

        public string $lastName = '';
    }

.. note::

    ObjectMapper throws a ``NoSuchCallableException`` if the referenced service
    does not implement the expected interface (``TransformCallableInterface`` or
    ``ConditionCallableInterface``).

    .. versionadded:: 8.1

        The ``NoSuchCallableException`` was introduced in Symfony 8.1.

Knowing Which Mapping a Transformer Runs For
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    The ``MappingAwareTransformCallableInterface`` was introduced in Symfony 8.2.

Transformers only receive the value, the source and the target, so a transformer
shared by several properties cannot know which one it's transforming. To also
receive the ``#[Map]`` attribute being applied, implement
:class:`Symfony\\Component\\ObjectMapper\\MappingAwareTransformCallableInterface`
instead of ``TransformCallableInterface``::

    // src/ObjectMapper/RoundingTransformer.php
    namespace App\ObjectMapper;

    use App\Dto\ProductInput;
    use App\Entity\Product;
    use Symfony\Component\ObjectMapper\Attribute\Map;
    use Symfony\Component\ObjectMapper\MappingAwareTransformCallableInterface;

    /**
     * @implements MappingAwareTransformCallableInterface<ProductInput, Product>
     */
    final class RoundingTransformer implements MappingAwareTransformCallableInterface
    {
        public function __invoke(mixed $value, object $source, ?object $target, ?Map $mapping = null): mixed
        {
            // $mapping->target is the name of the target property (e.g. 'price')
            $precision = 'weight' === $mapping?->target ? 3 : 2;

            return round($value, $precision);
        }
    }

Then, use this service in as many mappings as needed::

    // src/Dto/ProductInput.php
    namespace App\Dto;

    use App\Entity\Product;
    use App\ObjectMapper\RoundingTransformer;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: Product::class)]
    class ProductInput
    {
        #[Map(transform: RoundingTransformer::class)]
        public float $price = 0.0;

        #[Map(transform: RoundingTransformer::class)]
        public float $weight = 0.0;
    }

.. note::

    ``$mapping->source`` and ``$mapping->target`` always contain the source and
    target property names, even when ``#[Map]`` omits these options or when you
    declare ``#[Map]`` on the target class. ObjectMapper always passes the
    ``$mapping`` argument; it's ``null`` only when you call the transformer
    yourself with three arguments.

Class-Level Transformation
~~~~~~~~~~~~~~~~~~~~~~~~~~

You can define a transformation at the class level using the ``transform``
parameter on the ``#[Map]`` attribute. This callable runs *after* the target
object is created (if the target is a class name, ``newInstanceWithoutConstructor``
is used), but *before* any properties are mapped. It must return a correctly
initialized instance of the target class (replacing the one created by the mapper
if needed)::

    // src/Dto/LegacyUserData.php
    namespace App\Dto;

    use App\Entity\User;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    // use a static factory method on the target User class for instantiation
    #[Map(target: User::class, transform: [User::class, 'createFromLegacy'])]
    class LegacyUserData
    {
        public int $userId = 0;
        public string $name = '';
    }

And the related target object must define the ``createFromLegacy()`` method::

    // src/Entity/User.php
    namespace App\Entity;
    class User
    {
        public string $name = '';
        private int $legacyId = 0;

        // uses a private constructor to avoid direct instantiation
        private function __construct() {}

        public static function createFromLegacy(mixed $value, object $source): self
        {
            // $value is the initially created (empty) User object
            // $source is the LegacyUserData object
            $user = new self();
            $user->legacyId = $source->userId;

            // property mapping will happen *after* this method returns $user
            return $user;
        }
    }

.. _object_mapper-enum-conversion:

Automatic Enum Conversion
~~~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 8.2

    Automatic conversion between backed enums and their scalar values was
    introduced in Symfony 8.2.

When mapping between a :phpclass:`BackedEnum` property and its backing scalar
type (``int`` or ``string``), ObjectMapper converts values automatically in
both directions.

For example::

    // src/Enum/Status.php
    namespace App\Enum;

    enum Status: string
    {
        case Draft = 'draft';
        case Published = 'published';
    }

    // src/Dto/PostInput.php
    namespace App\Dto;

    use App\Entity\Post;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: Post::class)]
    class PostInput
    {
        // a plain string coming, for example, from a JSON payload
        public string $status = 'draft';
    }

    // src/Entity/Post.php
    namespace App\Entity;

    use App\Enum\Status;

    class Post
    {
        // the string is automatically converted to the matching Status case
        public Status $status;
    }

ObjectMapper converts ``'draft'`` to ``Status::Draft`` when mapping to ``Post``,
and converts the enum back to ``'draft'`` when mapping to ``PostInput``. If the
input scalar value does not match any enum case, mapping fails with an exception.

When using the ObjectMapper component standalone, wrap your metadata factory with
:class:`Symfony\\Component\\ObjectMapper\\Metadata\\EnumMappingMetadataFactory`::

    use App\Dto\PostInput;
    use App\Entity\Post;
    use Symfony\Component\ObjectMapper\Metadata\EnumMappingMetadataFactory;
    use Symfony\Component\ObjectMapper\Metadata\ReflectionObjectMapperMetadataFactory;
    use Symfony\Component\ObjectMapper\ObjectMapper;

    $mapper = new ObjectMapper(
        new EnumMappingMetadataFactory(new ReflectionObjectMapperMetadataFactory())
    );

    // scalar to enum
    $post = $mapper->map(new PostInput(), Post::class);
    // $post->status === Status::Draft

    // enum to scalar
    $input = $mapper->map($post, PostInput::class);
    // $input->status === 'draft'

Mapping Collections
-------------------

By default, ObjectMapper does not map arrays or traversable collections. To map
each item in a collection (for example, mapping an array of DTOs to an array of
entities), you **must** explicitly use the ``MapCollection`` transformer:

Example::

    use Symfony\Component\ObjectMapper\Attribute\Map;
    use Symfony\Component\ObjectMapper\Transform\MapCollection;

    class ProductListInput
    {
        #[Map(transform: new MapCollection())]
        /** @var ProductInput[] */
        public array $products;
    }

With this configuration, ObjectMapper maps each item in the ``products`` array
according to the usual mapping rules. Without ``transform: new MapCollection()``,
the array is left unchanged.

Mapping Collections to a Different Target Class
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

By default, each item in a collection is mapped using the ObjectMapper's
standard target resolution rules. For example, the ``#[Map(target: ...)]``
attribute defined on the source class.

You can override this behavior by specifying a ``targetClass`` option on the
``MapCollection`` transform. This maps a collection to a different target class
without adding a ``#[Map]`` attribute to the source class of the collection items.

Set this option when you want to reuse source objects in different contexts or
avoid polluting shared DTOs with mapping metadata::

    use Symfony\Component\ObjectMapper\Attribute\Map;
    use Symfony\Component\ObjectMapper\Transform\MapCollection;

    #[Map(target: OrderTarget::class)]
    class OrderSource
    {
        #[Map(transform: new MapCollection(targetClass: LineItemTarget::class))]
        public array $items = [];
    }

In this example, each element of the ``items`` collection is mapped to
``LineItemTarget``, regardless of any mapping configuration defined on the
source item class.

Without the ``targetClass`` option, the ObjectMapper relies on its default
target resolution strategy for each collection item.

.. versionadded:: 8.1

    The ``targetClass`` option of ``MapCollection`` was introduced in Symfony 8.1.

Mapping Collections to a Doctrine Collection
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``MapCollection`` transform always returns a plain array. When the target
property is a Doctrine ``Collection`` (e.g. a ``OneToMany`` or ``ManyToMany``
association), wrap it in the
:class:`Symfony\\Bridge\\Doctrine\\ObjectMapper\\Transform\\IterableToArrayCollection`
transformer provided by the Doctrine bridge. It maps each item and returns a
Doctrine ``ArrayCollection`` instead of an array::

    use Symfony\Bridge\Doctrine\ObjectMapper\Transform\IterableToArrayCollection;
    use Symfony\Component\ObjectMapper\Attribute\Map;
    use Symfony\Component\ObjectMapper\Transform\MapCollection;

    #[Map(target: Order::class)]
    class OrderInput
    {
        #[Map(transform: new IterableToArrayCollection(new MapCollection(targetClass: LineItem::class)))]
        public iterable $items = [];
    }

.. versionadded:: 8.2

    The ``IterableToArrayCollection`` transformer was introduced in Symfony 8.2.

Mapping Multiple Targets
------------------------

A source class can be configured to map to multiple different target classes.
Apply the ``#[Map]`` attribute multiple times at the class level. When using
multiple targets, you **must** add an ``if`` condition to each ``#[Map]``
attribute to determine which target is appropriate based on the source object's
state or other logic.

.. note::

    Without conditions, the ObjectMapper cannot determine which target to use and
    will throw an "Ambiguous mapping" exception. Conditions are **required** for
    multiple targets, especially when objects with multiple mappings are nested
    inside other objects.

Example::

    // src/Dto/EventInput.php
    namespace App\Dto;

    use App\Entity\OnlineEvent;
    use App\Entity\PhysicalEvent;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: OnlineEvent::class, if: [self::class, 'isOnline'])]
    #[Map(target: PhysicalEvent::class, if: [self::class, 'isPhysical'])]
    class EventInput
    {
        public string $type = 'online'; // e.g., 'online' or 'physical'
        public string $title = '';

        /**
         * In class-level conditions, $value is null.
         */
        public static function isOnline(mixed $value, object $source): bool
        {
            return 'online' === $source->type;
        }

        public static function isPhysical(mixed $value, object $source): bool
        {
            return 'physical' === $source->type;
        }
    }

    // consider that the src/Entity/OnlineEvent.php and PhysicalEvent.php
    // files exist and define the needed classes

    // usage:
    $eventInput = new EventInput();
    $eventInput->type = 'physical';
    $mapper = new ObjectMapper();
    $event = $mapper->map($eventInput); // automatically maps to PhysicalEvent

.. tip::

    If you're explicitly specifying the target when calling ``map()``, you don't
    need conditions. For example: ``$mapper->map($role, RoleResourceV1::class)``
    works even if ``Role`` has multiple ``#[Map]`` attributes without conditions.

Mapping to an Abstract Class or an Interface
--------------------------------------------

The code calling ``map()`` doesn't always know which concrete class to create,
for example when the target classes use Doctrine inheritance. Pass the abstract
parent class (or an interface) as the target, and the ObjectMapper picks the
concrete class from the class-level mappings of the source. If the
``OnlineEvent`` and ``PhysicalEvent`` classes of the previous example extend an
abstract ``Event`` class::

    use App\Dto\EventInput;
    use App\Entity\Event;

    $eventInput = new EventInput();
    $eventInput->type = 'online';

    // the target classes of EventInput that extend Event are OnlineEvent and
    // PhysicalEvent, and only the condition of OnlineEvent passes
    $event = $mapper->map($eventInput, Event::class); // an OnlineEvent instance

The ObjectMapper keeps the targets that are concrete subclasses (or
implementations) of the requested class and whose ``if`` condition passes. If
exactly one remains, it's created. If none or several remain, a
:class:`Symfony\\Component\\ObjectMapper\\Exception\\MappingException` is
thrown, and you have to pass a concrete class to ``map()``.

This also works with the target classes that declare their source with
``#[Map(source: ...)]`` (see :ref:`the reverse class map <object_mapper-reverse-class-map>`).
When the class map has no entry for the class of the source object, the
entry of its closest parent class is used, so ``#[Map(source: ...)]``
attributes also apply to the subclasses of their source::

    // src/Dto/VehicleOutput.php
    namespace App\Dto;

    use App\Entity\Car;
    use App\Entity\ElectricTruck;
    use App\Entity\Truck;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    abstract class VehicleOutput
    {
        public string $name = '';
    }

    #[Map(source: Car::class)]
    class CarOutput extends VehicleOutput
    {
    }

    #[Map(source: Truck::class)]
    class TruckOutput extends VehicleOutput
    {
    }

    // ElectricTruck extends Truck, so it's mapped to TruckOutput
    $output = $mapper->map(new ElectricTruck(), VehicleOutput::class);

Only the closest parent class with an entry in the class map is used: if the
``if`` conditions of its targets don't pass, farther parent classes aren't
tried.

.. versionadded:: 8.3

    Mapping to an abstract class or an interface, and applying
    ``#[Map(source: ...)]`` to the subclasses of the source class, were
    introduced in Symfony 8.3.

Mapping Based on Target Properties (Source Mapping)
---------------------------------------------------

Sometimes, it's more convenient to define how a target object should retrieve
its values from a source, especially when working with external data formats.
This is done using the ``source`` parameter in the ``#[Map]`` attribute on the
target class's properties.

Note that when both the ``source`` and the ``target`` classes define a ``#[Map]``
attribute for the same property, the one declared on the ``source`` takes
precedence.

Consider the following class that stores the data obtained from an external API
that uses snake_case property names::

    // src/Api/Payload.php
    namespace App\Api;

    class Payload
    {
        public string $product_name = '';
        public float $price_amount = 0.0;
    }

In your application, classes use camelCase for property names, so you can map
them as follows::

    // src/Entity/Product.php
    namespace App\Entity;

    use App\Api\Payload;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    // define that Product can be mapped from Payload
    #[Map(source: Payload::class)]
    class Product
    {
        // define where 'name' should get its value from in the Payload source
        #[Map(source: 'product_name')]
        public string $name = '';

        // define where 'price' should get its value from
        #[Map(source: 'price_amount')]
        public float $price = 0.0;
    }

Using it in practice::

    $payload = new Payload();
    $payload->product_name = 'Super Widget';
    $payload->price_amount = 123.45;

    $mapper = new ObjectMapper();
    // map from the payload to the Product class
    $product = $mapper->map($payload, Product::class);

    // $product->name = 'Super Widget'
    // $product->price = 123.45

When using source-based mapping, the ``ObjectMapper`` will automatically use the
target's ``#[Map(source: ...)]`` attributes for the properties that the source
class does not map itself.

Transforming Values on the Target Class
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``transform`` option also works in source-based mapping, allowing you to
transform values directly on the target class. This is useful when the source
has no dedicated class (e.g. data decoded from JSON or CSV) or when you want
to keep the transformation logic close to the target.

Consider a JSON payload where prices contain a currency symbol that must be
stripped before assignment::

    // src/Api/RawProduct.php
    namespace App\Api;

    class RawProduct
    {
        public string $name = '';
        public string $price = '';
    }

You can define the mapping and transformation on the target::

    // src/Entity/Product.php
    namespace App\Entity;

    use App\Api\RawProduct;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(source: RawProduct::class)]
    class Product
    {
        public string $name = '';

        #[Map(source: 'price', transform: [self::class, 'cleanPrice'])]
        public int $price = 0;

        public static function cleanPrice(string $value): int
        {
            return (int) preg_replace('/[^0-9]/', '', $value);
        }
    }

Using it in practice::

    $raw = new RawProduct();
    $raw->name = 'Widget';
    $raw->price = '$200';

    $mapper = new ObjectMapper();
    $product = $mapper->map($raw, Product::class);

    // $product->name = 'Widget'
    // $product->price = 200

.. tip::

    All the transformation options described in the
    :ref:`Transforming Values <object_mapper-transforming-values>` section
    (callables, services implementing ``TransformCallableInterface``, and
    class-level transforms) are equally supported in source-based mapping.

Mapping Nested Objects to the Same Target
-----------------------------------------

.. versionadded:: 8.1

    The ability to merge nested properties when mapping to the same target class
    was introduced in Symfony 8.1.

When a property of the source object contains another object that maps to the
same target class as the parent, the properties of that nested object are
merged into the current target instance. This is useful for flattening nested
DTO structures into a single resource.

Consider the following example where ``UserInput`` contains a ``UserAddressInput``,
and both map to ``User``::

    // src/Dto/UserInput.php
    namespace App\Dto;

    use App\Entity\User;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: User::class)]
    class UserInput
    {
        public string $name = '';
        public UserAddressInput $address;
    }

    // src/Dto/UserAddressInput.php
    namespace App\Dto;

    use App\Entity\User;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: User::class)]
    class UserAddressInput
    {
        #[Map(target: 'streetAddress')]
        public string $street = '';

        #[Map(target: 'city')]
        public string $city = '';
    }

    // src/Entity/User.php
    namespace App\Entity;

    class User
    {
        public string $name = '';
        public string $streetAddress = '';
        public string $city = '';
    }

When mapping ``UserInput``, the mapper will automatically process the ``$address``
property and map its fields (``street``, ``city``) onto the same ``User`` instance
created for the parent::

    $addressInput = new UserAddressInput();
    $addressInput->street = '123 Main St';
    $addressInput->city = 'Springfield';

    $userInput = new UserInput();
    $userInput->name = 'John Doe';
    $userInput->address = $addressInput;

    $mapper = new ObjectMapper();
    $user = $mapper->map($userInput, User::class);

    // $user->name === 'John Doe'
    // $user->streetAddress === '123 Main St' (mapped from the nested UserAddressInput)
    // $user->city === 'Springfield'

Merging Several Sources into the Same Property
----------------------------------------------

.. versionadded:: 8.2

    Merging the objects mapped to the same property was introduced in Symfony 8.2.

Sometimes the data of a single target object is split across several source
objects (e.g. a sign-up form where identity and contact details come in
separate DTOs). In those cases, add several ``#[Map(source: ...)]`` attributes
to the target property. When those source properties hold objects that map to
the same class, the mapper maps all of them into the object it created for the
first one, so the target property ends up with the data of all of them::

    // src/Dto/IdentityInput.php
    namespace App\Dto;

    use App\Entity\Profile;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: Profile::class)]
    class IdentityInput
    {
        public string $name = '';
    }

    // src/Dto/ContactInput.php
    namespace App\Dto;

    use App\Entity\Profile;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: Profile::class)]
    class ContactInput
    {
        public string $email = '';
    }

    // src/Dto/SignUpInput.php
    namespace App\Dto;

    class SignUpInput
    {
        public IdentityInput $identity;
        public ContactInput $contact;
    }

    // src/Entity/Account.php
    namespace App\Entity;

    use Symfony\Component\ObjectMapper\Attribute\Map;

    class Account
    {
        #[Map(source: 'identity')]
        #[Map(source: 'contact')]
        public Profile $profile;
    }

    // src/Entity/Profile.php
    namespace App\Entity;

    class Profile
    {
        public string $name = '';
        public string $email = '';
    }

Each source object only writes the properties it maps, so it doesn't overwrite
the values set by the previous ones::

    $signUpInput = new SignUpInput();
    $signUpInput->identity = new IdentityInput();
    $signUpInput->identity->name = 'Jane';
    $signUpInput->contact = new ContactInput();
    $signUpInput->contact->email = 'jane@example.com';

    $mapper = new ObjectMapper();
    $account = $mapper->map($signUpInput, Account::class);

    // $account->profile->name === 'Jane' (mapped from IdentityInput)
    // $account->profile->email === 'jane@example.com' (mapped from ContactInput)

Nested objects are merged in the same way. If the ``if`` condition of a
``#[Map]`` attribute skips a source, the target object stays as it was.

In the following cases, the mapper doesn't merge the values and the last one
replaces the previous ones:

* the values aren't objects (e.g. strings or arrays);
* the mapper doesn't create the object, e.g. when it copies the object as is
  from the source or when a ``transform`` callable returns it as the final value
  (the mapper doesn't write into that object when mapping the next sources);
* the class of the object has readonly properties, which can't be changed after
  creating the object.

.. _object_mapper-nested-property-type:

Mapping Nested Objects Based on the Property Type
-------------------------------------------------

.. versionadded:: 8.2

    Inferring the target of a nested object from the type of the property it's
    written into was introduced in Symfony 8.2.

When mapping entities to DTOs, the entity classes usually don't declare any
``#[Map]`` attribute; only the DTOs declare their source with
``#[Map(source: ...)]``. If a nested object has no mapping, ObjectMapper copies
it unchanged, which fails with a ``TypeError`` when the destination property has
another type. That's why, in this case, ObjectMapper checks the class used as
the type of the destination property and, if it declares a
``#[Map(source: ...)]`` attribute matching the nested object, maps the object to
that class::

    // src/Entity/Order.php
    namespace App\Entity;

    class Order
    {
        public string $reference = '';
        public Customer $customer;
    }

    // src/Dto/OrderResource.php
    namespace App\Dto;

    use App\Entity\Order;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(source: Order::class)]
    class OrderResource
    {
        public string $reference = '';
        public ?CustomerResource $customer = null;
    }

    // src/Dto/CustomerResource.php
    namespace App\Dto;

    use App\Entity\Customer;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(source: Customer::class)]
    class CustomerResource
    {
        public string $name = '';
    }

Neither ``Order`` nor ``Customer`` declares a mapping, but the ``$customer``
property is typed with ``CustomerResource``, so ObjectMapper builds it from the
``Customer`` object::

    $mapper = new ObjectMapper();
    $orderResource = $mapper->map($order, OrderResource::class);

    // $orderResource->customer is a CustomerResource instance built from
    // $order->customer, even if the Customer class declares no #[Map]

ObjectMapper only infers the mapping when all these conditions are met:

* The nested object has no other mapping (from a ``#[Map]`` attribute, a reverse
  class map, the :ref:`automatic enum conversion <object_mapper-enum-conversion>`
  or any other metadata factory);
* The mapper can write the destination property (it's public, a constructor
  parameter or the property accessor can write it);
* The property is typed with a single class or interface (nullable or not). Union
  types, intersection types and untyped properties are ignored;
* The nested object isn't already an instance of that type (e.g. a ``?Animal``
  property still receives a ``Dog`` object unchanged);
* That type declares a ``#[Map(source: ...)]`` attribute whose source is the
  class of the nested object, one of its parent classes or one of its interfaces.

If the property type is an abstract class or an interface, ObjectMapper can't
instantiate it. Type the property with a concrete class or define the
``transform`` option in the ``#[Map]`` attribute to return the instance.

In Symfony applications, this inference is enabled by default. When using the
component standalone, ``new ObjectMapper()`` enables it too, but passing your
own metadata factory disables it, because that factory becomes the only source
of mappings. This also happens when you pass the metadata factory only to be
able to pass a property accessor as the second argument. To keep the inference,
wrap your factory with
:class:`Symfony\\Component\\ObjectMapper\\Metadata\\PropertyTypeMappingMetadataFactory`::

    use Symfony\Component\ObjectMapper\Metadata\PropertyTypeMappingMetadataFactory;
    use Symfony\Component\ObjectMapper\Metadata\ReflectionObjectMapperMetadataFactory;
    use Symfony\Component\ObjectMapper\ObjectMapper;

    // this mapper doesn't infer mappings from property types
    $mapper = new ObjectMapper(
        new ReflectionObjectMapperMetadataFactory(),
        $propertyAccessor,
    );

    // this mapper does
    $mapper = new ObjectMapper(
        new PropertyTypeMappingMetadataFactory(
            new ReflectionObjectMapperMetadataFactory(),
        ),
        $propertyAccessor,
    );

Handling Recursion
------------------

The ObjectMapper automatically detects and handles recursive relationships between
objects (e.g., a ``User`` has a ``manager`` which is another ``User``, who might
manage the first user). When it encounters previously mapped objects in the graph,
it reuses the corresponding target instances to prevent infinite loops::

    // src/Entity/User.php
    namespace App\Entity;

    use App\Dto\UserDto;
    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(target: UserDto::class)]
    class User
    {
        public string $name = '';
        public ?User $manager = null;
    }

The target DTO object defines the ``User`` class as its source and the
ObjectMapper component detects the cyclic reference::

    // src/Dto/UserDto.php
    namespace App\Dto;

    use Symfony\Component\ObjectMapper\Attribute\Map;

    #[Map(source: \App\Entity\User::class)] // can also define mapping here
    class UserDto
    {
        public string $name = '';
        public ?UserDto $manager = null;
    }

Using it in practice::

    $manager = new User();
    $manager->name = 'Alice';
    $employee = new User();
    $employee->name = 'Bob';
    $employee->manager = $manager;
    // manager's manager is the employee:
    $manager->manager = $employee;

    $mapper = new ObjectMapper();
    $employeeDto = $mapper->map($employee, UserDto::class);

    // recursion is handled correctly:
    // $employeeDto->name === 'Bob'
    // $employeeDto->manager->name === 'Alice'
    // $employeeDto->manager->manager === $employeeDto

Decorating the ObjectMapper
---------------------------

The ``object_mapper`` service can be
:doc:`decorated </service_container/decoration>` to add custom logic or manage
state around the mapping process.

You can use the :class:`Symfony\\Component\\ObjectMapper\\ObjectMapperAwareInterface`
to enable the decorated service to access the outermost decorator. If the
decorated service implements this interface, the decorator can pass itself to
it. This allows underlying services, like the ``ObjectMapper``, to call the
decorator's ``map()`` method during recursive mapping, ensuring that the
decorator's state is used consistently throughout the process.

Here's an example of a decorator that preserves object identity across calls.
It uses the ``AsDecorator`` attribute to automatically configure itself as a
decorator of the ``object_mapper`` service::

    // src/ObjectMapper/StatefulObjectMapper.php
    namespace App\ObjectMapper;

    use Symfony\Component\DependencyInjection\Attribute\AsDecorator;
    use Symfony\Component\ObjectMapper\ObjectMapperAwareInterface;
    use Symfony\Component\ObjectMapper\ObjectMapperInterface;

    #[AsDecorator(decorates: ObjectMapperInterface::class)]
    final class StatefulObjectMapper implements ObjectMapperInterface
    {
        public function __construct(private ObjectMapperInterface $decorated)
        {
            // pass this decorator to the decorated service if it's aware
            if ($this->decorated instanceof ObjectMapperAwareInterface) {
                $this->decorated = $this->decorated->withObjectMapper($this);
            }
        }

        public function map(object $source, object|string|null $target = null): object
        {
            return $this->decorated->map($source, $target);
        }
    }

.. _objectmapper-custom-mapping-logic:

Custom Mapping Logic
--------------------

For very complex mapping scenarios or if you prefer separating mapping rules from
your DTOs/Entities, you can implement a custom mapping strategy using the
:class:`Symfony\\Component\\ObjectMapper\\Metadata\\ObjectMapperMetadataFactoryInterface`.
This allows defining mapping rules within dedicated mapper services, similar
to the approach used by libraries like MapStruct in the Java ecosystem.

.. note::

    Symfony's built-in ``#[Map]`` attribute only supports ``TARGET_CLASS`` and
    ``TARGET_PROPERTY`` targets. If you want to use ``#[Map]`` on methods (as in
    the MapStruct-like example below), create a custom attribute that extends
    Symfony's ``Map`` attribute and adds ``TARGET_METHOD`` support::

        // src/ObjectMapper/Attribute/Map.php
        namespace App\ObjectMapper\Attribute;

        use Symfony\Component\ObjectMapper\Attribute\Map as BaseMap;

        #[\Attribute(\Attribute::TARGET_CLASS | \Attribute::TARGET_PROPERTY | \Attribute::TARGET_METHOD | \Attribute::IS_REPEATABLE)]
        class Map extends BaseMap
        {
        }

    Then, use this custom ``App\ObjectMapper\Attribute\Map`` attribute instead of
    Symfony's built-in one in your mapper classes.

First, create your custom metadata factory. The following example reads mapping
rules defined via ``#[Map]`` attributes on a dedicated mapper service class,
specifically on its ``map`` method for property mappings and on the class itself
for the source-to-target relationship::

    namespace App\ObjectMapper\Metadata;

    use Symfony\Component\ObjectMapper\Attribute\Map;
    use Symfony\Component\ObjectMapper\Metadata\Mapping;
    use Symfony\Component\ObjectMapper\Metadata\ObjectMapperMetadataFactoryInterface;
    use Symfony\Component\ObjectMapper\ObjectMapperInterface;

    /**
     * A Metadata factory that implements basics similar to MapStruct.
     * Reads mapping configuration from attributes on a dedicated mapper service.
     */
    final class MapStructMapperMetadataFactory implements ObjectMapperMetadataFactoryInterface
    {
        /**
         * @param class-string<ObjectMapperInterface> $mapperClass The FQCN of the mapper service class
         */
        public function __construct(private readonly string $mapperClass)
        {
            if (!is_a($this->mapperClass, ObjectMapperInterface::class, true)) {
                throw new \RuntimeException(sprintf('Mapper class "%s" must implement "%s".', $this->mapperClass, ObjectMapperInterface::class));
            }
        }

        public function create(object $object, ?string $property = null, array $context = []): array
        {
            try {
                $refl = new \ReflectionClass($this->mapperClass);
            } catch (\ReflectionException $e) {
                throw new \RuntimeException("Failed to reflect mapper class: " . $e->getMessage(), 0, $e);
            }

            $mapConfigs = [];
            $sourceIdentifier = $property ?? $object::class;

            // read attributes from the map method (for property mapping) or the class (for class mapping)
            $attributesSource = $property ? $refl->getMethod('map') : $refl;
            foreach ($attributesSource->getAttributes(Map::class, \ReflectionAttribute::IS_INSTANCEOF) as $attribute) {
                $map = $attribute->newInstance();

                // check if the attribute's source matches the current property or source class
                if ($map->source === $sourceIdentifier) {
                    $mapConfigs[] = new Mapping($map->target, $map->source, $map->if, $map->transform);
                }
            }

            // if it's a property lookup and no specific mapping was found, map to the same property
            if ($property && empty($mapConfigs)) {
                $mapConfigs[] = new Mapping(target: $property, source: $property);
            }

            return $mapConfigs;
        }
    }

Next, define your mapper service class. This class implements ``ObjectMapperInterface``
but typically delegates the actual mapping back to a standard ``ObjectMapper``
instance configured with the custom metadata factory. Mapping rules are defined
using your custom ``#[Map]`` attribute (not Symfony's built-in one) on this class
and its ``map`` method::

    namespace App\ObjectMapper;

    use App\Dto\LegacyUser;
    use App\Dto\UserDto;
    use App\ObjectMapper\Attribute\Map;
    use App\ObjectMapper\Metadata\MapStructMapperMetadataFactory;
    use Symfony\Component\ObjectMapper\ObjectMapper;
    use Symfony\Component\ObjectMapper\ObjectMapperInterface;

    // define the source-to-target mapping at the class level
    #[Map(source: LegacyUser::class, target: UserDto::class)]
    class LegacyUserMapper implements ObjectMapperInterface
    {
        private readonly ObjectMapperInterface $objectMapper;

        // inject the standard ObjectMapper or necessary dependencies
        public function __construct(?ObjectMapperInterface $objectMapper = null)
        {
            // create an ObjectMapper instance configured with *this* mapper's rules
            $metadataFactory = new MapStructMapperMetadataFactory(self::class);
            $this->objectMapper = $objectMapper ?? new ObjectMapper($metadataFactory);
        }

        // define property-specific mapping rules on the map method
        #[Map(source: 'fullName', target: 'name')] // Map LegacyUser::fullName to UserDto::name
        #[Map(source: 'creationTimestamp', target: 'registeredAt', transform: [\DateTimeImmutable::class, 'createFromFormat'])]
        #[Map(source: 'status', if: false)] // Ignore the 'status' property from LegacyUser
        public function map(object $source, object|string|null $target = null): object
        {
            // delegate the actual mapping to the configured ObjectMapper
            return $this->objectMapper->map($source, $target);
        }
    }

Finally, use your custom mapper service::

    use App\Dto\LegacyUser;
    use App\ObjectMapper\LegacyUserMapper;

    $legacyUser = new LegacyUser();
    $legacyUser->fullName = 'Jane Doe';
    $legacyUser->status = 'active'; // this will be ignored

    // instantiate your custom mapper service
    $mapperService = new LegacyUserMapper();

    // use the map method of your service
    $userDto = $mapperService->map($legacyUser); // Target (UserDto) is inferred from #[Map] on LegacyUserMapper

This approach keeps mapping logic centralized within dedicated services, which can
be beneficial for complex applications or when following specific architectural patterns.

When ObjectMapper asks the metadata factory for the mapping of a nested object,
the ``$context`` argument of ``create()`` contains the ``target`` and
``target_property`` keys: the class and the property where the object will be
written. These keys are only defined when the mapper can write that property.
Custom factories can use them to resolve a mapping from the destination, as the
:ref:`property type inference <object_mapper-nested-property-type>` does.

.. versionadded:: 8.2

    The ``target`` and ``target_property`` context keys were introduced in
    Symfony 8.2.

Caching the Mapping Metadata
----------------------------

.. versionadded:: 8.2

    The caching of the mapping metadata was introduced in Symfony 8.2.

Part of the work done by ``map()`` depends only on the source and target
classes: which properties to visit, which ``#[Map]`` attributes apply, the
resolved property names and how each property is read and written. The object
mapper computes this once per pair of classes and reuses it in later calls, so
mapping many objects of the same classes (e.g. in a long-running worker) is
faster.

When debug mode is disabled (as in the ``prod`` environment), this metadata is
also persisted. The ``cache:warmup`` command computes it for every pair of
classes declared with a class-level ``#[Map]`` attribute and dumps it into the
``object_mapper.php`` file of the build directory, so the first ``map()`` call
of each pair no longer reads the attributes. The metadata of the other pairs is
stored in the ``cache.object_mapper`` pool (a child of the :ref:`cache.system
<reference-cache-system>` pool) the first time they're mapped.

Some pairs are skipped during warmup and resolved at runtime instead: those
involving classes that can't be instantiated (abstract classes, interfaces,
etc.) and those whose metadata can't be exported to a PHP file (e.g. when a
:ref:`custom metadata factory <objectmapper-custom-mapping-logic>` returns
closures in the ``transform`` or ``if`` options). Prefer :ref:`condition
services <object_mapper-condition-services>` and :ref:`transformer services
<object_mapper-transformer-services>` over closures so the metadata of those
pairs can be warmed up.

In debug mode, the metadata is only kept in memory for the current process: it's
neither warmed up nor stored in a cache pool, because it couldn't be invalidated
when you change the ``#[Map]`` attributes of your classes.

Advanced Configuration
----------------------

The ``ObjectMapper`` constructor accepts optional arguments for advanced usage:

* ``ObjectMapperMetadataFactoryInterface $metadataFactory``: Allows custom metadata
  factories, such as the one shown in :ref:`the MapStruct-like example <objectmapper-custom-mapping-logic>`.
  The default is :class:`Symfony\\Component\\ObjectMapper\\Metadata\\ReflectionObjectMapperMetadataFactory`
  (which uses ``#[Map]`` attributes from source and target classes) wrapped by
  :class:`Symfony\\Component\\ObjectMapper\\Metadata\\PropertyTypeMappingMetadataFactory`
  (which enables the :ref:`inference from property types <object_mapper-nested-property-type>`).
* ``?PropertyAccessorInterface $propertyAccessor``: Lets you customize how
  properties are read and written to the target object, useful for accessing
  private properties or using getters/setters.
* ``?ContainerInterface $transformCallableLocator``: A PSR-11 container (service locator)
  that resolves service IDs referenced by the ``transform`` option in ``#[Map]``.
* ``?ContainerInterface $conditionCallableLocator``: A PSR-11 container for resolving
  service IDs used in ``if`` conditions within ``#[Map]``.

These dependencies are automatically configured when you use the
``ObjectMapperInterface`` service provided by Symfony.
