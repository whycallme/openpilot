"""Cancel-button pause -> coasting -> auto resume, for stock-longitudinal (pcmCruise) cars.

After a short CANCEL press, resume the stock SCC (the caller sends RES) when either
  A. speed that coasted above the stock set speed has come back down to it, or
  B. a lead slower than both us and the set speed is close enough.
Only ever turns cruise on; the driver's brake/gas/SET/RES end the pause logic.
"""
DEBOUNCE = 20          # frames (0.2 s at 100 Hz) a condition must hold
OVERSHOOT_KPH = 2.0    # must have exceeded the set speed by this much before A can fire
LEAD_SLOWER_KPH = 2.0  # lead must be this much slower than min(ego, set speed)
LEAD_GAP_S = 3.5       # lead closer than this many seconds of travel
MIN_KPH = 30.0


class CoastResume:
  def __init__(self):
    self.active = False
    self.overshot = False
    self.cnt = 0

  def arm(self):
    self.active, self.overshot, self.cnt = True, False, 0

  def disarm(self):
    self.active = False

  def update(self, enabled, latched, pedal, v_ego_kph, set_kph, d_rel, v_lead_kph):
    """True on the frame cruise should be resumed."""
    if not self.active:
      return False
    if pedal or not latched:   # driver took over / pressed SET, RES, +, -
      self.active = False
      return False
    if enabled or set_kph < MIN_KPH or v_ego_kph < MIN_KPH:
      self.cnt = 0
      return False
    if v_ego_kph > set_kph + OVERSHOOT_KPH:
      self.overshot = True
    back_to_set = self.overshot and v_ego_kph <= set_kph
    slow_lead = (0 < d_rel < v_ego_kph / 3.6 * LEAD_GAP_S and
                 v_lead_kph < min(v_ego_kph, set_kph) - LEAD_SLOWER_KPH)
    self.cnt = self.cnt + 1 if (back_to_set or slow_lead) else 0
    return self.cnt >= DEBOUNCE
