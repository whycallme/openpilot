from openpilot.selfdrive.car.coast_resume import CoastResume, DEBOUNCE


def run(cr, n, **kw):
  a = dict(enabled=False, latched=True, pedal=False, v_ego_kph=110, set_kph=105, d_rel=0, v_lead_kph=0)
  a.update(kw)
  return [cr.update(**a) for _ in range(n)][-1]


def armed():
  cr = CoastResume()
  cr.arm()
  return cr


def test_speed_return():
  cr = armed()
  assert not run(cr, DEBOUNCE * 2)                 # still above set speed
  assert not run(cr, DEBOUNCE - 1, v_ego_kph=104)
  assert run(cr, 1, v_ego_kph=104)


def test_no_resume_without_overshoot():
  assert not run(armed(), DEBOUNCE * 2, v_ego_kph=100)


def test_slow_lead():
  cr = armed()
  assert not run(cr, DEBOUNCE * 2, d_rel=150, v_lead_kph=80)   # too far
  assert not run(cr, DEBOUNCE * 2, d_rel=40, v_lead_kph=108)  # not slower than set speed
  assert run(cr, DEBOUNCE, d_rel=40, v_lead_kph=90)


def test_driver_cancels_logic():
  for kw in (dict(pedal=True), dict(latched=False)):
    cr = armed()
    run(cr, 1, **kw)
    assert not cr.active


def test_waits_for_stock_scc_off():
  assert not run(armed(), DEBOUNCE * 2, enabled=True, d_rel=40, v_lead_kph=90)
