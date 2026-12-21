# Learned

<!-- Auto-maintained by Claude. Max 50 entries. Oldest/unused entries pruned after 3 months. -->
- (2026-12-22) Font Awesome 7 solid glyphs such as person and person-running draw outside their viewBox (path bbox y from -32 to 544 in a 512 box), so the head is cropped. Set `.icon { overflow: visible; }` and check each icon's getBBox() against its viewBox at phone width.
