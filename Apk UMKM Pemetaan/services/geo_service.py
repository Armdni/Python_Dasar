"""Layanan perhitungan geospasial (Haversine distance, radius, UMKM terdekat)."""

from __future__ import annotations

import math
from typing import List, Optional, Tuple

from models.umkm import UMKM


class GeoService:
    """Menyediakan perhitungan spasial berbasis rumus Haversine."""

    EARTH_RADIUS_KM: float = 6371.0

    @classmethod
    def haversine_km(cls, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """Hitung jarak permukaan bumi (km) antara dua titik koordinat."""
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lng2 - lng1)

        a = (
            math.sin(dphi / 2.0) ** 2
            + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
        )
        c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
        return cls.EARTH_RADIUS_KM * c

    @classmethod
    def filter_within_radius(
        cls,
        center_lat: float,
        center_lng: float,
        radius_km: float,
        items: List[UMKM],
    ) -> List[Tuple[UMKM, float]]:
        """Kembalikan daftar (UMKM, jarak_km) yang berada di dalam radius terurut terdekat."""
        results: List[Tuple[UMKM, float]] = []
        for item in items:
            dist = cls.haversine_km(center_lat, center_lng, item.latitude, item.longitude)
            if dist <= radius_km:
                results.append((item, dist))
        results.sort(key=lambda pair: pair[1])
        return results

    @classmethod
    def find_nearest(
        cls,
        target: UMKM,
        items: List[UMKM],
        limit: int = 5,
    ) -> List[Tuple[UMKM, float]]:
        """Cari UMKM terdekat dari satu titik UMKM (tidak termasuk dirinya sendiri)."""
        results: List[Tuple[UMKM, float]] = []
        for item in items:
            if item.id is not None and item.id == target.id:
                continue
            dist = cls.haversine_km(target.latitude, target.longitude, item.latitude, item.longitude)
            results.append((item, dist))
        results.sort(key=lambda pair: pair[1])
        return results[:limit]

    @staticmethod
    def format_distance(km: float) -> str:
        if km < 1.0:
            return f"{km * 1000:.0f} m"
        return f"{km:.2f} km"

    @staticmethod
    def google_maps_url(lat: float, lng: float, label: Optional[str] = None) -> str:
        if label:
            return f"https://www.google.com/maps/search/?api=1&query={lat:.6f},{lng:.6f}"
        return f"https://www.google.com/maps?q={lat:.6f},{lng:.6f}"

    @staticmethod
    def google_maps_directions_url(lat: float, lng: float) -> str:
        return f"https://www.google.com/maps/dir/?api=1&destination={lat:.6f},{lng:.6f}"
