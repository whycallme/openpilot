"""Cancel-button pause -> coasting -> auto resume, for stock-longitudinal (pcmCruise) cars.

After a short CANCEL press, resume the stock SCC (the caller sends RES) when either
  A. speed that coasted above the stock set speed has come back down to it, or
  B. a lead slower than both us and the set speed is close enough, only at/above tok_kph (AutoGasTokSpeed), or
  C. speed has stayed at/above set speed * (1 + coast_pct/100) (CruiseCoastingPercent, 0 = off) for 2 s.
Only ever turns cruise on; the driver's brake/gas/SET/RES end the pause logic.
"""
DEBOUNCE = 20          # frames (0.2 s at 100 Hz) a condition must hold (A, B)
HOLD_C = 200           # frames (2 s) C must hold
OVERSHOOT_KPH = 2.0    # must have exceeded the set speed by this much before A can fire
LEAD_SLOWER_KPH = 2.0  # lead must be this much slower than min(ego, set speed)
LEAD_GAP_S = 3.5       # lead closer than this many seconds of travel
MIN_KPH = 30.0
DROP_KPH = 5.0         # speed this far below min(tok_kph, set speed) ends the pause logic
RETRY = 50             # frames (0.5 s) between RES retries until stock SCC is back on


class CoastResume:
  def __init__(self):
    self.active = False
    self.overshot = False
    self.cnt = 0
    self.cnt_c = 0
    self.last_set = 0.0    # set speed seen while cruise was on (VSetDis can read 0 while stock SCC is off)
    self.resuming = False
    self.retry = 0

  def arm(self):
    self.active, self.overshot, self.cnt, self.cnt_c, self.resuming = True, False, 0, 0, False

  def update(self, enabled, latched, pedal, v_ego_kph, set_kph, d_rel, v_lead_kph, tok_kph=0.0, coast_pct=0,
             available=True, blinker=False):
    """True on the frame cruise should be resumed."""
    if enabled and set_kph >= MIN_KPH:
      self.last_set = set_kph
    if not self.active:
      return False
    if pedal or not available or (not latched and not self.resuming):   # driver took over / SET, RES, +, - / main off
      self.active = self.resuming = False
      return False
    if enabled:
      self.cnt = self.cnt_c = 0
      if self.resuming:                                # stock SCC is back on: done
        self.active = self.resuming = False
      return False
    if set_kph < MIN_KPH:
      set_kph = self.last_set
    if set_kph < MIN_KPH or blinker:                   # blinker: lane change / exit ramp, hold off
      self.cnt = self.cnt_c = 0
      return False
    if v_ego_kph < max(MIN_KPH, min(tok_kph, set_kph) - DROP_KPH):   # slowed too far: give up the pause
      self.active = self.resuming = False
      return False
    if self.resuming:                                  # RES is one frame: repeat until SCC is on
      self.retry -= 1
      if self.retry > 0:
        return False
      self.retry = RETRY
      return True
    if v_ego_kph > set_kph + OVERSHOOT_KPH:
      self.overshot = True
    back_to_set = self.overshot and v_ego_kph <= set_kph
    slow_lead = (v_ego_kph >= tok_kph and 0 < d_rel < v_ego_kph / 3.6 * LEAD_GAP_S and
                 v_lead_kph < min(v_ego_kph, set_kph) - LEAD_SLOWER_KPH)
    self.cnt = self.cnt + 1 if (back_to_set or slow_lead) else 0
    over_margin = coast_pct > 0 and v_ego_kph >= set_kph * (1 + coast_pct / 100)
    self.cnt_c = self.cnt_c + 1 if over_margin else 0
    if self.cnt >= DEBOUNCE or self.cnt_c >= HOLD_C:
      self.resuming, self.retry = True, RETRY
      return True
    return False
