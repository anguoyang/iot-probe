# The Modbus byte-order trap (and how to stop guessing)

Your temperature reads 18432 instead of 24.5. You did nothing wrong.
A 32-bit value travels as two 16-bit registers, and vendors disagree on
the order of both the words and the bytes inside them. Four combinations
are in the wild:

| Order | Layout | Typical symptom when wrong |
|---|---|---|
| ABCD | big-endian, straight | - |
| BADC | bytes swapped per word | value looks bit-shifted |
| CDAB | words swapped | float decodes to a tiny denormal or huge number |
| DCBA | little-endian, fully reversed | pure garbage |

There is no standard. The same vendor ships different orders in
different product lines, and datasheets often don't say which one a
given model uses.

**Field procedure that works:** read the two registers raw, decode all
four orders, and ask which result is physically plausible for the
sensor (a room-temperature float of -772.0 is a wrong order, not a
cold room). That is exactly what `iot-probe probe` automates, with a
plausibility ranking instead of a human squinting at four numbers.

Related: [the address-offset trap](address-offset-trap.md).
