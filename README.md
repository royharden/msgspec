# msgspec MessagePack envelope study

The [typed MessagePack envelope study](studies/msgspec-binary-envelope/README.md)
shows how to validate an in-memory event, encode it as MessagePack with msgspec,
and decode it into a strict typed structure. Its offline checks verify the
binary format, round trips, and bounded error handling with synthetic values.

This branch starts at msgspec
[0.22.0 / 6d3443f](https://github.com/msgspec/msgspec/commit/6d3443f2dae8413a1a56640290c09a6f486f30c2).
See the [upstream project](https://github.com/msgspec/msgspec) for msgspec's own
documentation and [LICENSE](LICENSE) for its BSD-3-Clause terms.
