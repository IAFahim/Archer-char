# Right profile face layers

Open head-modular.svg in Inkscape or another SVG editor to edit the character’s face. The named layers are independent SVG art groups, not bitmap masks. The same default layers are provided individually in components/. To substitute a feature, replace the matching ID in the head with the group in the chosen swap file (including its local clip definitions). Leave it in the same layer order and do not resize it or translate it: every file uses the original 1122 × 1402 coordinate system. A null swap in face.json turns that feature off. The original hair and beard reveal the completed scalp and skin when removed; do not leave the old opaque head behind the module.

source-head.svg is the pristine F01 head; keep that in the untouched walk. The modular neutral head uses the same traced source geometry but changes a few anti-aliased and articulation-edge pixels. Skin and shading are retained. The other angles are not authored here.

On native edits, hiding the beard does not change other layer eyes. Use `source/look.py --beard off` on the exported frame (see the main README for input/output arguments), or hide **Underpaint for the full beard** and show **Continuous clean-shaven throat** under Face Skin at the same time. The Studio makes this switch automatically.
