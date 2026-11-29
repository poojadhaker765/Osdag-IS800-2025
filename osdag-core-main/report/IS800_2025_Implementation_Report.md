# Partial Implementation Report — Draft IS 800:2025

**Project:** Osdag Core — Python implementation of selected provisions of Draft IS 800:2025  
**Reference draft:** BIS Doc. CED 07 (27869) WC, dated 16 April 2025  
**Target module:** `src/osdag_core/utils/common/is800_2025.py`  
**Status:** Partial implementation; independent engineering review and integration testing are still required.

## 1. Objective and scope

The objective of this work is to create a separate Python module for selected provisions of the April 2025 wide-circulation draft of IS 800, using Osdag's existing `is800_2007.py` module as a style and calculation reference. The implementation is intentionally partial. It focuses on selected cross-section classification checks, maximum effective slenderness limits, and axial tension-member strength checks.

The BIS document is a **draft for comments only**, not a final standard. The draft identifies itself as Doc. CED 07 (27869) WC, dated 16 April 2025, and its title is *General Construction in Steel — Code of Practice (Fourth Revision of IS 800)*.

## 2. Implemented functions

The following functions have been added to `IS800_2025` in the new module.

### 2.1 Cross-section classification — Draft Clause 10.7, Table 2

Selected Table 2 cases implemented:

- Outstanding element under uniform compression: limiting ratios based on `8.7ε`, `9.7ε`, and `13.6ε`.
- Web of I, Channel, H, or box section under axial compression: `32ε`, `36.8ε`, and `40.7ε`.
- Web of I, Channel, H, or box section with neutral axis at mid-depth: `70ε`, `80ε`, and `120ε`.
- Angle under compression due to bending: both `b/t` and `d/t` criteria are checked using `8.7ε`, `9.7ε`, and `14.5ε`.
- Single angle (or separated double angles) under axial compression: all three criteria are checked using `14.5ε`, `14.5ε`, and `22.3ε`; Class 1 is not applicable for this row.
- Outstanding leg of a back-to-back angle or angle attached to another component: `8.7ε`, `9.7ε`, and `14.5ε`.
- Circular hollow tube: moment limits `47ε²`, `66ε²`, and `85ε²`; axial compression semi-compact limit `86ε²`.

Here, `ε = sqrt(250/f_y)`. Other Table 2 cases involving non-uniform stress distributions and stress-gradient parameters have not yet been implemented.

**Code cleanup required:** The current web-classification method is named `Table2_iii` in the working file, but the 2025 draft identifies the web as Table 2 item **ii**. Rename the method to a descriptive name such as `Table2_ii_web_section_classification` and update any local test command that calls it. The angle-under-bending case is item iii.

### 2.2 Maximum effective slenderness — Draft Clause 10.9.1, Table 3

A lookup function and a check function have been added for the six member categories in Table 3. The limits currently mapped are:

| Member category | Maximum `KL/r` |
|---|---:|
| Compression from dead and imposed loads | 180 |
| Tension member with direct-stress reversal from loads other than wind/seismic | 180 |
| Compression due only to wind/earthquake combination, subject to the stated deformation condition | 250 |
| Beam compression flange against lateral-torsional buckling | 350 |
| Tie/bracing member with possible wind/earthquake stress reversal | 300 |
| Members always in tension (other than pre-tensioned members) | 400 |

The check computes `effective_length / radius_of_gyration` and compares it with the selected limit. The caller remains responsible for providing the correct effective length and appropriate radius of gyration for the effective section.

### 2.3 Tension-member provisions — Draft Section 13

The following selected functions have been added:

- Gross-section yielding strength, Clause 13.2: `Tdg = Ag fy / γm0`.
- Plate net effective area and plate rupture strength, Clause 13.3.1. The net-area helper includes the stagger correction term and a separate helper adds 2 mm to the hole diameter for directly punched holes.
- Threaded-rod rupture strength, Clause 13.3.2: `Tdn = 0.9 An fu / γm1`.
- Single-angle shear-lag factor and rupture strength, Clause 13.3.3.
- Other rolled-section rupture strength, Clause 13.3.4, using the Clause 13.3.3 approach with the appropriate shear-lag width.
- Bolted-connection block-shear strength, Clause 13.4.1, using the smaller of the two draft equations.
- A governing-tension-strength helper that selects the minimum of yielding, rupture, and block-shear strengths.

The material partial safety factors used by these functions are `γm0 = 1.10` for yielding and `γm1 = 1.25` for ultimate-stress resistance, as listed in draft Table 5.

