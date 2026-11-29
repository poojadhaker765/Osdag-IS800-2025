"""Module for Indian Standard, Draft IS 800 : 2025"""

import math

try:
    from ...Common import *
except ImportError:                      # different folder depth / older layout
    try:
        from osdag.Common import *
    except ImportError:
        from Common import *

# Inherit everything from the 2007 class (bolts, welds, compression, flexure...)
# so modules that are not yet migrated keep working. Methods defined below
# are the IS 800:2025 versions.
try:
    from .is800_2007 import IS800_2007 as _Base
except ImportError:
    try:
        from ..utils.common.is800_2007 import IS800_2007 as _Base
    except ImportError:
        try:
            from osdag.utils.common.is800_2007 import IS800_2007 as _Base
        except ImportError:
            _Base = object


class IS800_2025(_Base):
    """Perform calculations on steel design as per Draft IS 800:2025."""

    # Partial safety factors (kept in one place)
    GAMMA_M0 = 1.10
    GAMMA_M1 = 1.25

    # Section 10 - Classification of Cross Sections
    # Table 2 - Web of I, Channel, H or Box Section

    
    @staticmethod
    def Table2_ii_web_section_classification(
        depth, thickness, f_y,
        classification_type='Neutral axis at mid-depth'):

        if depth <= 0 or thickness <= 0 or f_y <= 0:
            raise ValueError("All values must be greater than zero")

        epsilon = math.sqrt(250 / float(f_y))
        ratio = depth / thickness

        if classification_type == 'Neutral axis at mid-depth':
            limits = (70, 80, 117)

        elif classification_type == 'Axial compression':
            limits = (27, 33, 37)

        else:
            raise ValueError("Invalid classification type")

        if ratio <= limits[0] * epsilon:
            section_class = KEY_Plastic
        elif ratio <= limits[1] * epsilon:
            section_class = KEY_Compact
        elif ratio <= limits[2] * epsilon:
            section_class = KEY_SemiCompact
        else:
            section_class = 'Slender'

        return section_class

    # Table 2 - Angle under compression due to bending

    @staticmethod
    def Table2_angle_compression_due_to_bending(width, depth, thickness, f_y):

        """
        Classify angle section under compression due to bending.
        Both width and depth criteria must be satisfied.

        Reference: Table 2, Draft IS 800:2025.
        """

        if width <= 0 or depth <= 0 or thickness <= 0 or f_y <= 0:
            raise ValueError("All values must be greater than zero")

        epsilon = math.sqrt(250 / float(f_y))

        b_t = width / thickness
        d_t = depth / thickness

        if b_t <= 8.7 * epsilon and d_t <= 8.7 * epsilon:
            section_class = KEY_Plastic

        elif b_t <= 9.7 * epsilon and d_t <= 9.7 * epsilon:
            section_class = KEY_Compact

        elif b_t <= 14.5 * epsilon and d_t <= 14.5 * epsilon:
            section_class = KEY_SemiCompact

        else:
            section_class = 'Slender'

        return [section_class, b_t, d_t]

        # Table 2 - Single angle under axial compression

    @staticmethod
    def Table2_iv_single_angle_axial_compression(width, depth, thickness, f_y):

        """
        Classify single angle under axial compression.

        All three criteria must be satisfied.

        Reference: Table 2, Draft IS 800:2025.
        """

        if width <= 0 or depth <= 0 or thickness <= 0 or f_y <= 0:
            raise ValueError("All values must be greater than zero")

        epsilon = math.sqrt(250 / float(f_y))

        b_t = width / thickness
        d_t = depth / thickness
        bd_t = (width + depth) / thickness

        if (b_t <= 14.5 * epsilon
                and d_t <= 14.5 * epsilon
                and bd_t <= 22.3 * epsilon):

            section_class = KEY_SemiCompact
        else:
            section_class = 'Slender'

        return [section_class, b_t, d_t, bd_t]

        # Table 2 - Outstanding leg of angle

    @staticmethod
    def Table2_v_outstanding_leg_angle(depth, thickness, f_y):

        """
        Classify outstanding leg of an angle.

        Reference: Table 2, Draft IS 800:2025.
        """

        if depth <= 0 or thickness <= 0 or f_y <= 0:
            raise ValueError("All values must be greater than zero")

        epsilon = math.sqrt(250 / float(f_y))
        ratio = depth / thickness

        if ratio <= 8.7 * epsilon:
            section_class = KEY_Plastic
        elif ratio <= 9.7 * epsilon:
            section_class = KEY_Compact
        elif ratio <= 14.5 * epsilon:
            section_class = KEY_SemiCompact
        else:
            section_class = 'Slender'

        return [section_class, ratio]

        # Table 2(i) - Outstanding element under uniform compression

    @staticmethod
    def Table2_i_outstanding_uniform_compression(width, thickness, f_y):

        if width <= 0 or thickness <= 0 or f_y <= 0:
            raise ValueError("All values must be greater than zero")

        epsilon = math.sqrt(250 / float(f_y))
        ratio = width / thickness

        if ratio <= 8.7 * epsilon:
            section_class = KEY_Plastic
        elif ratio <= 9.7 * epsilon:
            section_class = KEY_Compact
        elif ratio <= 13.6 * epsilon:
            section_class = KEY_SemiCompact
        else:
            section_class = 'Slender'

        return [section_class, ratio]

    # Table 2(vi) - Circular hollow tube

           
    @staticmethod
    def Table2_vi_circular_hollow_tube(
            outer_diameter, thickness, f_y, load_type='Moment'):

        if outer_diameter <= 0 or thickness <= 0 or f_y <= 0:
            raise ValueError("All values must be greater than zero")

        epsilon = math.sqrt(250 / float(f_y))
        ratio = outer_diameter / thickness

        if load_type.lower() == 'moment':

            if ratio <= 48 * epsilon ** 2:
                section_class = KEY_Plastic
            elif ratio <= 68 * epsilon ** 2:
                section_class = KEY_Compact
            elif ratio <= 87 * epsilon ** 2:
                section_class = KEY_SemiCompact
            else:
                section_class = 'Slender'

        elif load_type.lower() == 'axial compression':

            if ratio <= 87 * epsilon ** 2:
                section_class = KEY_Compact
            else:
                section_class = 'Slender'

        else:
            raise ValueError("Invalid load type")

        return [section_class, ratio]

        # Clause 10.9.1 - Maximum Effective Slenderness Ratio

    @staticmethod
    def cl_10_9_1_max_slenderness_ratio(member_type):

        limits = {
            'compression_dead_imposed': 180,
            'tension_reversal': 180,
            'compression_wind_earthquake': 250,
            'compression_flange_ltb': 350,
            'tie_or_bracing_reversal': 300,
            'always_tension': 400
        }

        if member_type not in limits:
            raise ValueError("Invalid member type")

        return limits[member_type]

    # Clause 10.9.1 - Slenderness Ratio Check

    @staticmethod
    def cl_10_9_1_slenderness_check(
            effective_length, radius_of_gyration, member_type):

        """
        Check effective slenderness ratio as per Table 3,
        Draft IS 800:2025.
        """

        if effective_length <= 0 or radius_of_gyration <= 0:
            raise ValueError("Lengths must be greater than zero")

        ratio = effective_length / radius_of_gyration

        limit = IS800_2025.cl_10_9_1_max_slenderness_ratio(
            member_type
        )

        result = 'Pass' if ratio <= limit else 'Fail'

        return [result, ratio, limit]
        # Clause 13.2 - Tension yielding strength

    @staticmethod
    def cl_13_2_tension_yielding_strength(A_g, f_y):

        """
        Calculate tension yielding strength of gross section.
        Reference: Draft IS 800:2025, Clause 13.2.
        """

        if A_g <= 0 or f_y <= 0:
            raise ValueError("Values must be greater than zero")

        gamma_m0 = IS800_2025.GAMMA_M0

        T_dg = A_g * f_y / gamma_m0

        return T_dg

    # Clause 13.3.1 - Tension rupture strength of plates

    @staticmethod
    def cl_13_3_1_tension_rupture_strength(A_n, f_u):

        """
        Calculate tension rupture strength of net section.
        Reference: Draft IS 800:2025, Clause 13.3.1.
        """

        if A_n <= 0 or f_u <= 0:
            raise ValueError("Values must be greater than zero")

        gamma_m1 = IS800_2025.GAMMA_M1

        T_dn = 0.9 * A_n * f_u / gamma_m1

        return T_dn
    
    # Clause 13.3.1 - Net Effective Area of Plate

    @staticmethod
    def cl_13_3_1_net_effective_area_plate(
            width, thickness, hole_diameter, number_of_holes,
            staggered_pitches=(), gauges=()):

        """Calculate net effective area of a plate."""

        if width <= 0 or thickness <= 0 or hole_diameter <= 0:
            raise ValueError("Dimensions must be greater than zero")

        if number_of_holes < 0 or int(number_of_holes) != number_of_holes:
            raise ValueError("Invalid number of holes")

        if len(staggered_pitches) != len(gauges):
            raise ValueError("Pitch and gauge counts must match")

        stagger_correction = 0.0

        for pitch, gauge in zip(staggered_pitches, gauges):
            if pitch < 0 or gauge <= 0:
                raise ValueError("Invalid pitch or gauge")

            stagger_correction += pitch ** 2 / (4 * gauge)

        net_width = (
            width - number_of_holes * hole_diameter
            + stagger_correction
        )

        net_area = net_width * thickness

        if net_area <= 0:
            raise ValueError("Calculated net area must be positive")

        return net_area

    # Clause 13.3.2 - Threaded Rod Rupture Strength

    @staticmethod
    def cl_13_3_2_threaded_rod_rupture_strength(A_n, f_u):

        """Calculate tensile rupture strength of threaded rods."""

        if A_n <= 0 or f_u <= 0:
            raise ValueError("Values must be greater than zero")

        gamma_m1 = IS800_2025.GAMMA_M1

        T_dn = 0.9 * A_n * f_u / gamma_m1

        return T_dn

    # Clause 13.3.3 - Single Angle Shear Lag Factor

    @staticmethod
    def cl_13_3_3_single_angle_shear_lag_factor(
            w, t, f_y, f_u, b_s, L_c):

        """Calculate shear lag factor beta for a single angle."""

        if min(w, t, f_y, f_u, b_s, L_c) <= 0:
            raise ValueError("Values must be greater than zero")

        gamma_m0 = IS800_2025.GAMMA_M0
        gamma_m1 = IS800_2025.GAMMA_M1

        beta = 1.4 - 0.076 * (w / t) * (f_y / f_u) * (b_s / L_c)

        beta_upper = (0.9 * f_u * gamma_m0) / (f_y * gamma_m1)

        beta = max(0.7, min(beta, beta_upper))

        return beta

    # Clause 13.3.3 - Single Angle Rupture Strength

    @staticmethod
    def cl_13_3_3_single_angle_rupture_strength(
            A_nc, A_go, f_u, f_y, beta):

        """Calculate tensile rupture strength of a single angle."""

        if min(A_nc, A_go, f_u, f_y) <= 0:
            raise ValueError("Values must be greater than zero")

        if not 0.7 <= beta:
            raise ValueError("Beta must be at least 0.7")

        gamma_m0 = IS800_2025.GAMMA_M0
        gamma_m1 = IS800_2025.GAMMA_M1

        T_dn = (
            0.9 * A_nc * f_u / gamma_m1
            + beta * A_go * f_y / gamma_m0
        )

        return T_dn

    # Clause 13.3.1 - Effective Bolt Hole Diameter

    @staticmethod
    def cl_13_3_1_effective_hole_diameter(hole_diameter,
                                          directly_punched=False):

        if hole_diameter <= 0:
            raise ValueError("Hole diameter must be greater than zero")

        if directly_punched:
            return hole_diameter + 2.0

        return hole_diameter

    # Clause 13.3.4 - Other Sections Rupture Strength

    @staticmethod
    def cl_13_3_4_other_section_rupture_strength(
            A_nc, A_go, f_u, f_y, beta):

        if min(A_nc, A_go, f_u, f_y) <= 0:
            raise ValueError("Values must be greater than zero")

        if beta < 0.7:
            raise ValueError("Beta must be at least 0.7")

        gamma_m0 = IS800_2025.GAMMA_M0
        gamma_m1 = IS800_2025.GAMMA_M1

        T_dn = (
            0.9 * A_nc * f_u / gamma_m1
            + beta * A_go * f_y / gamma_m0
        )

        return T_dn

    # Clause 13.4.1 - Block Shear Strength of Bolted Connections

    @staticmethod
    def cl_13_4_1_block_shear_strength(
            A_vg, A_vn, A_tg, A_tn, f_u, f_y):

        if min(A_vg, A_vn, A_tg, A_tn, f_u, f_y) <= 0:
            raise ValueError("Values must be greater than zero")

        gamma_m0 = IS800_2025.GAMMA_M0
        gamma_m1 = IS800_2025.GAMMA_M1

        T_db1 = (
            A_vg * f_y / (3 * gamma_m0)
            + 0.9 * A_tn * f_u / gamma_m1
        )

        T_db2 = (
            0.9 * A_vn * f_u / (3 * gamma_m1)
            + A_tg * f_y / gamma_m0
        )

        return min(T_db1, T_db2)

    # Clause 13.1 / 13.5 - Governing Tension Strength
    # T_db may be None (e.g. welded connections have no block shear check).

    @staticmethod
    def cl_13_5_design_tension_member(T_dg, T_dn, T_db=None):
        """Return the governing design strength of a tension member."""

        strengths = {
            'Gross section yielding': T_dg,
            'Net section rupture': T_dn,
            'Block shear': T_db
        }
        strengths = {k: v for k, v in strengths.items() if v is not None}

        if not strengths or min(strengths.values()) <= 0:
            raise ValueError("Strength values must be greater than zero")

        governing_mode = min(strengths, key=strengths.get)

        return {
            'design_strength': strengths[governing_mode],
            'governing_mode': governing_mode
        }

    @staticmethod
    def cl_13_1_governing_tension_strength(T_dg, T_dn, T_db=None):
        """Alias of cl_13_5_design_tension_member."""
        return IS800_2025.cl_13_5_design_tension_member(T_dg, T_dn, T_db)

    # Clause 13.6 - Design strength of tension member check
    @staticmethod
    def cl_13_6_tension_member_check(applied_force, design_strength):
        """Check whether a tension member can resist the applied force."""

        if applied_force < 0 or design_strength <= 0:
            raise ValueError("Invalid force or design strength")

        result = 'Pass' if applied_force <= design_strength else 'Fail'

        return {
            'result': result,
            'applied_force': applied_force,
            'design_strength': design_strength
        }

    # General - Calculate gross area
    @staticmethod
    def calculate_gross_area(width, thickness):
        """Calculate gross cross-sectional area of a plate."""

        if width <= 0 or thickness <= 0:
            raise ValueError("Dimensions must be greater than zero")

        return width * thickness

    # General - Calculate net area
    @staticmethod
    def calculate_net_area(gross_area, hole_area):
        """Calculate net area after deducting hole area."""

        if gross_area <= 0 or hole_area < 0:
            raise ValueError("Invalid area values")

        net_area = gross_area - hole_area

        if net_area <= 0:
            raise ValueError("Net area must be positive")

        return net_area
    
    # General - Calculate slenderness ratio
    @staticmethod
    def calculate_slenderness_ratio(effective_length, radius_of_gyration):

        if effective_length <= 0 or radius_of_gyration <= 0:
            raise ValueError("Values must be greater than zero")

        return effective_length / radius_of_gyration

    # General - Calculate epsilon
    @staticmethod
    def calculate_epsilon(f_y):

        if f_y <= 0:
            raise ValueError("Yield strength must be greater than zero")

        return math.sqrt(250 / float(f_y))

    # General - Calculate radius of gyration
    @staticmethod
    def calculate_radius_of_gyration(moment_of_inertia, area):

        if moment_of_inertia <= 0 or area <= 0:
            raise ValueError("Values must be greater than zero")

        return math.sqrt(moment_of_inertia / area)

    # General - Calculate design compressive stress
    @staticmethod
    def calculate_design_compressive_stress(
            design_compressive_strength, area):

        if design_compressive_strength <= 0 or area <= 0:
            raise ValueError("Values must be greater than zero")

        return design_compressive_strength / area
    @staticmethod
    def calculate_effective_diameter_elliptical(h, b, t, load_type="Compression"):
        if h <= 0 or b <= 0 or t <= 0:
            raise ValueError("Dimensions must be positive")

        ratio = h / b

        if load_type == "Compression":
            return h * (1 + (1 - 2.3 * (t / h) ** 0.6) * (ratio - 1))

        elif load_type == "Strong Axis Bending":
            if ratio <= 1.36:
                return b ** 2 / h
            return 0.4 * h ** 2 / b

        elif load_type == "Weak Axis Bending":
            return h ** 2 / b

        else:
            raise ValueError("Invalid load type")

    @staticmethod
    def calculate_k_sigma_free_edge(r2):
        if r2 == 1:
            return 0.43
        elif r2 == 0:
            return 0.57
        elif r2 == -1:
            return 0.85
        elif -3 <= r2 < -1:
            return 0.57 - 0.21 * r2 + 0.07 * (r2 ** 2)
        else:
            raise ValueError("Unsupported r2 value")
    @staticmethod
    def calculate_k_sigma_supported_edge(r2):
        if r2 == 1:
            return 0.43
        elif 0 < r2 < 1:
            return 0.578 / (r2 + 0.34)
        elif r2 == 0:
            return 1.70
        elif -1 < r2 < 0:
            return 1.7 - 5 * r2 + 17.1 * (r2 ** 2)
        else:
            raise ValueError("Unsupported r2 value")
    
    

