import requests
import json
import argparse
from collections import Counter
from ipaddress import ip_address, ip_network

def fetch_aws_data():
    """Fetch AWS IP ranges data"""
    url = "https://ip-ranges.amazonaws.com/ip-ranges.json"
    print("Mengambil data dari AWS...")
    response = requests.get(url)
    return response.json()

def list_all_services(data):
    """List all available services with IP range counts"""
    services = [prefix['service'] for prefix in data.get('prefixes', [])]
    services.extend([prefix['service'] for prefix in data.get('ipv6_prefixes', [])])
    
    service_counts = Counter(services)
    
    print(f"\n{'='*60}")
    print(f"Total Service: {len(service_counts)}")
    print(f"Total IP Ranges: {len(services)}")
    print(f"Tanggal Update: {data.get('createDate', 'N/A')}")
    print(f"{'='*60}\n")
    
    print(f"{'Service':<30} {'Jumlah IP Ranges':>20}")
    print(f"{'-'*60}")
    
    for service, count in sorted(service_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"{service:<30} {count:>20}")

def list_by_service(data, service_name, region=None, output_file=None):
    """List IP ranges for a specific service"""
    import os
    
    service_name = service_name.upper()
    
    ipv4_ranges = [p for p in data.get('prefixes', []) if p['service'] == service_name]
    ipv6_ranges = [p for p in data.get('ipv6_prefixes', []) if p['service'] == service_name]
    
    # Filter by region if specified
    if region:
        region = region.lower()
        ipv4_ranges = [p for p in ipv4_ranges if p['region'].lower() == region]
        ipv6_ranges = [p for p in ipv6_ranges if p['region'].lower() == region]
    
    if not ipv4_ranges and not ipv6_ranges:
        if region:
            print(f"Service '{service_name}' di region '{region}' tidak ditemukan!")
        else:
            print(f"Service '{service_name}' tidak ditemukan!")
        return
    
    # Jika ada output file, simpan hanya IP address
    if output_file:
        # Buat folder ips jika belum ada
        os.makedirs('ips', exist_ok=True)
        filepath = os.path.join('ips', output_file)
        
        with open(filepath, 'w') as f:
            for prefix in ipv4_ranges:
                f.write(f"{prefix['ip_prefix']}\n")
            for prefix in ipv6_ranges:
                f.write(f"{prefix['ipv6_prefix']}\n")
        
        region_info = f" di region '{region}'" if region else ""
        print(f"\n✓ Berhasil menyimpan {len(ipv4_ranges) + len(ipv6_ranges)} IP ranges{region_info} ke file: {filepath}")
        print(f"  - IPv4: {len(ipv4_ranges)}")
        print(f"  - IPv6: {len(ipv6_ranges)}")
        return
    
    # Tampilkan di console
    print(f"\n{'='*70}")
    print(f"Service: {service_name}")
    if region:
        print(f"Region: {region}")
    print(f"Total IPv4 Ranges: {len(ipv4_ranges)}")
    print(f"Total IPv6 Ranges: {len(ipv6_ranges)}")
    print(f"{'='*70}\n")
    
    if ipv4_ranges:
        print("IPv4 Ranges:")
        print(f"{'IP Prefix':<20} {'Region':<20} {'Network Border Group':<25}")
        print(f"{'-'*70}")
        for prefix in ipv4_ranges:
            print(f"{prefix['ip_prefix']:<20} {prefix['region']:<20} {prefix.get('network_border_group', 'N/A'):<25}")
    
    if ipv6_ranges:
        print(f"\nIPv6 Ranges:")
        print(f"{'IP Prefix':<45} {'Region':<20}")
        print(f"{'-'*70}")
        for prefix in ipv6_ranges:
            print(f"{prefix['ipv6_prefix']:<45} {prefix['region']:<20}")

