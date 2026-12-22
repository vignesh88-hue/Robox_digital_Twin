"""
ROBOX 2026 - Phase 5: Wheel Odometry Helper
Uses measured calibration values:
  wheel_diameter_mm = 73.99, counts_per_rev = 580.5, wheel_separation_mm = 149.98
"""

import math


class Odometry:
    def __init__(self, wheel_diameter_mm=73.99, counts_per_rev=580.5, wheel_separation_mm=149.98):
        self.wheel_diameter_mm = wheel_diameter_mm
        self.counts_per_rev = counts_per_rev
        self.wheel_separation_mm = wheel_separation_mm
        self.mm_per_count = (math.pi * wheel_diameter_mm) / counts_per_rev

    def counts_to_mm(self, counts):
        return counts * self.mm_per_count

    def mm_to_counts(self, mm):
        return mm / self.mm_per_count

    def average_distance_mm(self, left_counts, right_counts):
        return 0.5 * (left_counts + right_counts) * self.mm_per_count
