"""1.0.978 - Fuel window fixes, on top of 1.0.977. The changes are in the Fuel module files (fuel976.js / fuel976.css)
that p26 puts into the page; this step only marks the release.

* Import: a second Relay layout, the transactions report with one row per product, is recognised by its column names
  and goes straight to the preview. It uses the same identity as the other Relay report (transaction id / product),
  so a purchase found in both is saved once.
* A file dropped anywhere on the Fuel window opens the import and is read at once.
* The period cannot be moved past the one that holds today; a saved or typed period in the future is pulled back.
* Report: Audit Finding has a fixed width, Report Note takes the free space, a dragged column width is saved at once.
"""


def patch(s):
    assert 'relayReadLines' in s and 'v978-drop' in s and 'capPeriod' in s, 'Fuel module 978 not in the page'
    return s
