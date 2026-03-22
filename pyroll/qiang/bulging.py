import pyroll.core
import math
from shapely.geometry import Point
from shapely import unary_union, intersection
from pyroll.core.roll_pass.hookimpls.helpers import out_cross_section

class LeeFinalShape:
    def __init__(self, profile: pyroll.core.RollPass.OutProfile, debug: bool = False):
        self.profile = profile
        self.roll_pass = profile.roll_pass
        self.groove = profile.roll_pass.roll.groove
        self.debug = debug

    def adjust_cross_section_shape(self):
        usable_radius = (self.groove.r2 * self.roll_pass.height - (
                self.groove.usable_width ** 2 + self.roll_pass.height ** 2) / 4) / (
                                2 * self.groove.r2 - self.groove.usable_width)
        weight_function = (self.groove.usable_width - self.profile.width) / (
                self.groove.usable_width - self.roll_pass.in_profile.width)
        bulge_radius = self.roll_pass.in_profile.equivalent_radius * weight_function + usable_radius * (
                1 - weight_function)

        bulge_center = self.profile.width / 2 - bulge_radius

        left_bulge = Point(-bulge_center, 0).buffer(bulge_radius)
        right_bulge = Point(bulge_center, 0).buffer(bulge_radius)
        max_cross_section = out_cross_section(self.roll_pass, math.inf)
        intersection_points = max_cross_section.boundary.intersection(right_bulge.boundary)

        if intersection_points.is_empty:
            print("No intersection point found. Continuing without bulging.")
            return None

        elif (bulge_radius * 2) > (abs(max_cross_section.bounds[0]) + max_cross_section.bounds[2]):
            circle_intersection = intersection(left_bulge, right_bulge)
            bulged_cross_section = intersection(circle_intersection, max_cross_section)
            self.profile.cross_section = bulged_cross_section
            return self.profile

        else:
            intersection_points = list(intersection_points.geoms)
            first_intersection_point = min(intersection_points, key=lambda point: abs(point.y))
            cross_section_till_intersection = out_cross_section(self.roll_pass, abs(first_intersection_point.x) * 2)
            left_side_cross_section = intersection(max_cross_section, left_bulge)
            right_side_cross_section = intersection(max_cross_section, right_bulge)
            bulged_cross_section = unary_union(
                [left_side_cross_section, cross_section_till_intersection, right_side_cross_section])

            if self.debug:
                fig, ax = plt.subplots(figsize=(16, 8))
                ax.set_aspect('equal')

                for cl in rp.contour_lines:
                    ax.plot(*cl.xy, color='black')
                ax.plot(*left_bulge.boundary.xy, label="Left Bulge")
                ax.plot(*right_bulge.boundary.xy, label="Right Bulge")
                ax.plot(*cross_section_till_intersection.boundary.xy, label="Intersection")
                ax.plot(*bulged_cross_section.boundary.xy, label="Intersection")

            self.profile.cross_section = bulged_cross_section
            return self.profile

class BirgerSchmidtFinalShape:
    def __init__(self, profile: pyroll.core.RollPass.OutProfile, debug: bool = False):
        self.profile = profile
        self.roll_pass = profile.roll_pass
        self.groove = profile.roll_pass.roll.groove
        self.debug = debug

    def adjust_cross_section_shape(self):
        half_roll_pass_height = self.roll_pass.height / 2
        half_profile_width = self.profile.width / 2
        bulge_radius = (
                               half_roll_pass_height ** 2 + half_profile_width ** 2 - 2 * self.groove.r2 * half_roll_pass_height) / (
                               2 * (half_profile_width - self.groove.r2))
        separation_point_angle = np.arcsin((half_profile_width - bulge_radius) / (self.groove.r2 - bulge_radius))
        separation_point_z_coordinate = self.groove.r2 * np.sin(separation_point_angle)

        left_bulge = Point(-self.profile.width / 2 + bulge_radius, 0).buffer(bulge_radius)
        right_bulge = Point(self.profile.width / 2 - bulge_radius, 0).buffer(bulge_radius)
        intersection_cross_section = out_cross_section(self.roll_pass, 2 * np.abs(separation_point_z_coordinate))

        if self.debug:
            fig, ax = plt.subplots(figsize=(16, 8))
            ax.set_aspect('equal')

            for cl in rp.contour_lines:
                ax.plot(*cl.xy, color='black')
            ax.plot(*left_bulge.boundary.xy, label="Left Bulge")
            ax.plot(*right_bulge.boundary.xy, label="Right Bulge")
            ax.plot(*intersection_cross_section.boundary.xy, label="Intersection")

        if (2 * bulge_radius) < self.roll_pass.height:
            bulged_cross_section = unary_union([left_bulge, intersection_cross_section, right_bulge])
            if self.debug:
                ax.plot(*bulged_cross_section.boundary.xy)
                ax.legend()
            self.profile.cross_section = bulged_cross_section
            return self.profile

        elif "box" in self.profile.classifiers:
            return self.profile

        else:
            left_bulge_with_intersection = left_bulge.intersection(intersection_cross_section)
            right_bulge_with_intersection = right_bulge.intersection(intersection_cross_section)
            bulged_cross_section = unary_union([left_bulge_with_intersection, right_bulge_with_intersection])
            self.profile.cross_section = bulged_cross_section
            return self.profile
