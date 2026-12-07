# Print Order Trace

A print shop operator can enter an order number to see how long each stage
waited and ran. Two synthetic orders pass through layout checks and printing.
For order 42, printing waits **18 seconds** and runs for **2 seconds**.

[Run and verify the demo](#run-and-verify-the-demo).

## Run and verify the demo

Use CPython 3.12.x and a POSIX shell with `mktemp` and `diff`. The demo and
tests were verified on Linux with CPython 3.12.3. From the repository root,
install the zipapp and run it from a separate directory.

```sh
project=$(pwd)
demo_dir=$(mktemp -d)
tool="$demo_dir/print-order-trace"
python3.12 -B -m zipapp src -p '/usr/bin/env python3.12' -o "$tool"
cd "$demo_dir"
"$tool" 42 | diff -u "$project/examples/order-42.txt" -
"$tool" 42 --drop-context | diff -u "$project/examples/order-42-gap.txt" -
"$tool" 84
cd "$project"
python3.12 -B -m unittest discover -s tests -v
```

Both comparisons produce no output. The second report includes both stages
and marks a context gap at printing. Order 84 waits 6 seconds for printing,
which runs for 4 seconds.

## Why the handoff carries a parent span

An order number is enough to find related stages, but reconstructing links
from the order number alone can turn a missing handoff into a plausible link.
The [simulation](src/pipeline.py) transfers the layout span ID when it queues
printing. The report uses that ID for the link and uses the order number to
select rows even if the ID was lost. Queue time runs from enqueue to start.
Run time covers start to finish. The [CLI tests](tests/test_cli.py) check both
orders and the missing-context case.
