# Edit and reassemble the right-facing character

After running `restore.py`, extract the **Editable Art ZIP**. Start from a complete frame and keep its SVG groups and transforms. Replace a drawing inside its group rather than moving the whole limb. This preserves alignment at the shoulder, elbow, wrist, knee and ankle.

| What to edit | Where to start |
| --- | --- |
| Full walk or held gesture | `Layered/walk/` has 24 frames at 24 fps. `Layered/acting/` has six layered poses. |
| Eyes, eyebrows, lids, pupils, mouth and hair | `wardrobe/face/` contains separate SVG artwork. In Studio, use **Eye drawing** to choose Aligned or Reference and set each slot separately. Mouth drawings include speech shapes; they do not generate audio. |
| Arms, hands and wrists | Open the near/far arm and hand layers in a full frame, or use `parts/` and `parts/gestures/` for the reusable pieces. In Studio use **Explore parts → Isolate → Download part**. |
| Shirt, sleeves, scarf and lower garments | Use **Change outfit** for a complete look, or **Customize clothes** for individual swaps. The archive has separate garment art under `wardrobe/`. |
| Legs, barefoot and sandals | Keep the near and far ankle transforms in the full frame. Each leg kit has paired layers for the calf, foot and footwear. Switch the whole footwear state, not a single strap. |
| Unchanged starting reference | `walk/Walk_01.svg` and `png/Walk_01.png` preserve the original authored F01. |

The public art package includes `source/look.py` for changing linked sandal, scarf, beard and moustache states in a downloaded full SVG without running Studio. The compiled offline Studio and full frame SVGs do not require the private authoring inputs.
