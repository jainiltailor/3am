# Demo shop

A tiny online shop for trying out 3am. Its tests pass and it works, but it hides a few bugs that could cause an outage in production. Point 3am at it and see what it finds.

It uses plain Python 3.8 or newer, with nothing to install, and it never contacts a real payment provider.

```bash
cd examples/demo-shop
python -m shop
python -m unittest discover tests
```
