"""Simulate queued print stages and report each order's handoffs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class QueuedStage:
    """Carry order identity, stage timing, and optional parent context."""

    order: str
    name: str
    queued_at: int
    start_at: int
    duration: int
    parent_span: str | None = None

    @property
    def span(self) -> str:
        """Return the unique span identifier for this stage in the demo."""
        return f"{self.order}/{self.name}"

    @property
    def finished_at(self) -> int:
        """Return the second when processing completes."""
        return self.start_at + self.duration


def simulate(drop_context: bool) -> list[QueuedStage]:
    """Run layout checks and queue printing for two interleaved orders."""
    layouts = [
        QueuedStage("42", "layout-check", 0, 1, 4),
        QueuedStage("84", "layout-check", 0, 2, 4),
    ]
    print_schedule = {"42": (23, 2), "84": (12, 4)}
    stages = layouts.copy()
    for layout in layouts:
        start, duration = print_schedule[layout.order]
        stages.append(QueuedStage(
            order=layout.order,
            name="print",
            queued_at=layout.finished_at,
            start_at=start,
            duration=duration,
            parent_span=None if drop_context else layout.span,
        ))
    return sorted(stages, key=lambda stage: stage.start_at)


def report(order: str, stages: list[QueuedStage]) -> str:
    """Render queue and processing durations with links or explicit gaps."""
    rows = [f"Order {order}"]
    for stage in stages:
        if stage.order != order:
            continue
        if stage.name == "layout-check":
            link = "root"
        elif stage.parent_span is None:
            link = "context gap: no parent span"
        else:
            link = f"parent={stage.parent_span}"
        rows.append(
            f"{stage.name}: wait={stage.start_at - stage.queued_at}s "
            f"run={stage.duration}s span={stage.span} [{link}]"
        )
    if len(rows) == 1:
        raise ValueError(f"unknown order {order}")
    return "\n".join(rows)