def save_all_services(data, region=None):
    """Save all services to separate files"""
    import os
    from collections import defaultdict
    
    # Buat folder ips jika belum ada
    os.makedirs('ips', exist_ok=True)
    
    # Group by service
    services_ipv4 = defaultdict(list)
    services_ipv6 = defaultdict(list)
    
    for prefix in data.get('prefixes', []):
        if region and prefix['region'].lower() != region.lower():
            continue
        services_ipv4[prefix['service']].append(prefix['ip_prefix'])
    
    for prefix in data.get('ipv6_prefixes', []):
        if region and prefix['region'].lower() != region.lower():
            continue
        services_ipv6[prefix['service']].append(prefix['ipv6_prefix'])
    
    # Get all unique services
    all_services = set(services_ipv4.keys()) | set(services_ipv6.keys())
    
    if not all_services:
        print("Tidak ada service yang ditemukan!")
        return
    
    region_suffix = f"_{region}" if region else ""
    region_info = f" di region '{region}'" if region else ""
    
    print(f"\nMenyimpan IP ranges{region_info} untuk {len(all_services)} service ke folder 'ips'...\n")
    
    total_files = 0
    total_ips = 0
    
    for service in sorted(all_services):
        filename = f"{service.lower()}{region_suffix}_ips.txt"
        filepath = os.path.join('ips', filename)
        
        ipv4_list = services_ipv4.get(service, [])
        ipv6_list = services_ipv6.get(service, [])
        
        with open(filepath, 'w') as f:
            for ip in ipv4_list:
                f.write(f"{ip}\n")
            for ip in ipv6_list:
                f.write(f"{ip}\n")
        
        ip_count = len(ipv4_list) + len(ipv6_list)
        total_ips += ip_count
        total_files += 1
        
        print(f"✓ ips/{filename:<40} ({ip_count:>5} IPs)")
    
    print(f"\n{'='*60}")
    print(f"Total: {total_files} file dibuat dengan {total_ips} IP ranges")
    print(f"Lokasi: folder 'ips'")
    print(f"{'='*60}")

def find_by_ip(data, ip_addr):
    """Find which service an IP address belongs to"""
    try:
        ip = ip_address(ip_addr)
    except ValueError:
        print(f"IP address '{ip_addr}' tidak valid!")
        return
    
    print(f"\nMencari IP: {ip_addr}\n")
    
    found = False
    
    # Check IPv4
    if ip.version == 4:
        for prefix in data.get('prefixes', []):
            network = ip_network(prefix['ip_prefix'])
            if ip in network:
                print(f"✓ Ditemukan!")
                print(f"  Service: {prefix['service']}")
                print(f"  IP Prefix: {prefix['ip_prefix']}")
                print(f"  Region: {prefix['region']}")
                print(f"  Network Border Group: {prefix.get('network_border_group', 'N/A')}")
                print()
                found = True
    
    # Check IPv6
    elif ip.version == 6:
        for prefix in data.get('ipv6_prefixes', []):
            network = ip_network(prefix['ipv6_prefix'])
            if ip in network:
                print(f"✓ Ditemukan!")
                print(f"  Service: {prefix['service']}")
                print(f"  IP Prefix: {prefix['ipv6_prefix']}")
                print(f"  Region: {prefix['region']}")
                print(f"  Network Border Group: {prefix.get('network_border_group', 'N/A')}")
                print()
                found = True
    
    if not found:
        print("IP address tidak ditemukan dalam AWS IP ranges.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='AWS IP Ranges Service Lookup')
    parser.add_argument('--list-service', type=str, help='Cari IP ranges berdasarkan service name (contoh: EC2, S3)')
    parser.add_argument('--filter-ip', type=str, help='Cari service berdasarkan IP address')
    parser.add_argument('--region', type=str, help='Filter berdasarkan region (contoh: us-east-1, ap-southeast-1)')
    parser.add_argument('--file', type=str, help='Simpan hasil IP address ke file (hanya untuk --list-service)')
    parser.add_argument('--save-all', action='store_true', help='Simpan semua service ke file terpisah (servicename_ips.txt)')
    
    args = parser.parse_args()
    
    try:
        data = fetch_aws_data()
        
        if args.save_all:
            save_all_services(data, args.region)
        elif args.list_service:
            list_by_service(data, args.list_service, args.region, args.file)
        elif args.filter_ip:
            find_by_ip(data, args.filter_ip)
        else:
            list_all_services(data)
            
    except Exception as e:
        print(f"Error: {e}")
