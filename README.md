# geolocator

A fast, zero-API-key command-line IP and URL geolocation tool written in Python. Cross-references multiple geolocation databases (`ip-api.com`, `ipwho.is`, and `ipinfo.io`) to calculate consensus coordinates, measure provider variance, inspect reverse DNS (`PTR`) records, and generate OpenStreetMap links.

## Features
* **Flexible Input:** Accepts raw IPv4 addresses (`8.8.8.8`), domain names (`archlinux.org`), or full URLs (`https://github.com`).
* **Interactive & CLI Modes:** Run `ipgeo` for an interactive prompt or pass a target directly as an argument.
* **Multi-Source Consensus:** Queries three independent providers, averages GPS coordinates, and calculates the Haversine distance spread (in km) between sources.
* **Network & Threat Context:** Displays ISP/ASN details, Reverse DNS (`PTR`) records, and connection flags (`MOBILE`, `PROXY`, `HOSTING`).
* **Direct Map Links:** Generates clickable OpenStreetMap URLs for both individual sources and the consensus center.

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd ipgeo
   ```

2. **Install the dependency (`requests`):**
   ```bash
   # On Arch Linux:
   sudo pacman -S python-requests

   # Or via pip:
   pip install requests
   ```

3. **Make it globally executable:**
   ```bash
   mkdir -p ~/.local/bin
   cp ipgeo.py ~/.local/bin/ipgeo
   chmod +x ~/.local/bin/ipgeo
   ```
   *(Ensure `~/.local/bin` is in your `$PATH`.)*

## Usage

### Interactive Mode
```bash
ipgeo
# Enter an IP address, domain, or URL to geolocate: https://archlinux.org
```

### Direct CLI Argument
```bash
ipgeo 8.8.8.8
ipgeo https://archlinux.org
```

## Example Output
```text
=== Precision Geolocation Report: archlinux.org -> 95.217.163.246 ===
Reverse DNS: archlinux.org

[ip-api.com]
  Area:     Helsinki | District: N/A | Region: Uusimaa
  Postal:   00100
  Coords:   60.1699, 24.9384 (https://openstreetmap.org)
  Network:  Hetzner Online GmbH (AS24940 Hetzner Online GmbH)
  Flags:    HOSTING

--- Consensus Estimate ---
  Center:   60.17315, 24.94102
  Spread:   0.42 km variance between top sources
  Map Link: https://openstreetmap.org
```

## Limitations
IP geolocation maps IP blocks to ISP routing hubs and regional exchanges rather than physical street addresses. Residential connections using Carrier-Grade NAT (CGNAT) or mobile carriers may resolve to the ISP's nearest regional gateway city.

## License
MIT
