
from harness.infra.tracer_noop import NoopTracer


def test_noop_tracer_start_end():
    t = NoopTracer()
    s = t.start_span(name="root", run_type="chain", inputs={"x": 1})
    t.end_span(s, outputs={"ok": True})
