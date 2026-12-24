from openpilot.selfdrive.car.coast_resume import CoastResume, DEBOUNCE, HOLD_C, RETRY, DROP_KPH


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


def test_slow_lead_needs_tok_speed():
  cr = armed()
  assert not run(cr, DEBOUNCE * 2, d_rel=40, v_lead_kph=90, tok_kph=120)  # ego 110 < 120
  assert run(cr, DEBOUNCE, d_rel=40, v_lead_kph=90, tok_kph=100)
  cr = armed()                                                           # A is not gated by tok_kph
  run(cr, 1)
  assert run(cr, DEBOUNCE, v_ego_kph=104, tok_kph=150)


def test_margin_hold_resumes():
  cr = armed()
  assert not run(cr, HOLD_C * 2, v_ego_kph=108, coast_pct=5)             # 105*1.05=110.25 not reached
  assert not run(cr, HOLD_C - 1, v_ego_kph=111, coast_pct=5)
  assert run(cr, 1, v_ego_kph=111, coast_pct=5)


def test_margin_off_and_reset():
  assert not run(armed(), HOLD_C * 2, v_ego_kph=130, coast_pct=0)        # 0 = off
  cr = armed()
  run(cr, HOLD_C - 1, v_ego_kph=111, coast_pct=5)
  run(cr, 1, v_ego_kph=109, coast_pct=5)                                 # dipped: timer restarts
  assert not run(cr, HOLD_C - 1, v_ego_kph=111, coast_pct=5)


def test_set_speed_remembered_when_vsetdis_reads_zero():
  cr = armed()
  run(cr, 1, enabled=True, v_ego_kph=105)                                # SCC on: remember 105
  run(cr, 1, v_ego_kph=110, set_kph=0)                                    # paused, VSetDis=0: overshoot
  assert not run(cr, DEBOUNCE - 1, v_ego_kph=104, set_kph=0)
  assert run(cr, 1, v_ego_kph=104, set_kph=0)


def test_resume_retries_until_scc_on():
  cr = armed()
  run(cr, 1)
  assert run(cr, DEBOUNCE, v_ego_kph=104)
  assert not run(cr, RETRY - 1, v_ego_kph=104, latched=False)             # latch cleared by caller
  assert run(cr, 1, v_ego_kph=104, latched=False)                         # RES repeated
  run(cr, 1, enabled=True, latched=False)                                 # SCC back on
  assert not cr.active


def test_main_off_ends_pause():
  cr = armed()
  run(cr, 1, available=False)
  assert not cr.active


def test_blinker_holds_off_but_keeps_pause():
  cr = armed()
  assert not run(cr, DEBOUNCE * 2, d_rel=40, v_lead_kph=90, blinker=True)
  assert cr.active
  assert run(cr, DEBOUNCE, d_rel=40, v_lead_kph=90)


def test_slow_drop_ends_pause():
  cr = armed()
  run(cr, 1, v_ego_kph=100, tok_kph=80)                                  # floor = min(80,105)-5 = 75
  assert cr.active
  run(cr, 1, v_ego_kph=74, tok_kph=80)
  assert not cr.active
  cr = armed()                                                           # set speed below tok: A still reachable
  run(cr, 1, v_ego_kph=76, set_kph=70, tok_kph=80)
  assert cr.active
  run(cr, 1, v_ego_kph=29)                                               # MIN_KPH floor
  assert not cr.active
