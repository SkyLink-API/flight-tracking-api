"""
SkyLink API — Real-Time Flight Tracking Example
Tracks live aircraft over a location using ADS-B data.

Usage:
  python track_aircraft.py --lat 40.71 --lon -74.0 --radius 100
  python track_aircraft.py --airline Delta
  python track_aircraft.py --icao24 400BE3
  python track_aircraft.py --bbox 38,-90,45,-80

Get your free API key: https://rapidapi.com/skylink-api-skylink-api-default/api/skylink-api
"""

import requests
import argparse


API_HOST = "skylink-api.p.rapidapi.com"
BASE_URL = f"https://{API_HOST}/v3/adsb/aircraft"


def get_headers(api_key: str) -> dict:
    return {
        "x-rapidapi-key": api_key,
        "x-rapidapi-host": API_HOST,
    }


def track_by_location(api_key: str, lat: float, lon: float, radius: int):
    params = {"lat": lat, "lon": lon, "radius": radius}
    r = requests.get(BASE_URL, headers=get_headers(api_key), params=params)
    r.raise_for_status()
    data = r.json()

    print(f"\nTracking {data['total_count']} aircraft within {radius}km of ({lat}, {lon})")
    print(f"{'Callsign':<12} {'Type':<10} {'Altitude':>9} {'Speed':>8} {'Heading':>8}  Operator")
    print("-" * 75)
    for ac in data["aircraft"][:20]:
        print(
            f"{ac.get('callsign', 'N/A'):<12} "
            f"{ac.get('aircraft_type', '?'):<10} "
            f"{str(ac.get('altitude', '?')) + ' ft':>9} "
            f"{str(ac.get('ground_speed', '?')) + ' kt':>8} "
            f"{str(ac.get('heading', '?')) + '°':>8}  "
            f"{ac.get('operator', '')}"
        )


def track_by_airline(api_key: str, airline: str):
    params = {"airline": airline}
    r = requests.get(BASE_URL, headers=get_headers(api_key), params=params)
    r.raise_for_status()
    data = r.json()

    print(f"\nTracking {data['total_count']} {airline} aircraft")
    for ac in data["aircraft"][:15]:
        print(
            f"  {ac.get('callsign', 'N/A'):<10} "
            f"{ac.get('registration', 'N/A'):<10} "
            f"{ac.get('aircraft_type', '?'):<8} "
            f"Alt: {ac.get('altitude', '?')}ft  "
            f"Lat: {ac.get('latitude', '?'):.2f}  "
            f"Lon: {ac.get('longitude', '?'):.2f}"
        )


def track_by_icao24(api_key: str, icao24: str):
    r = requests.get(f"{BASE_URL}/{icao24}", headers=get_headers(api_key))
    r.raise_for_status()
    ac = r.json()["aircraft"]

    print(f"\nAircraft: {icao24.upper()}")
    for key, val in ac.items():
        if val is not None:
            print(f"  {key}: {val}")


def track_by_bbox(api_key: str, bbox: str):
    params = {"bbox": bbox}
    r = requests.get(BASE_URL, headers=get_headers(api_key), params=params)
    r.raise_for_status()
    data = r.json()

    print(f"\nTracking {data['total_count']} aircraft in bbox {bbox}")
    for ac in data["aircraft"][:15]:
        print(
            f"  {ac.get('callsign', 'N/A'):<10} "
            f"Alt: {ac.get('altitude', '?')}ft  "
            f"({ac.get('latitude', '?'):.2f}, {ac.get('longitude', '?'):.2f})"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SkyLink ADS-B Flight Tracker")
    parser.add_argument("--key", required=True, help="Your RapidAPI key")
    parser.add_argument("--lat", type=float, help="Latitude for radius search")
    parser.add_argument("--lon", type=float, help="Longitude for radius search")
    parser.add_argument("--radius", type=int, default=100, help="Radius in km (default: 100)")
    parser.add_argument("--airline", help="Filter by airline name")
    parser.add_argument("--icao24", help="Look up single aircraft by ICAO24 hex")
    parser.add_argument("--bbox", help="Bounding box: lat_min,lon_min,lat_max,lon_max")
    args = parser.parse_args()

    if args.icao24:
        track_by_icao24(args.key, args.icao24)
    elif args.airline:
        track_by_airline(args.key, args.airline)
    elif args.bbox:
        track_by_bbox(args.key, args.bbox)
    elif args.lat and args.lon:
        track_by_location(args.key, args.lat, args.lon, args.radius)
    else:
        parser.error("Provide one of: --lat/--lon, --airline, --icao24, or --bbox")