Welded block shear (Clause 13.4.2) is **not implemented**. The draft describes checking an appropriate section around the end weld; this requires geometry-specific treatment.

## 3. Comparison with IS 800:2007

| Topic | IS 800:2007 reference | Draft IS 800:2025 reference | Selected change represented in this module |
|---|---|---|---|
| Cross-section classification | Clause 3.7, Table 2 | Clause 10.7, Table 2 | Several limiting width-to-thickness ratios have changed and additional element/load cases are set out. For example, web with neutral axis at mid-depth uses `70ε / 80ε / 120ε` in the draft instead of `84ε / 105ε / 126ε` in the 2007 reference implementation. |
| Maximum effective slenderness | Clause 3.8 | Clause 10.9.1, Table 3 | Draft limits vary by member category rather than applying one common limit to all categories. |
| Tension-member yielding | Clause 6.2 | Clause 13.2 | The gross-section yielding check is retained with the draft material factor. |
| Tension-member rupture | Clause 6.3 | Clause 13.3 | Draft provides separate treatments for plates, threaded rods, single angles, and other sections. |
| Block shear | Clause 6.4.1 | Clause 13.4.1 | The two draft bolted block-shear expressions use denominators `3γm0` and `3γm1` in the shear terms. This was corrected in the implementation after comparison with the draft text. |

The 2007 comparison values above are drawn from the existing Osdag reference implementation. The 2025 values are taken from BIS Draft CED 07 (27869) WC, April 2025.

## 4. Assumptions and limitations

1. **Draft status:** All provisions are interpreted from the April 2025 wide-circulation draft. It is not treated as a final published standard.
2. **Units:** Areas are in mm², lengths in mm, and stresses in MPa (N/mm²). Strength outputs are therefore in N. The slenderness ratio and width-to-thickness ratios are dimensionless.
3. **Input validity:** The new functions reject zero or negative dimensions and strengths where relevant. They assume that callers provide physically meaningful section dimensions and consistent units.
4. **Classification coverage:** Only the Table 2 cases listed in Section 2.1 are implemented. Other non-uniform-stress cases are outside the current scope.
5. **Shear lag:** The shear-lag factor is calculated using the draft expression and its lower/upper bounds. The geometry supplied by the caller must correspond to the draft's definitions of `w`, `t`, `bs`, and `Lc`.
6. **Block shear:** The implemented function covers bolted connections only. Welded block shear is not implemented.
7. **Integration:** The new functions are currently in a separate module. They have not yet been wired into Osdag member-design workflows or user-interface modules.
8. **Verification:** Successful Python import and command-line examples establish that the tested functions execute for those inputs. They do not establish complete code compliance or safe use in a real structural design.

## 5. Testing performed

Manual command-line tests were run from the downloaded `osdag-core` repository by adding `src` to `sys.path` and importing `IS800_2025`. The user observed successful outputs for:

- Web classification at neutral-axis mid-depth and under axial compression.
- Angle compression due to bending.
- Single-angle axial compression.
- Outstanding-element and circular-hollow-tube classification examples.
- Maximum effective slenderness lookup and check.
- Gross-section yielding, plate rupture, threaded-rod rupture, shear-lag, block-shear, and governing-tension examples.

The whole module was also checked with `python -m py_compile src/osdag_core/utils/common/is800_2025.py`; it completed without syntax errors. No pytest test file has yet been added. A repeatable pytest suite and integration tests remain recommended next steps.

## 6. Remaining work

- Rename the web-classification method so its name matches Table 2 item ii.
- Review all method names, clause references, docstrings, and input definitions against the draft.
- Add pytest unit tests covering boundary values, invalid inputs, and representative valid inputs.
- Add non-uniform-stress classification cases and welded block-shear treatment if time permits.
- Integrate selected methods into Osdag design workflows only after review by a qualified structural engineer and maintainers.
- Record a short demonstration showing the module, representative calls, and test results.

## References

1. Bureau of Indian Standards, *Draft Indian Standard: General Construction in Steel — Code of Practice (Fourth Revision of IS 800)*, Doc. CED 07 (27869) WC, 16 April 2025. Official draft PDF: https://www.services.bis.gov.in/tmp/WCCED19527869_16042025_2.pdf
2. Osdag Core source repository: https://github.com/osdag-admin/osdag-core
3. Existing Osdag reference implementation: `src/osdag_core/utils/common/is800_2007.py`

**Disclaimer:** This is a partial academic implementation of a draft standard. It must not be used for construction or real structural design without full clause-by-clause review, independent validation, and approval by qualified professionals.
