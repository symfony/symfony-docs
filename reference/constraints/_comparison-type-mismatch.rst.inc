This constraint doesn't use the PHP loose comparison, which compares values of
different types in unexpected ways (e.g. any array is greater than any number
and ``"abc"`` is greater than ``"5"``). If the validated value and the
comparison value can't be compared, the validation fails:

* numbers (integers, floats, ``GMP`` and ``BcMath\Number`` objects) can only
  be compared with other numbers and numeric strings;
* numeric strings (e.g. ``"5.00"``) can only be compared with numbers, other
  numeric strings and objects that implement ``__toString()``;
* non-numeric strings (e.g. ``"abc"``) can only be compared with other
  non-numeric strings and objects that implement ``__toString()``;
* ``DateTimeInterface`` objects can only be compared with other
  ``DateTimeInterface`` objects and date strings (see `Comparing Dates`_);
* all other values (e.g. arrays, booleans and objects) can only be compared
  with values of the same type.
