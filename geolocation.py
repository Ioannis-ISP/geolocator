#!/usr/bin/env python3
import math
import socket
import sys
from urllib.parse import urlparse
import requests

def clean_input(raw: str) -> str:
    """Extracts the clean hostname or IP from a full URL, domain, or raw IP."""
    raw = raw.strip()
    if "://" in raw:
        parsed = urlparse(raw)
        return parsed.hostname or raw
    # Handle inputs without scheme like 'archlinux.org/packages' or '1.1.1.1:80'
    host = raw.split("/")[0].split(":")[0]
    return host

def resolve_target(raw_target: str) -> tuple[str, str | None]:
    """Resolves a URL/domain to an IPv4 address, or validates a raw IP."""
    target = clean_input(raw_target)
    try:
        socket.inet_aton(target)
        return target, None
    except OSError:
        try:
            resolved_ip = socket.gethostbyname(target)
            return resolved_ip, target
        except socket.gaierror:
            return "", target

def get_reverse_dns(ip: str) -> str:
    try:
        hostname, _, _ = socket.gethostbyaddr(ip)
        return hostname
    except (socket.herror, socket.gaierror):
        return "No PTR record"

def haversine_km(lat1, lon1, lat2, lon2):
    """Calculates distance in km between two GPS points to measure provider agreement."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2)**2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2)**2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)

def query_ip_api(ip: str) -> dict | None:
    url = "/".join(["http://ip-api.com", "json", ip])
    params = {"fields": "status,message,country,regionName,city,district,zip,lat,lon,isp,org,as,mobile,proxy,hosting"}
    try:
        r = requests.get(url, params=params, timeout=5).json()
        if r.get("status") == "success":
            return {
                "source": "ip-api.com",
                "city": r.get("city"),
                "district": r.get("district") or "N/A",
                "region": r.get("regionName"),
                "postal": r.get("zip") or "N/A",
                "lat": r.get("lat"),
                "lon": r.get("lon"),
                "isp": f"{r.get('isp')} ({r.get('as')})",
                "flags": [k for k in ("mobile", "proxy", "hosting") if r.get(k)]
            }
    except Exception as e:
        print(f"[debug] ip-api error: {e}")
    return None

def query_ipwho(ip: str) -> dict | None:
    url = "/".join(["https://ipwho.is", ip])
    try:
        r = requests.get(url, timeout=5).json()
        if r.get("success"):
            conn = r.get("connection", {})
            return {
                "source": "ipwho.is",
                "city": r.get("city"),
                "district": "N/A",
                "region": r.get("region"),
                "postal": r.get("postal") or "N/A",
                "lat": r.get("latitude"),
                "lon": r.get("longitude"),
                "isp": f"{conn.get('isp')} (AS{conn.get('asn')})",
                "flags": []
            }
    except Exception as e:
        print(f"[debug] ipwho error: {e}")
    return None

def query_ipinfo(ip: str) -> dict | None:
    url = "/".join(["https://ipinfo.io", ip, "json"])
    try:
        r = requests.get(url, timeout=5).json()
        if "loc" in r:
            lat, lon = map(float, r["loc"].split(","))
            return {
                "source": "ipinfo.io",
                "city": r.get("city"),
                "district": "N/A",
                "region": r.get("region"),
                "postal": r.get("postal") or "N/A",
                "lat": lat,
                "lon": lon,
                "isp": r.get("org", "N/A"),
                "flags": []
            }
    except Exception as e:
        print(f"[debug] ipinfo error: {e}")
    return None

def make_osm_url(lat: float, lon: float) -> str:
    query = f"?mlat={lat}&mlon={lon}#map=14/{lat}/{lon}"
    return "https://openstreetmap.org" + query

def analyze_target(raw_target: str):
    ip, domain = resolve_target(raw_target)
    if not ip:
        print(f"Error: Could not resolve '{raw_target}' to a valid IPv4 address.")
        return

    header = f"{domain} -> {ip}" if domain else ip
    print(f"\n=== Precision Geolocation Report: {header} ===")
    print(f"Reverse DNS: {get_reverse_dns(ip)}")

    results = [res for res in (query_ip_api(ip), query_ipwho(ip), query_ipinfo(ip)) if res]

    if not results:
        print("All providers failed to resolve the IP.")
        return

    for r in results:
        print(f"\n[{r['source']}]")
        print(f"  Area:     {r['city']} | District: {r['district']} | Region: {r['region']}")
        print(f"  Postal:   {r['postal']}")
        print(f"  Coords:   {r['lat']}, {r['lon']} ({make_osm_url(r['lat'], r['lon'])})")
        print(f"  Network:  {r['isp']}")
        if r["flags"]:
            print(f"  Flags:    {', '.join(r['flags']).upper()}")

    if len(results) >= 2:
        avg_lat = round(sum(r["lat"] for r in results) / len(results), 5)
        avg_lon = round(sum(r["lon"] for r in results) / len(results), 5)
        spread = haversine_km(results[0]["lat"], results[0]["lon"], results[1]["lat"], results[1]["lon"])
        print("\n--- Consensus Estimate ---")
        print(f"  Center:   {avg_lat}, {avg_lon}")
        print(f"  Spread:   {spread} km variance between top sources")
        print(f"  Map Link: {make_osm_url(avg_lat, avg_lon)}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        analyze_target(sys.argv[1])
    else:
        try:
            user_input = input("Enter an IP address, domain, or URL to geolocate: ").strip()
            if not user_input:
                print("No input provided. Exiting.")
                sys.exit(1)
            analyze_target(user_input)
        except KeyboardInterrupt:
            print("\nCancelled.")
            sys.exit(0)
